"""Recheck all signed candidate arena block/ray/retreat witnesses on full late worlds.

Individual room archive identity and the fully assembled world are distinct.
No loaded chunk, live player, battle, geometry approval or map authority inferred.
"""
from argparse import ArgumentParser
from pathlib import Path
from zipfile import ZipFile
from hashlib import sha256
import json
from audit_expanded_runtime_block_contracts import CANDIDATES,reader,need,digest
PIN='12b625dd9a0316b0df6951e2370f6325fb9bc5baa864c563f80ad787b52c0b4a'
SITES={'moraine','cinderline','iceglass','fulgar','blackglass','whiteout','thunderhead','ashencrown'}
def audit(world,manifest,revision):
    need(digest(world)==CANDIDATES[revision] and digest(manifest)==PIN,'exact reviewed inputs required')
    doc=json.loads(manifest.read_bytes());rows=doc['rows']
    need(len(rows)==8 and {r['site'] for r in rows}==SITES,'not eight exact site witnesses')
    results=[]
    with ZipFile(world) as z:
        get=reader(z)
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
            'manifest':PIN,'sites':results,'allWitnessesExact':all(not r['changedWitnesses'] for r in results),
            'totalWitnesses':sum(r['witnesses'] for r in results),'newMapAuthority':False,
            'actualNativeBattle':False,'visualApproval':False,'loadedChunkObserved':False}
if __name__=='__main__':
    p=ArgumentParser(description=__doc__)
    for n in ('world','manifest','out'):p.add_argument(n,type=Path)
    p.add_argument('--revision',choices=CANDIDATES,required=True);a=p.parse_args()
    d=audit(a.world,a.manifest,a.revision)
    with a.out.open('x') as f:json.dump(d,f,indent=2);f.write('\n')
    need(d['allWitnessesExact'],'assembled arena witness differs')
