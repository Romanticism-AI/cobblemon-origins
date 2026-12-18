"""Compose only the privately reviewed Iceglass + Ashen Crown terrain pair."""
import argparse
from hashlib import file_digest, sha256
import json
from pathlib import Path
import sys
from zipfile import ZipFile
from zlib import decompress

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT), str(ROOT/'platform'), str(ROOT/'continental')]
from articuno.iceglass_calving_shoulder import sculpture as iceglass
from moltres.ashen_crown_collapse import sculpture as ashen
from offline_anvil import parse_chunk
from build_region_preview import build as compile_regions
from build_private_runtime_trial import build as compile_runtime
from build_private_rehearsal_save import build as pack_rehearsal
from verify_with_minecraft import SERVER_SHA256

HOSTED='865e134ae41bb38956b0c450110a9efe687b150a314ac51c755fcec0c727f2f6'
WORLD='ORIGINS-Private-Rehearsal'
PAIR_PIN=ROOT/'qa/gameplay/private_terrain_pair.json'
LOCAL={
    'r.-3.-4.mca': ('iceglass_calving_shoulder','articuno',iceglass,1674,3,
        '332da3949280c72c376ff2d40099fed4b7e62112dbbd87a18eec02d8d8ac36e4'),
    'r.0.4.mca': ('ashen_crown_collapse','moltres',ashen,2658,2,
        'cbcfc07904afb9f2a105dd5f2a1da98b9a9afccbe905c14bdf6bf4a0e8cb134a'),
}
UNCHANGED_METADATA=('waypoints','home_progression_steps','neutral_to_sanctuary_dry_steps',
                    'dungeon_chambers_reachable','stormlee_first_hunt_trail')
CHANGED_RECEIPTS={'Region-Preview-Verification.json','Trial-Verification.json','World-Region-SHA256.json'}
GUIDE='PROTOCOLO-PRIVADO.md'
GUIDE_DIGESTS=('fd73f78fed5c50336e9fff60584991419e471d4530f55ed033362babc369abdd',
               '7409302e683488715088ea51a90d23fb8e8708ccca1a451e69aabe3fabfd95b0')


def need(ok, message):
    if not ok:
        raise ValueError(message)


def digest(path):
    with path.open('rb') as stream:
        return file_digest(stream,'sha256').hexdigest()


def chunks(name, data):
    _,rx,rz,_=name.split('.')
    x0,z0=32*int(rx),32*int(rz)
    out={}
    for off in range(1024):
        sector=int.from_bytes(data[off*4:off*4+3],'big')*4096
        if not sector:
            continue
        length=int.from_bytes(data[sector:sector+4],'big')
        max_bytes=4096*data[off*4+3]
        need(8192<=sector and 2<=length<=max_bytes-4 and sector+5+length-1<=len(data)
             and data[sector+4]==2,'unexpected authoring Anvil chunk sector')
        pos=x0+off%32,z0+off//32
        out[pos]=decompress(data[sector+5:sector+4+length])
    return out


def delta(name, old, new):
    a,b=chunks(name,old),chunks(name,new)
    need(a.keys()<=b.keys(),'cannot remove an existing Anvil chunk')
    changed={}
    touched=0
    for (cx,cz) in a.keys()|b.keys():
        before,after=a.get((cx,cz)),b.get((cx,cz))
        if before==after:
            continue
        touched+=1
        left=parse_chunk(before,cx,cz) if before else {}
        right=parse_chunk(after,cx,cz) if after else {}
        for x,y,z in left.keys()|right.keys():
            p=x,y,z
            u,v=left.get(p,'minecraft:air'),right.get(p,'minecraft:air')
            if u!=v:
                need(u=='minecraft:air' and v!='minecraft:air',
                     'existing hosted material removed or replaced')
                changed[cx*16+x,y,cz*16+z]=v.removeprefix('minecraft:')
    return touched,changed


def proof_pair(hosted, geometry, geometry_proof, rehearsal):
    need(digest(hosted)==HOSTED,'exact reviewed hosted source required')
    meta=json.loads(geometry_proof.read_text())
    gsha=digest(geometry)
    need(meta.get('sha256')==gsha and meta.get('native_minecraft_decode') is True,
         'full official Anvil parser receipt must match the candidate archive')
    need(not any(k in meta for k in ('blackglass_hoist_bearing','galespine_lee_spall')),
         'unexpected optional terrain')
    summary={}
    with ZipFile(hosted) as base, ZipFile(geometry) as geom, ZipFile(rehearsal) as fixture:
        old=json.loads(base.read('Region-Preview-Verification.json'))
        need(all(old[k]==meta[k] for k in UNCHANGED_METADATA),
             'original home, interior, or trail proof changed')
        old_region={n.removeprefix(WORLD+'/region/'):base.read(n)
                    for n in base.namelist() if n.startswith(WORLD+'/region/') and n.endswith('.mca')}
        new_region={n.removeprefix('region/'):geom.read(n)
                    for n in geom.namelist() if n.startswith('region/') and n.endswith('.mca')}
        need(len(old_region)==42 and old_region.keys()==new_region.keys(),'unexpected region bounds')
        altered={k for k in old_region if old_region[k]!=new_region[k]}
        need(altered==LOCAL.keys(),'terrain outside the two approved regions changed')
        for name,(flag,realm,expected,count,num_chunks,standalone_sha) in LOCAL.items():
            need(meta.get(flag,{}).get('blocks')==count,'exact source proof missing for '+flag)
            need(sha256(new_region[name]).hexdigest()==standalone_sha,
                 'merged region must exactly match its independently reviewed single-candidate region')
            touched,adds=delta(name,old_region[name],new_region[name])
            need(touched==num_chunks and len(adds)==count and adds==expected(),
                 'unexpected decoded '+realm+' delta')
            summary[flag]={'realm':realm,'region':name,'nativeChangedChunks':touched,'addedBlocks':count,
                           'sameRegionBytesAsIndividuallyReviewedCandidate':True,'regionSha256':standalone_sha}
        # The assembled save must use the literal parsed bytes and retain
        # every existing pack and policy file. Only compiler receipts and
        # the identified region files may legitimately differ, except
        # one exact documentation-only lifecycle-observer clarification.
        members=set(base.namelist())
        need(len(members)==len(base.namelist())==len(fixture.namelist())
             and members==set(fixture.namelist()),'assembled save member set changed')
        need((sha256(base.read(GUIDE)).hexdigest(),sha256(fixture.read(GUIDE)).hexdigest())==GUIDE_DIGESTS,
             'private documentation revision not reviewed')
        only=CHANGED_RECEIPTS|{GUIDE}|{f'{WORLD}/region/{n}' for n in altered}
        amended={n for n in members if base.read(n)!=fixture.read(n)}
        need(amended==only,'unexpected packaged save changes: '+', '.join(sorted(amended^only)))
        for name,raw in new_region.items():
            need(fixture.read(f'{WORLD}/region/{name}')==raw,'unverified region bytes in assembled save')
        need(fixture.read('Region-Preview-Verification.json')==geometry_proof.read_bytes(),
             'assembled geometry receipt changed')
        trial=json.loads(fixture.read('Trial-Verification.json'))
        lineage=json.loads(fixture.read('World-Region-SHA256.json'))
        packs=[n for n in members if '/datapacks/' in n]
        need(len(packs)==18 and trial.get('verified_native_parser') is True
             and trial.get('region_sha256')==lineage.get('source_archive_sha256')==gsha,
             'assembled official runtime proof or geometry lineage mismatch')
    pin=json.loads(PAIR_PIN.read_text())
    save_digest=digest(rehearsal)
    need(gsha==pin['geometrySha256'] and save_digest==pin['rehearsalSha256'],
         'combined outputs differ from the independently reviewed exact pair')
    return {'schema':'origins/private-reviewed-terrain-pair/1','sourceZipSha256':HOSTED,'geometrySha256':gsha,
            'assembledRehearsalSha256':save_digest,'canonicalRuntimePacksUnchanged':len(packs),
            'fullOfficialAnvilParser':True,'officialRuntimeParser':True,'unchangedRegionFiles':40,
            'unchangedCanonicalPathWitnesses':True,'removedOrReplacedBlocks':0,
            'checkedFeatures':summary,'reviewedDocumentationOnlyMember':GUIDE,'galespineIncluded':False,'defaultWorldChanged':False,
            'gameplayServerStarted':False,'authenticatedClientTested':False}


def build(args):
    need(digest(args.hosted)==HOSTED,'exact reviewed hosted source required')
    need(digest(args.server_jar)==SERVER_SHA256,'exact official server digest required')
    source=args.evidence_root
    out=args.output
    out.mkdir(parents=False,exist_ok=False)
    geometry=out/'ORIGINS-Private-Reviewed-Terrain-Pair-Geometry.zip'
    meta=out/'Region-Preview-Verification.json'
    compile_regions(source/'continent',source/'macro',source/'neutral',source/'landmarks',geometry,
                    java=args.java,hunts=source/'hunts',server_jar=args.server_jar,dungeons=args.dungeons,
                    fields=args.fields,iceglass_shoulder=True,ashen_crown_collapse=True)
    runtime=out/'canonical-runtime'
    compile_runtime(source/'landmarks',source/'neutral',args.dungeons,args.catalog,runtime,
                    core=args.core,java=args.java,server_jar=args.server_jar,evidence_root=source,region_proof=meta)
    save=out/'ORIGINS-Private-Reviewed-Terrain-Pair-Rehearsal.zip'
    pack_rehearsal(geometry,meta,runtime/'ORIGINS-Private-Canonical-Runtime.zip',save,args.java,args.server_jar,include_lifecycle_note=True)
    return proof_pair(args.hosted,geometry,meta,save)


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--hosted',type=Path,required=True)
    parser.add_argument('--output',type=Path,required=True)
    for k in ('evidence-root','dungeons','fields','catalog','core','server-jar'):
        parser.add_argument('--'+k,type=Path,required=True)
    parser.add_argument('--java',default='java')
    args=parser.parse_args()
    report=build(args)
    (args.output/'Private-Reviewed-Terrain-Pair-Proof.json').write_text(json.dumps(report,indent=2)+'\n')
    print(json.dumps(report,indent=2))


if __name__=='__main__':
    main()
