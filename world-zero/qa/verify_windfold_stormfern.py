"""Check proposed workfaces and global signed routes from raw candidate region bytes."""
from argparse import ArgumentParser
from collections import Counter
from hashlib import sha256
from pathlib import Path
from zipfile import ZipFile
import json
import sys

ROOT=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(ROOT),str(ROOT/'continental'),str(ROOT/'platform')]
from compact_realm_access_routes import CompactGraph
from compare_landscape_routes import CENTRAL
from compose_realm_accesses import REFERENCE
from galespine_lee_spall import records,payload
from offline_anvil import parse_chunk
from windfold_tread_review import load,SOILS
from windfold_stormfern_survey import BOX,PARENT,standable,sight,clear,need

VARIANT='10d9509c52574a9783153b81a9800139f20789dce963ad84fbb316c4b464992a'
ADDED={'minecraft:fern','minecraft:basalt','minecraft:tuff','minecraft:andesite'}

def verify_local(parent,candidate):
    need((sha256(parent.read_bytes()).hexdigest(),sha256(candidate.read_bytes()).hexdigest())==(PARENT,VARIANT),
         'Unreviewed native evidence')
    with ZipFile(parent) as old,ZipFile(candidate) as new:
        a=json.loads(old.read('geometry-receipt.json'));b=json.loads(new.read('geometry-receipt.json'))
        proof=b['composition']['windfoldStormfernSurvey'];need(not proof['registered'],'Unexpected registration')
        patches,worlds=load((old,new),BOX);delta=Counter();counts=Counter();caps=0
        for name,state in a['regions'].items():
            p=old.read(name);q=new.read(name)
            if p==q:continue
            need(name in proof['affectedRegions'],'Undeclared reserve chunk mutation')
            rx,rz=map(int,name.removesuffix('.mca').split('.')[1:]);f=records(p);g=records(q)
            need(f.keys()==g.keys(),'New chunk footprints unexpectedly altered')
            for i in f:
                if f[i]==g[i]:continue
                counts[name]+=1;cx,cz=32*rx+i%32,32*rz+i//32
                kw={'persistent_spruce':True,'wetland_plants':True,'extra_dry':{'moss_block'}}
                before=parse_chunk(payload(f[i]),cx,cz,**kw);after=parse_chunk(payload(g[i]),cx,cz,**kw)
                need(before.keys()<=after.keys(),'An existing geometry coordinate was removed')
                for (x,y,z),m in after.items():
                    prior=before.get((x,y,z))
                    if prior is None:
                        need(m in ADDED,'Unexpected resource fixture material')
                        delta[m]+=1
                    elif prior!=m:
                        need(prior in SOILS and m=='minecraft:moss_block','Unexpected native old-state change')
                        caps+=1
        need(counts==proof['affectedRegions'] and sum(delta.values())==proof['voxelsAdded'] and caps==proof['mossCaps'],
             'Unexpected independent native mutation delta')
        w=worlds[new]
        for site in proof['sites']:
            feet,target=tuple(site['stand']),tuple(site['plantTarget'])
            plants=[tuple(p) for p in site['fernWitnesses']]
            need(standable(w,feet) and plants and target in plants and site['status']=='proposed_off','Unexpected non-dry workface')
            need(all(w.get((x,y,z))=='minecraft:fern' and w.get((x,y-1,z))=='minecraft:moss_block' for x,y,z in plants),
                 'Workface foliage not supported by native moss')
            need(sight(w,feet,target)==site['eyeTargetDistance'],'Native workface aim occluded or drifted')
        routes=proof['branchPaths']+[proof['markedReturnFeet']]
        for curve in routes:
            points=[tuple(p) for p in curve]
            need(all(standable(w,p) for p in points),'Dry circuit foot not supported')
            for (x,y,z),(u,v,t) in zip(points,points[1:]):
                need(abs(x-u)+abs(z-t)==1 and abs(y-v)<=1,'Unexpected non-cardinal or unsafe step')
                need(y==v or clear(w,(x,y+2,z) if v>y else (u,y+1,t)),'Dry route ceiling blocks step')
        need(all(x[-1]==y[0] for x,y in zip(routes,routes[1:]+routes[:1])),'Native workface paths do not close')
        edges=Counter(tuple(sorted((tuple(a),tuple(b)))) for path in routes for a,b in zip(path,path[1:]))
        need(sum(edges.values())==240 and len(edges)==232,'Resource detour/circuit reuses more than eight edges')
    return {'candidate':VARIANT,'nativeClient':False,'independentNativeWorkfaces':3,'independentNativeCircuitSteps':proof['totalDryCircuitSteps'],
            'distinctDryEdges':len(edges),'voxelsAdded':sum(delta.values()),'mossCaps':caps}

def verify(original,parent,candidate,reference,local_only=False):
    report=verify_local(parent,candidate)
    if local_only:return report
    need(sha256(reference.read_bytes()).hexdigest()==REFERENCE,'Wrong pinned signed route reference')
    graph=CompactGraph(original,candidate,VARIANT,allow_complex=True)
    rows=json.loads(reference.read_bytes())['candidateWaypoints']
    overall=graph.distances(CENTRAL,{tuple(w['feet']) for w in rows})
    for realm in ('articuno','zapdos','moltres'):
        local=[w for w in rows if w['realm']==realm];home=next(tuple(w['feet']) for w in local if w['category']=='sanctuary')
        routes=graph.distances(home,{tuple(w['feet']) for w in local})
        for row in local:
            p=tuple(row['feet'])
            need(routes[p]==row['steps_from_sanctuary'] and overall[p]==row['steps_from_archive'],'Affected original signed distances')
    return {**report,'signedDestinations':21,'unchangedDistances':42}

if __name__=='__main__':
    p=ArgumentParser(description=__doc__)
    for k in ('original','parent','candidate','reference'):p.add_argument(k,type=Path)
    p.add_argument('--local-only',action='store_true')
    print(json.dumps(verify(**vars(p.parse_args())),indent=2))
