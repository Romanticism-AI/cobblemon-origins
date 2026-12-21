"""Recheck all signed candidate arena block/ray/retreat witnesses on full late worlds.

Individual room archive identity and the fully assembled world are distinct.
No loaded chunk, live player, battle, geometry approval or map authority inferred.
"""
from argparse import ArgumentParser
from pathlib import Path
from zipfile import ZipFile
from hashlib import sha256
import json
from audit_expanded_runtime_block_contracts import CANDIDATES,COOK_REVISIONS,reader,need,digest
PIN='12b625dd9a0316b0df6951e2370f6325fb9bc5baa864c563f80ad787b52c0b4a'
FULL={'ashford-cave-final-v1':'203e51274a980d9eb1eae04cf3972d30c0ff25159e654fe3e96513db7c492003',
      'ashford-cave-final-v3':'e88efcc9d7b8e63fe713923da12ec0dc3054a2c49f94c703d2a4d8966ba5a416',
      'ashford-v3-cinder-nook-physical':'4950f45981f431d01eb68b07bbb3905b0d9929f20ee1fc8d7bd7f2836cbe3b0e',
      'physical-starter-combined':'c070697f70e0793bd11e4913ca43dcd6d65ec42a35f7ca583324a7af5c7e91be'}
SITES={'moraine','cinderline','iceglass','fulgar','blackglass','whiteout','thunderhead','ashencrown'}
def audit(world,manifest,revision,scope='historical'):
    need(scope!='v3-physical-comparison' or revision=='ashford-v3-cinder-nook-physical','comparison requires exact physical successor')
    manifest_pin=PIN if scope=='historical' else FULL.get('ashford-cave-final-v3' if scope=='v3-physical-comparison' and revision=='ashford-v3-cinder-nook-physical' else revision)
    need(manifest_pin is not None and digest(world)==CANDIDATES[revision] and digest(manifest)==manifest_pin,'exact reviewed inputs required')
    doc=json.loads(manifest.read_bytes());rows=doc['rows']
    if scope!='historical':
        scope_revision='ashford-cave-final-v3' if scope=='v3-physical-comparison' else revision
        need(doc['mapGeometrySha256']==CANDIDATES[scope_revision] and doc['priorRoomManifestSha256']==PIN,'crossed full map scope')
    need(len(rows)==8 and {r['site'] for r in rows}==SITES,'not eight exact site witnesses')
    results=[]
    with ZipFile(world) as z:
        get=reader(z,cook_plants=revision in COOK_REVISIONS)
        for row in rows:
            changed=[];unknown=0
            for x,y,t,expected in row['witnesses']:
                actual=get((x,y,t))
                if actual!=expected:
                    changed.append({'at':[x,y,t],'prior':expected,'candidate':actual})
                    unknown+=actual is None
            actual_region=sha256(z.read('region/'+row['region'])).hexdigest()
            results.append({'site':row['site'],'witnesses':len(row['witnesses']),
               'exactWitnesses':len(row['witnesses'])-len(changed),'changedWitnesses':changed,'unloaded':unknown,
               'roomRegionBytesUnchanged':actual_region==row['regionSha256'],'assembledRegionSha256':actual_region,
               'priorRegionSha256':row['regionSha256']})
    return {'schema':'origins/assembled-world-symmetric-arenas-offline/1','geometry':CANDIDATES[revision],
            'manifest':manifest_pin,'manifestScope':scope,'sites':results,'allWitnessesExact':all(not r['changedWitnesses'] for r in results),
            'totalWitnesses':sum(r['witnesses'] for r in results),'newMapAuthority':False,
            'actualNativeBattle':False,'visualApproval':False,'loadedChunkObserved':False}
if __name__=='__main__':
    p=ArgumentParser(description=__doc__)
    for n in ('world','manifest','out'):p.add_argument(n,type=Path)
    p.add_argument('--revision',choices=CANDIDATES,required=True);p.add_argument('--scope',choices=('historical','full','v3-physical-comparison'),default='historical');a=p.parse_args()
    d=audit(a.world,a.manifest,a.revision,a.scope)
    with a.out.open('x') as f:json.dump(d,f,indent=2);f.write('\n')
    need(d['allWitnessesExact'] and (a.scope=='historical' or all(r['roomRegionBytesUnchanged'] for r in d['sites'])),'assembled arena witness differs')
