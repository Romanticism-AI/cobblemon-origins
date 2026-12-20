"""Independently decode exact native Windfold geometry and replay all signed distances."""
from argparse import ArgumentParser
from collections import Counter
from hashlib import sha256
from pathlib import Path
from zipfile import ZipFile
import json
import sys

ROOT=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(ROOT),str(ROOT/'continental'),str(ROOT/'platform')]
from compact_realm_access_routes import CompactGraph,EMPTY,OFF,PASSABLE
from compare_landscape_routes import CENTRAL,feet_masks
from compose_realm_accesses import REFERENCE
from galespine_lee_spall import records,payload
from offline_anvil import parse_chunk
from zapdos_windfold_grove import BOX,ECO,PLANTS,surface,need

GROVE='ffd32e79538ffe8f89fe2290d273163c55f7d4b7e583a5bf2fa9a7a834e1f467'
ALTERABLE={'minecraft:tuff','minecraft:stone','minecraft:andesite','minecraft:moss_block'}

def patch(graph,source,new):
    manifest=json.loads(new.read('geometry-receipt.json'))
    prior=json.loads(source.read('geometry-receipt.json'))
    proof=manifest['composition']['windfoldGrove']
    need(proof['parent']==ECO and manifest['regions'].keys()==prior['regions'].keys(),'Wrong Windfold provenance')
    names=set(proof['affectedRegions']);counts=Counter();columns={};local={}
    for name,after in sorted(manifest['regions'].items()):
        b=source.read(name);a=new.read(name)
        need(sha256(b).hexdigest()==prior['regions'][name]['sha256'] and sha256(a).hexdigest()==after['sha256'],'Region digest drift')
        if name not in names:
            need(a==b,'Unaffected region changed');continue
        f=records(b);g=records(a);need(f.keys()==g.keys(),'Grove changed chunk allocation inventory')
        rx,rz=map(int,name.removesuffix('.mca').split('.')[1:])
        for i in f:
            if f[i]==g[i]:continue
            cx,cz=32*rx+i%32,32*rz+i//32;counts['changedChunks']+=1
            opts={'persistent_spruce':True,'wetland_plants':True,'extra_dry':{'moss_block'}}
            before=parse_chunk(payload(f[i]),cx,cz,**opts);after=parse_chunk(payload(g[i]),cx,cz,**opts)
            need(before.keys()<=after.keys(),'Old voxel was removed')
            old_top=surface(before)
            for (x,y,z),m in after.items():
                here=cx*16+x,y,cz*16+z;p=here[0],here[2];local[here]=m
                if (x,y,z) not in before:
                    need(y>old_top[x,z] and BOX[0]<=p[0]<=BOX[2] and BOX[1]<=p[1]<=BOX[3],'Added voxel outside approved existing terrain columns')
                    counts['additions']+=1
                elif before[x,y,z]!=m:
                    need(y==old_top[x,z] and m in ALTERABLE,'Altered more than native surface cap state')
                    counts['caps']+=1
                if m not in PASSABLE:columns[p]=columns.get(p,0)|(1<<(OFF+y))
    # Material-only source uses compact one-floor columns. Send ONLY exact
    # changed-chunk native voxel masks to the full multilevel representation.
    # Lower passages under new crowns are therefore not collapsed to tops.
    for p,mask in columns.items():
        x,z=p;ck=x//16,z//16;idx=x%16+(z%16)*16
        arr=graph.new[ck]
        need(p not in graph.old and arr[idx]!=EMPTY,'Grove overlaps inherited or non-substrate terrain')
        arr[idx]=EMPTY;graph.old[p]=mask
    graph.oldfeet.update(feet_masks(columns))
    need(counts=={'changedChunks':proof['modifiedChunks'],'additions':proof['newVoxels'],'caps':proof['newSurfaceMaterials']},
         'Unexpected independent native voxel delta')
    path=[tuple(p) for p in proof['centerLineFeet']]
    need(all(abs(x-X)+abs(z-Z)==1 and abs(y-Y)<=1 for (x,y,z),(X,Y,Z) in zip(path,path[1:])),
         'Proof takes a non-ordinary step')
    for x,y,z in path:
        if (x,z) in columns:
            g=graph.oldfeet[x,z]
            need(g&(1<<(OFF+y)), 'Unsupported trail stance')
            need(all(local.get((x,y+i,z),'minecraft:air') in PASSABLE for i in (0,1,2)),
                 'Native trail lacks three blocks of headroom')
        else:
            need(graph.newfoot(x,z)==y,'Unmodified trail stance not supported')
    return proof,dict(counts)

def verify(inherited,source,candidate,reference):
    need(sha256(candidate.read_bytes()).hexdigest()==GROVE and sha256(reference.read_bytes()).hexdigest()==REFERENCE,
         'Expected pinned Windfold review and signed route manifest')
    graph=CompactGraph(inherited,source,ECO)
    with ZipFile(source) as old,ZipFile(candidate) as new:proof,metrics=patch(graph,old,new)
    rows=json.loads(reference.read_bytes())['candidateWaypoints']
    expected={tuple(w['feet']) for w in rows}
    overall=graph.distances(CENTRAL,expected)
    homes={w['realm']:tuple(w['feet']) for w in rows if w['category']=='sanctuary'}
    for realm,home in homes.items():
        waypoints=[w for w in rows if w['realm']==realm];positions={tuple(w['feet']) for w in waypoints}
        reached=graph.distances(home,positions)
        for w in waypoints:
            p=tuple(w['feet'])
            need(overall[p]==w['steps_from_archive'] and reached[p]==w['steps_from_sanctuary'],'Signed waypoint distance changed: '+w['id'])
    galespine=next(tuple(w['feet']) for w in rows if w['name']=='Galespine Pasture')
    entrance,high=tuple(proof['centerLineFeet'][0]),tuple(proof['centerLineFeet'][-1]);glade=tuple(proof['gladeFeet'])
    road=graph.distances(galespine,{entrance,glade,high})
    return {'geometryOnly':True,'nativePlayer':False,'candidate':GROVE,
            'unchangedDistances':len(rows)*2,'signedDestinations':len(rows),**metrics,
            'fromGalespinePasture':{'entry':road[entrance],'glade':road[glade],'upper':road[high]},
            'dryTrailSteps':proof['routeSteps'],'dryTrailClimb':proof['routeTotalClimb']}

if __name__=='__main__':
    p=ArgumentParser(description=__doc__)
    for k in ('inherited','source','candidate','reference'):p.add_argument(k,type=Path)
    print(json.dumps(verify(**vars(p.parse_args())),indent=2))
