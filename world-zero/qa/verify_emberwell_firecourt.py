"""Independent exact native geometry, first-eye rays and old Emberwell routes."""
from argparse import ArgumentParser
from pathlib import Path
from zipfile import ZipFile
import json,sys

ROOT=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(ROOT),str(ROOT/'continental'),str(ROOT/'platform')]
from emberwell_firecourt import OLD,PARENT,REGION,PAD,WELL,GATE,LOOKOUT,FORECOURT,digest,read,records,packet,need,rebuild_region,zip_item
from emberwell_cistern_throat import exact_walk
from emberwell_overflow import WEST,EAST
from pooled_native_route_graph import PooledNativeRouteGraph
from compare_landscape_routes import CENTRAL
from compose_realm_accesses import REFERENCE
from verify_whiteout_lee_escarpment import first_voxel

CANDIDATE='89b6e9a4b8f1269ef3a7da8882e9e9d71bb57624c06d2129f147fd1efcc55a78'
RELIEF=((-895,114,692),(-902,114,692),(-890,114,692))

def footprint():
    return {(x,y,z) for x in range(-898,-893) for z in range(671,676) for y in range(103,108)}

def verify(original,parent,candidate,signed,fixture=None,local_only=False):
    need(tuple(digest(p.read_bytes()) for p in (original,parent,candidate,signed))==(OLD,PARENT,CANDIDATE,REFERENCE),
         'Wrong canonical Emberwell proof sources')
    if local_only or fixture:
        with ZipFile(parent) as a,ZipFile(candidate) as b:
            meta=json.loads(b.read('geometry-receipt.json'));notes=meta['composition']['emberwellFirecourt']
            need(all(a.read(n)==b.read(n) for n in meta['regions'] if n!=REGION),'Nonlocal region geometry changed')
            f=records(a.read(REGION));n=b.read(REGION);q=records(n)
            need(f.keys()<=q.keys(),'Original Emberwell chunks missing')
            D={i:v for i,v in q.items() if f.get(i)!=v}
            native=0
            for i,p in D.items():
                old=packet(i,f[i]) if i in f else {};new=packet(i,p)
                native+=len(new)
                need(all(new.get(k)==v for k,v in old.items()),'Existing native Emberwell voxel changed')
            window=(-1024,512,-513,1023)
            old=read(f,window);new=read(q,window);delta=new.keys()-old.keys()
            need(len(delta)==notes['nativeAdditions'] and not delta&footprint(),'Exact dry addition or respawn reserve drift')
            s,t=exact_walk(old),exact_walk(new)
            need(s==t and len(t)==notes['sameExistingReachableStancesInRegion'],'Old dry stance and shortest-route replay drifted')
            approved={}
            for point in (GATE,WELL,LOOKOUT,WEST,EAST):
                approved[str(point)]=t[point]
            need(approved[str(GATE)]==33,'Original north gate length changed')
            eyes={}
            for foot in (PAD,FORECOURT,LOOKOUT):
                start=(foot[0]+.5,foot[1]+1.62,foot[2]+.5)
                if foot in (PAD,FORECOURT):
                    east=(start[0],start[1],713.5)
                    n0=first_voxel(old,start,east);n1=first_voxel(new,start,east)
                    need(n0 is None and n1==(-896,105,692) and n1 in delta,'Exact arrival eye still sees a false door')
                for p in RELIEF:
                    aim=tuple(c+.5 for c in p)
                    need(first_voxel(old,start,aim)==p==first_voxel(new,start,aim),'Important Firecrest ray blocked')
                eyes[str(foot)]={'forecastFirecrestHeadAndWingTips':3,'eye':start}
            if fixture:
                small=rebuild_region(n,D)
                meta['regions']={REGION:{'sha256':digest(small),'chunks':len(D),'dry_blocks':native}}
                meta['terrain_chunks']=len(D);meta['dry_blocks']=native
                with ZipFile(fixture,'x') as z:
                    zip_item(z,REGION,small)
                    zip_item(z,'geometry-receipt.json',json.dumps(meta,sort_keys=True).encode()+b'\n')
                    zip_item(z,'README.txt',b'Emberwell altered native packets only. Not a live installation.')
            return {'candidateSha256':CANDIDATE,'oldReachableStancesAndDistances':len(t),'newReachableStances':0,
                    'nativeAdditions':len(delta),'newAndChangedPackets':len(D),'otherExactRegions':len(a.namelist())-3,
                    'dryBlocksInCodec':native,'oldServiceAndGateDistances':approved,'oldEyewitnesses':eyes,
                    'standingEyeFirstHitAfter':(-896,105,692),'standingEyeBeforeHit':None,'nativeClient':False}
    rows=json.loads(signed.read_bytes())['candidateWaypoints'];g=PooledNativeRouteGraph(candidate,CANDIDATE)
    seen=g.distances(CENTRAL,{tuple(w['feet']) for w in rows})
    for realm in ('articuno','zapdos','moltres'):
        data=[r for r in rows if r['realm']==realm]
        home=next(tuple(r['feet']) for r in data if r['category']=='sanctuary')
        found=g.distances(home,{tuple(r['feet']) for r in data})
        for w in data:
            q=tuple(w['feet']);need((seen[q],found[q])==(w['steps_from_archive'],w['steps_from_sanctuary']),
                                   'Existing signed native trail length changed')
    return {'candidateSha256':CANDIDATE,'signedPositionsExact':21,'signedDistancesExact':42,'nativeClient':False}

if __name__=='__main__':
    p=ArgumentParser(description=__doc__)
    for k in ('original','parent','candidate','signed'):p.add_argument(k,type=Path)
    p.add_argument('--fixture',type=Path);p.add_argument('--local-only',action='store_true')
    print(json.dumps(verify(**vars(p.parse_args())),indent=2))
