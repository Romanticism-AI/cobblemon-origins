"""Separate exact late terrain successor; preserve the existing 18 OFF packs.

Rebuilds geometry and relative-path evidence, never installs, starts or edits a world.
The Iceglass optical region is byte-identical to the previously reviewed parent.
"""
from argparse import ArgumentParser
from pathlib import Path
from zipfile import ZipFile
from tempfile import TemporaryDirectory
import json,os
from build_expanded_runtime_rehearsal import (BASE,RUNTIME,SERVER,NAME,OLD_REHEARSAL,
    ARCHIVE,PACKS,CFG,sha,pin,need,read_level,native_metadata,save_json,zip_item,load_packs)
from audit_expanded_runtime_block_contracts import CANDIDATES,audit as fixed_audit
from audit_expanded_relative_paths import audit as relative_audit
from verify_broad_emberwell_routes import _run_pinned

FIRST='1c190a4f54750fd196981ed30d1b5f14b3be9b90aa5348310edc8384b810c9d9'
FIRST_MAP=CANDIDATES['iceglass-exterior']
REVISION={
 'moraine-final-v2':(16712,48520193,{'region/r.-4.-2.mca','region/r.2.0.mca'}),
 'ashford-cave-final-v1':(16723,48550966,{'region/r.-4.-2.mca','region/r.-4.1.mca','region/r.2.0.mca'}),
 'ashford-cave-final-v2':(16723,48550936,{'region/r.-4.-2.mca','region/r.-4.1.mca','region/r.2.0.mca'}),
 'ashford-cave-final-v3':(16723,48551040,{'region/r.-4.-2.mca','region/r.-4.1.mca','region/r.2.0.mca'}),
}
OPTICS='region/r.-3.-4.mca'
def rawjson(doc):return json.dumps(doc,indent=2,sort_keys=True).encode()+b'\n'

def build(prior,terrain,base,runtime,catalog,signed,server,out,revision,java='java'):
    chunks,voxels,changed=REVISION[revision]; expected=CANDIDATES[revision]
    for p,h in ((prior,FIRST),(terrain,expected),(base,BASE),(runtime,RUNTIME),(server,SERVER)):pin(p,h)
    need(out.suffix=='.zip' and not os.path.lexists(out),'new candidate only')
    with ZipFile(runtime) as r:packs,trial=load_packs(r,BASE)
    with ZipFile(prior) as old,ZipFile(terrain) as new:
        old_note=json.loads(old.read('Expanded-World-Review.json'))
        need(old_note['geometry']==FIRST_MAP and old_note['mountAuthorized'] is False,'prior scope changed')
        oldidx=json.loads(old.read('World-Region-SHA256.json'))['regions']
        meta=json.loads(new.read('geometry-receipt.json'))
        need(meta['terrain_chunks']==chunks and meta['dry_blocks']==voxels,'candidate census mismatch')
        idx={k:v['sha256'] for k,v in meta['regions'].items()}
        need(len(idx)==55 and idx.keys()==oldidx.keys(),'candidate region inventory mismatch')
        need({k for k in idx if idx[k]!=oldidx[k]}==changed,'unexpected changed region set')
        need(idx[OPTICS]==oldidx[OPTICS],'Iceglass optical region changed')
        regions={k:new.read(k) for k in idx}
        need(all(sha(v)==idx[k] for k,v in regions.items()),'candidate region receipt invalid')
        need(all(old.read(NAME+'/'+k)==regions[k] for k in idx if k not in changed),'unrelated terrain changed')
        level=old.read(NAME+'/level.dat')
        need(old.read('Canonical-Source-Verification.json')==trial and all(old.read(NAME+'/datapacks/'+k)==v for k,v in packs.items()),'old canonical packs mismatch')
    read_level(level,ARCHIVE,PACKS)
    fixed=fixed_audit(runtime,base,terrain,revision)
    need(fixed['statuses']['EXACT']==1217 and fixed['fixedOccurrences']==1735,'fixed contract change')
    relative=relative_audit(runtime,base,terrain,revision,catalog)
    need(relative['riftRingGeometry']['allSampledOutcomesPreserved'] and relative['frostpineDrillAim']['exactSampledRayPreserved'],'relative path change')
    global_routes=_run_pinned(terrain,signed,expected)
    need(global_routes['preservedSignedDistances']==42,'signed distances changed')
    fixedraw,relraw,routeraw=map(rawjson,(fixed,relative,global_routes))
    note={'schema':'origins/expanded-rehearsal-successor/1','priorExpandedReview':FIRST,
          'geometry':expected,'revision':revision,'terrainChunks':chunks,'dryVoxels':voxels,
          'runtimeSource':RUNTIME,'oldRuntimeSourceRegion':BASE,'oldRehearsalSource':OLD_REHEARSAL,
          'changedRegions':sorted(changed),'exactUnchangedRegions':55-len(changed),
          'fixedAuditSha256':sha(fixedraw),'relativeAuditSha256':sha(relraw),'routeAuditSha256':sha(routeraw),
          'iceglassOpticalRegionUnchanged':True,'staticAbsolutePredicates':1735,
          'sampledRiftRingPaths':relative['riftRingGeometry']['origins']*relative['riftRingGeometry']['headings'],
          'allDefaultGatesUnarmed':True,'mountAuthorized':False,'nativeGameplayVerified':False,
          'nativeClientObserved':False,'runtimePacksInstalledOnServer':False}
    with TemporaryDirectory(dir=out.parent) as d:
        folder=Path(d); native_metadata(folder,level,ARCHIVE,java,server,mode=2); candidate=folder/'candidate.zip'
        with ZipFile(candidate,'x') as z:
            for k,v in sorted(regions.items()):zip_item(z,NAME+'/'+k,v)
            for k,v in packs.items():zip_item(z,NAME+'/datapacks/'+k,v)
            zip_item(z,NAME+'/level.dat',level)
            zip_item(z,'Canonical-Source-Verification.json',trial)
            save_json(z,'World-Region-SHA256.json',{'source_geometry_sha256':expected,'regions':idx})
            save_json(z,'Expanded-World-Review.json',note)
            zip_item(z,'Fixed-Block-Audit.json',fixedraw)
            zip_item(z,'Sampled-Relative-Path-Audit.json',relraw)
            zip_item(z,'Signed-Dry-Route-Audit.json',routeraw)
            zip_item(z,'server.properties.example',''.join(f'{k}={v}\n' for k,v in {**CFG,'level-name':NAME}.items()).encode())
            zip_item(z,'whitelist.json.example',b'[]\n')
            zip_item(z,'LEEME.txt',('ORIGINS · ensayo territorial ampliado, NO instalar.\n'
                'Conserva 18 paquetes canónicos desactivados y sus metadatos auténticos.\n'
                'Las rutas, condiciones fijas y ejemplos relativos son pruebas fuera del servidor.\n'
                'No constituye autorización, evaluación visual en cliente ni alfa jugable.\n').encode())
        with ZipFile(candidate) as z:
            top={'Canonical-Source-Verification.json','World-Region-SHA256.json','Expanded-World-Review.json',
                 'Fixed-Block-Audit.json','Sampled-Relative-Path-Audit.json','Signed-Dry-Route-Audit.json',
                 'server.properties.example','whitelist.json.example','LEEME.txt'}
            members=top|{NAME+'/level.dat'}|{NAME+'/'+k for k in regions}|{NAME+'/datapacks/'+k for k in packs}
            need(len(z.namelist())==len(members) and set(z.namelist())==members,'candidate inventory drift')
            need(z.read(NAME+'/level.dat')==level and all(z.read(NAME+'/'+k)==v for k,v in regions.items())
                 and all(z.read(NAME+'/datapacks/'+k)==v for k,v in packs.items()),'candidate readback mismatch')
            need(z.read('Fixed-Block-Audit.json')==fixedraw and z.read('Sampled-Relative-Path-Audit.json')==relraw
                 and z.read('Signed-Dry-Route-Audit.json')==routeraw,'audit readback mismatch')
        os.link(candidate,out)
    return {**note,'archiveSha256':sha(out.read_bytes()),'exactCanonicalPacks':len(packs),
            'exactExpandedRegions':len(regions),'officialMetadataParser':True,'serverStarted':False,
            'eulaCreated':False,'existingWorldWritten':False}

if __name__=='__main__':
    p=ArgumentParser(description=__doc__)
    for k in ('prior','terrain','base','runtime','catalog','signed','server','out'):p.add_argument(k,type=Path)
    p.add_argument('--revision',choices=REVISION,required=True)
    print(json.dumps(build(**vars(p.parse_args())),indent=2))
