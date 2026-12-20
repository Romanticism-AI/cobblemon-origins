"""Independent Stormlee layout, first eye, route and additive native proof."""
from argparse import ArgumentParser
from collections import Counter
from pathlib import Path
from zipfile import ZipFile
import json,sys

ROOT=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(ROOT),str(ROOT/'continental'),str(ROOT/'platform')]
from stormlee_raincrown import OLD,PARENT,REGION,PAD,RAIN,BENCH,DESK,APPROACH,EXIT,ROAD,ALTAR,digest,read,records,decode,need,rebuild_region,zip_item,exact_walk
from pooled_native_route_graph import PooledNativeRouteGraph
from compare_landscape_routes import CENTRAL
from compose_realm_accesses import REFERENCE
from verify_whiteout_lee_escarpment import first_voxel

CANDIDATE='9eafb8c6e4a73593e2f8fb6739377f4fb5796d2d061954077be2a9d55925ae24'
MARKS=((666,82,279),(667,82,279),(668,82,279),(679,85,279),(680,84,279),(680,85,279))
MEDIUM={'minecraft:water','minecraft:lava','minecraft:fire','minecraft:soul_fire'}

def station_eyes(a,b):
    rows={}
    for feet in (PAD,RAIN,BENCH):
        e=(feet[0]+.5,feet[1]+1.62,feet[2]+.5)
        sockets=[]
        for p in b.keys()-a.keys():
            if 267<=p[2]<=281 and p[1]>=82 and first_voxel(b,e,tuple(x+.5 for x in p))==p:sockets.append(p)
        rows[str(feet)]={'sameSignedEyePosition':e,'visibleNewWeatherStructureFaceCenters':len(sockets),
                         'firstHitMaterialCounts':dict(Counter(b[q] for q in sockets))}
    eye=(672.5,80.62,290.5)
    need(all(first_voxel(a,eye,tuple(q+.5 for q in p))==p==first_voxel(b,eye,tuple(q+.5 for q in p)) for p in ALTAR),
         'Old copper/cyan datum eye rays changed')
    need(all(first_voxel(a,eye,tuple(q+.5 for q in p))!=p and first_voxel(b,eye,tuple(q+.5 for q in p))==p for p in MARKS),
         'New wind-crest inlay is not visible in both flanks')
    return rows

def verify(original,parent,candidate,signed,fixture=None,local_only=False):
    need(tuple(digest(p.read_bytes()) for p in (original,parent,candidate,signed))==(OLD,PARENT,CANDIDATE,REFERENCE),
         'Wrong exact regional visual comparison requested')
    if fixture or local_only:
        with ZipFile(parent) as a,ZipFile(candidate) as b:
            g=json.loads(b.read('geometry-receipt.json'));notes=g['composition']['stormleeRaincrown']
            need(all(a.read(n)==b.read(n) for n in g['regions'] if n!=REGION),'Neighboring authored region altered')
            f=records(a.read(REGION));r=b.read(REGION);q=records(r)
            need(f.keys()<=q.keys(),'Old chunks missing')
            D={i:p for i,p in q.items() if f.get(i)!=p};voxels=0
            for i,p in D.items():
                old=decode(i,f[i]) if i in f else {};new=decode(i,p)
                need(all(new.get(q)==material for q,material in old.items()),'Old Stormlee voxel changed')
                need(all(new[c] not in MEDIUM for c in new.keys()-old.keys()),'Stormlee roof unexpectedly simulates water or fire')
                voxels+=len(new)
            W=(512,0,1023,511)
            prior,next_=read(f,W),read(q,W)
            nadd=next_.keys()-prior.keys()
            need(len(nadd)==notes['newRootedNativeVoxels'] and min(x for x,_,_ in nadd)>656,'Exact Stormlee native delta or reserve changed')
            steps,after=exact_walk(prior),exact_walk(next_)
            need(steps==after and len(steps)==notes['sameExistingReachableStances'],'A preexisting reachable feet position was changed')
            needed={str(k):after[k] for k in (RAIN,BENCH,DESK,APPROACH,EXIT,ROAD)}
            working=station_eyes(read(f),read(q))
            if fixture:
                small=rebuild_region(r,D);g['regions']={REGION:{'sha256':digest(small),'chunks':len(D),'dry_blocks':voxels}}
                g['terrain_chunks']=len(D);g['dry_blocks']=voxels
                with ZipFile(fixture,'x') as z:
                    zip_item(z,REGION,small);zip_item(z,'geometry-receipt.json',json.dumps(g,sort_keys=True).encode()+b'\n')
                    zip_item(z,'README.txt',b'Offline native changed-packet subset only. Not installable.')
            return {'candidate':CANDIDATE,'otherNativeRegionBytesExact':len(a.namelist())-3,'resultingFixtureVoxels':voxels,
                    'newDryNativeVoxels':len(nadd),'changedNativePackets':len(D),
                    'oldReachableStancesAndDistancesPreserved':len(steps),'serviceFeetAndDistances':needed,
                    'standingEyes':working,'simulatedRain':False,'nativeClient':False}
    rows=json.loads(signed.read_bytes())['candidateWaypoints'];G=PooledNativeRouteGraph(candidate,CANDIDATE)
    regional=G.distances(CENTRAL,{tuple(w['feet']) for w in rows})
    for realm in ('articuno','zapdos','moltres'):
        entries=[w for w in rows if w['realm']==realm]
        home=next(tuple(w['feet']) for w in entries if w['category']=='sanctuary')
        local=G.distances(home,{tuple(w['feet']) for w in entries})
        for w in entries:
            p=tuple(w['feet']);need((regional[p],local[p])==(w['steps_from_archive'],w['steps_from_sanctuary']),
                                    'Prior signed route shortest length changed')
    return {'candidateSha256':CANDIDATE,'signedDistancesExact':42,'signedPositionsExact':21,'nativeClient':False}

if __name__=='__main__':
    p=ArgumentParser(description=__doc__)
    for k in ('original','parent','candidate','signed'):p.add_argument(k,type=Path)
    p.add_argument('--fixture',type=Path);p.add_argument('--local-only',action='store_true')
    print(json.dumps(verify(**vars(p.parse_args())),indent=2))
