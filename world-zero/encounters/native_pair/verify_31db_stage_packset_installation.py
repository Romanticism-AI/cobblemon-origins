"""Read-only exact Stage31/32 packset + world preflight. No install/sign/start."""
from argparse import ArgumentParser
import json,re
from pathlib import Path
from zipfile import ZipFile
from check_31db_existing_scenario_witnesses import LATER,sha,need
from build_31db_separate_guardian_scope import INVENTORY
ARENA='b515211652299da31559c42dbac8a1289426c5bf21406cc421f54c683a13df1b'
STAGES={
  '31':dict(archive='94816d5e2e9d7577751f8fe54913da03439970f6a3ef5b19db2eecfa89630260',packset='26edf36ef479fcb516d81ae44f7254cb4aa05ce7cddc681fe93b3952ba4b2b9c',
            prefix='ORIGINS-Staged-Late-Commercial-OFF/',count=31,level='a908407577e33a5f82cc916bd3ff15a01f88704a08abf4dfdf5583a2e0d08eed'),
  '32':dict(archive='e2b46f3b9dc5d2e8dbeb7d29fe436f98dabca6c8b23387e917730ae298469913',packset='7fcafc0a9dcf674bb65f8423778afc3bd721287241658e31006b860596d5a985',
            prefix='ORIGINS-Staged-Late-Workshop-OFF/',count=32,level='33d4e6d11b9516c619e3d8d212241f410874b22d75ededfeb90b75e0b9a9754d'),
}
PATTERN=re.compile(r'region/r\.-?\d+\.-?\d+\.mca')
PACK=re.compile(r'datapacks/[A-Za-z0-9_.-]+\.zip')
def canonical_packs(packs):return sha(json.dumps(packs,sort_keys=True,separators=(',',':')).encode())
def read(stage,archive):
    need(stage in STAGES,'explicit stage required');s=STAGES[stage]
    need(archive.is_file() and not archive.is_symlink() and sha(archive.read_bytes())==s['archive'],'incorrect stage archive')
    prefix=s['prefix']
    with ZipFile(archive) as z:
        names=z.namelist();need(len(names)==len(set(names)),'duplicate stage archive path')
        p=json.loads(z.read('STAGED-Review-Proof.json'))
        need(p['geometry']==LATER and p['enabled']==['vanilla'] and p['mountAuthorized'] is False and
            p['serverStarted'] is False and p['eulaAccepted'] is False and p['nativeHostMounted'] is False,'stage not exact OFF review')
        content={n[len(prefix):]:n for n in names if n.startswith(prefix)}
        region={n:sha(z.read(full)) for n,full in content.items() if PATTERN.fullmatch(n)}
        packs={n.removeprefix('datapacks/'):sha(z.read(full)) for n,full in content.items() if PACK.fullmatch(n)}
        need(len(region)==55 and region==p['regions'],'exact full world raw regions')
        inventory=sha(''.join(f'{n}:{h}\n' for n,h in sorted(region.items())).encode())
        need(inventory==INVENTORY,'not exact 31db region inventory')
        need(len(packs)==s['count'] and packs==p['packs'] and canonical_packs(packs)==s['packset'],'exact distinct stage packset bytes')
        need(p['orderedDisabled']==[f'file/{n}' for n in sorted(packs)],'explicit disabled stage packset order differs')
        level=sha(z.read(prefix+'level.dat'))
        need(level==s['level']==p['levelDatSha256'],'stage-specific disabled level.dat differs')
        need(set(content)==set(region)|{'datapacks/'+n for n in packs}|{'level.dat'},'unexpected installed world member')
    return dict(schema='origins/guardian-31db-stage-packset-preflight/1',stage=stage,stageArchiveSha256=s['archive'],mapGeometrySha256=LATER,
               arenaManifestSha256=ARENA,regionInventorySha256=INVENTORY,regions=region,packsetSha256=s['packset'],packs=packs,
               levelDatSha256=level,enabled=['vanilla'],orderedDisabled=p['orderedDisabled'],signed=False,activation=False,
               operatorAuthority=False,nativeRuntime=False,explicitSeparatePacksetApprovalRequired=True)
def installed(stage,archive,root):
    p=read(stage,archive)
    need(root.is_absolute() and root.resolve(strict=True)==root and root.is_dir() and not root.is_symlink() and not (root/'session.lock').exists(),'fresh canonical world root')
    before=root.stat()
    for name,table in [('region',p['regions']),('datapacks',{'datapacks/'+k:v for k,v in p['packs'].items()})]:
        d=root/name;need(d.is_dir() and not d.is_symlink(),'ordinary source directory')
        need({name+'/'+f.name for f in d.iterdir()}==set(table),'extra or missing installed stage file')
        for rel,digest in table.items():
            f=root/rel;need(f.is_file() and not f.is_symlink() and sha(f.read_bytes())==digest,'changed actual installed stage bytes '+rel)
    level=root/'level.dat';need(level.is_file() and not level.is_symlink() and sha(level.read_bytes())==p['levelDatSha256'],'changed stage level metadata')
    need({f.name for f in root.iterdir()}=={'region','datapacks','level.dat'},'unexpected source world root files')
    after=root.stat();need((before.st_dev,before.st_ino)==(after.st_dev,after.st_ino) and not (root/'session.lock').exists(),'root changed')
    return dict(p,rootPathSha256=sha(str(root).encode()),device=str(before.st_dev),inode=str(before.st_ino),
                exactInstalledBytes=True,prelaunch=True)
if __name__=='__main__':
    a=ArgumentParser(description=__doc__);a.add_argument('stage',choices=STAGES);a.add_argument('--archive',type=Path,required=True)
    a.add_argument('--root',type=Path);a.add_argument('--out',type=Path,required=True);p=a.parse_args()
    result=installed(p.stage,p.archive,p.root) if p.root else read(p.stage,p.archive)
    raw=json.dumps(result,sort_keys=True,separators=(',',':')).encode()+b'\n'
    with p.out.open('xb') as f:f.write(raw)
    print(sha(raw))
