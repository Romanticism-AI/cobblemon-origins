"""Exact v0.22 base-root decision artifact, compiled offline. Does not bind or enable Bonds."""
from argparse import ArgumentParser
from collections import Counter
from hashlib import file_digest,sha256
from io import BytesIO
from pathlib import Path
from tempfile import TemporaryDirectory
from zipfile import ZipFile
import json
import subprocess

HERE=Path(__file__).resolve().parent
PINS={
    'catalog':'4c547803542a6755e661988d5627c7a778b4af85e32e0339c338b653432484b2',
    'cobblemon':'77c4866b2e4c38afb488ed09b62ffd2729ce291dc793fca9c055c087f0b03978',
    'hosted':'865e134ae41bb38956b0c450110a9efe687b150a314ac51c755fcec0c727f2f6',
    'server':'a67d4f4f121e3be617c61c60d728e6ea8a6f9a9771a8072076272b354ba75e96',
    'manifest':'26e2753f32a31ae05ff8518213011003e3421b20d816711996bc3ed4769af6b8',
    'inner_class':'3f07d0774414b281cdfc61cced1f497a231584621e550c6f581ea1928c3e98e5',
}
PLAYABLE=dict(zip(('Warrior','Rogue','Hunter','Mage','Priest'),range(1,6),strict=True))
RULE='Solo las 90 primeras etapas registradas son elegibles; sin evolución ni vínculos evolucionados en Alpha I.'


def need(ok,why):
    if not ok: raise ValueError(why)


def run(catalog,cobblemon,server,hosted,libraries,jdk):
    for name,path in [('catalog',catalog),('cobblemon',cobblemon),('server',server),('hosted',hosted)]:
        with path.open('rb') as f: need(file_digest(f,'sha256').hexdigest()==PINS[name],name+' digest')
    with ZipFile(hosted) as zip_:
        inner=zip_.read('ORIGINS-Private-Rehearsal/datapacks/ORIGINS-Canonical-Class-OFF.zip')
    need(sha256(inner).hexdigest()==PINS['inner_class'],'canonical capability pack digest')
    with ZipFile(BytesIO(inner)) as zip_:
        actual=json.loads(zip_.read('origins-class-capabilities.json'))
    need(actual['selectableRoleIds']==PLAYABLE and actual['reservedRoleIds']==[6]
         and actual['roleIds']=={**PLAYABLE,'Guardian':6},'changed selectable menu')
    doc=json.loads(catalog.read_bytes())
    need(doc['version']=='0.22' and RULE in doc['rules'] and len(doc['registry'])==90,'unexpected root rule or roster')
    motifs=Counter()
    approved=Counter()
    lines=[]
    native={}
    with ZipFile(cobblemon) as jar:
        for p in jar.namelist():
            if p.startswith('data/cobblemon/species/') and p.endswith('.json'):
                native.setdefault(Path(p).stem,[]).append(p)
        for i,row in enumerate(doc['registry'],1):
            symbol=row['species'].lower()
            paths=native.get(symbol,[])
            role=row['class']
            need(row['id']==f'F{i:03d}' and role in (*PLAYABLE,'Guardian') and len(paths)==1,'changed family/native species')
            body=json.loads(jar.read(paths[0]))
            need(body['name']==row['species'] and body['implemented'] is True and not body.get('preEvolution'),
                 'species is not a pinned implemented native root')
            need(row['implementation']=='not_verified' and row['validation']=='not_verified','mapping must be independently reviewed')
            motifs[role]+=1
            approved[role]+=(row['approval']=='user_approved')
            lines.append(f"{row['id']}\tcobblemon:{symbol}\t{role}\n")
    manifest=''.join(lines).encode('ascii')
    need(sha256(manifest).hexdigest()==PINS['manifest'],'unreviewed derived root table')
    with TemporaryDirectory(prefix='origins-private-root-bond-') as temp:
        root=Path(temp)
        stage=root/'exact-roots.tsv'
        stage.write_bytes(manifest)
        classes=root/'classes'
        deps=[server,cobblemon,*sorted(libraries.rglob('*.jar'))]
        cp=':'.join(map(str,deps))
        equipment=HERE.parents[2]/'equipment'/'native'
        sources=sorted(HERE.glob('*.java'))+[equipment/n for n in ('NativeEquipmentEvidence.java','EquippedProfileFence.java','NativeEquippedBondProfile.java','NativeReservedGuardianChest.java')]
        subprocess.run([str(jdk/'javac'),'-Werror','-Xlint:all,-classfile','-proc:none','--release','21',
                        '-cp',cp,'-d',str(classes),*map(str,sources)],check=True,timeout=30)
        typed=subprocess.check_output([str(jdk/'javap'),'-p','-c','-classpath',str(classes),
                    'origins.partybond.root.NativeRootBondEligibility'],text=True,timeout=15)
        for symbol in ('getStorage','getParty','getPlayerUUID','getOwnerUUID','getSpecies','getStandardForm',
                        'getPreEvolution','getByIdentifier','method_55430','method_14602','method_3780'):
            need(symbol in typed,'missing authoritative read '+symbol)
        for symbol in ('register','setSpecies','setForm','getOrCreateScore','executeCommand','method_8649','giveItem'):
            need(symbol not in typed,'unwanted activation or setter '+symbol)
        tests=subprocess.check_output([str(jdk/'java'),'-cp',str(classes)+':'+cp,
                    'origins.partybond.root.RootBondPolicyTest',str(stage)],text=True,timeout=15).strip()
    result={'schema':'origins/private-base-root-bond-policy/1','pinned':PINS,'nativeCatalogRoots':90,
            'playerClasses':{r:{'baseRootsSubjectToRealOwnership':90,'designMotifFamilies':motifs[r],
              'userApprovedDesignMotifs':approved[r],'verifiedActiveClassSkillMappings':0} for r in PLAYABLE},
            'guardianReservedMotifFamilies':motifs['Guardian'],'guardianUserApprovedDesignMotifs':approved['Guardian'],
            'rootsExcludedByMisusingReservedGuardianClass':motifs['Guardian'],'closedRoleRestrictionContradictsRoster':True,
            'noSixthPlayerClass':True,'deployed':False,'pidgeyPilotUnchanged':True,'nativeOwnershipPlaytest':False,
            'tests':tests}
    return result,manifest


if __name__=='__main__':
    p=ArgumentParser(description=__doc__)
    for name in ('catalog','cobblemon','server','hosted','libraries','jdk'):
        p.add_argument('--'+name,required=True,type=Path)
    p.add_argument('--exact-manifest-out',type=Path)
    a=p.parse_args()
    result,manifest=run(a.catalog,a.cobblemon,a.server,a.hosted,a.libraries,a.jdk)
    if a.exact_manifest_out:
        with a.exact_manifest_out.open('xb') as f: f.write(manifest)
    print(json.dumps(result,indent=2))
