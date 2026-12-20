"""Independent native checks on additive Whiteout escarpment."""
from argparse import ArgumentParser
from pathlib import Path
from zipfile import ZipFile
from collections import Counter
import json,sys,math
ROOT=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(ROOT),str(ROOT/'continental'),str(ROOT/'platform')]
from whiteout_lee_escarpment import PARENT,OLD,REGION,digest,need,records,decode,rebuild_region,zip_item,DRY
from windfold_tread_review import load
from pooled_native_route_graph import PooledNativeRouteGraph
from compare_landscape_routes import CENTRAL
from compose_realm_accesses import REFERENCE

CANDIDATE='c9ef42b30b84725d6564d49d986de35dfb1f163b730fc8f91204e0a107a40eaf'

def first_voxel(world,start,end):
    q=list(map(math.floor,start));v=[end[i]-start[i] for i in range(3)]
    sign=[1 if d>0 else -1 for d in v]
    inverse=[abs(1/d) if d else math.inf for d in v]
    edge=[(q[i]+(v[i]>0)-start[i])/v[i] if v[i] else math.inf for i in range(3)]
    while True:
        p=tuple(q)
        if p in world:return p
        i=min(range(3),key=edge.__getitem__)
        if edge[i]>1:return None
        q[i]+=sign[i];edge[i]+=inverse[i]

def sight(a,b):
    _,v=load((a,b),(-1452,-2383,-1366,-2273))
    start=(-1421.5,147.62,-2354.5);events={}
    for z in (-2354,-2346,-2338,-2330,-2322,-2314,-2306,-2298):
        for x in (-1410,-1402,-1394,-1386):
            end=tuple(start[i]+1.299*(q-start[i]) for i,q in enumerate((x+.5,119.5,z+.5)))
            p=first_voxel(v[a],start,end);q=first_voxel(v[b],start,end)
            if q!=p:
                need(q is not None and q not in v[a],'Apparent terrain restoration lacks newly added voxel')
                events[x,z]=(p,q)
    need(len(events)==11 and sum(old is None for old,new in events.values())==1,'Unexpected old-ridge ray changes')
    return {'matchedOldRidgeSightRays':32,'firstHitNowOnNewTerrain':len(events),
            'raysWithNoPriorNativeHitNowFilled':sum(old is None for old,new in events.values())}

def verify(old,parent,candidate,signed,fixture=None,local_only=False):
    need(tuple(digest(p.read_bytes()) for p in (old,parent,candidate,signed))==(OLD,PARENT,CANDIDATE,REFERENCE),'Unexpected Whiteout proof lineage')
    if fixture or local_only:
        with ZipFile(old) as prior,ZipFile(parent) as a,ZipFile(candidate) as b:
            meta=json.loads(b.read('geometry-receipt.json'));report=meta['composition']['whiteoutLeeEscarpment']
            need(all(a.read(n)==b.read(n) for n in meta['regions'] if n!=REGION),'Unrelated region modified')
            old_packets=records(prior.read(REGION));existing=records(a.read(REGION));raw=b.read(REGION);out=records(raw)
            need(not existing.keys()-out.keys(),'Native prior packet removed')
            changed={i:v for i,v in out.items() if existing.get(i)!=v}
            added=Counter();prior_clearance=0;native_above=0
            for i,p in changed.items():
                v=decode(i,existing[i]) if i in existing else {};w=decode(i,p)
                need(all(w.get(q)==m for q,m in v.items()),'Existing native voxel modified')
                cells=w.keys()-v.keys();tall={(x,z) for x,y,z in cells};occupancy={(x,z) for x,y,z in v}
                need(not tall&occupancy,'Existing column touched')
                need(all(w[q] in DRY for q in cells),'Escarpment added a non-dry/material state')
                added['nativeColumns']+=len(tall);added['nativeVoxels']+=len(cells);native_above+=len(w)
                if i in old_packets:
                    oldv=decode(i,old_packets[i]);need(oldv==v,'Earlier native packet ancestry drift')
                    # All original support and two blocks of headroom survive.
                    prior_clearance+=sum(all((x,y+u,z) not in v for u in (1,2)) for x,y,z in v)
            need((added['nativeColumns'],added['nativeVoxels'])==(report['newNativeColumns'],report['exactNativeAdditions']),'Native delta mismatch')
            if fixture:
                f=rebuild_region(raw,changed)
                meta['regions']={REGION:{'sha256':digest(f),'chunks':len(changed),'dry_blocks':native_above}}
                meta['terrain_chunks']=len(changed);meta['dry_blocks']=native_above
                with ZipFile(fixture,'x') as z:
                    zip_item(z,REGION,f);zip_item(z,'geometry-receipt.json',json.dumps(meta,sort_keys=True).encode()+b'\n')
                    zip_item(z,'README.txt',b'Changed native packets only; offline reader fixture.')
            return {**added,'sameOtherRegions':len(a.namelist())-3,'protectedOldStandingColumnChecksInRetouchedPackets':prior_clearance,
                    'changedPackets':len(changed),'dryBlocksInChangedPackets':native_above,**sight(a,b)}
    rows=json.loads(signed.read_bytes())['candidateWaypoints'];g=PooledNativeRouteGraph(candidate,CANDIDATE)
    a=g.distances(CENTRAL,{tuple(row['feet']) for row in rows})
    for realm in ('articuno','zapdos','moltres'):
        chosen=[r for r in rows if r['realm']==realm]
        h=next(tuple(row['feet']) for row in chosen if row['category']=='sanctuary')
        d=g.distances(h,{tuple(row['feet']) for row in chosen})
        for w in chosen:
            f=tuple(w['feet']);need((a[f],d[f])==(w['steps_from_archive'],w['steps_from_sanctuary']),'Old signed distance changed')
    return {'candidateSha256':CANDIDATE,'distancesExact':42,'waypointsExact':21,'nativeClient':False}

if __name__=='__main__':
    p=ArgumentParser(description=__doc__)
    for key in ('old','parent','candidate','signed'):p.add_argument(key,type=Path)
    p.add_argument('--fixture',type=Path);p.add_argument('--local-only',action='store_true')
    print(json.dumps(verify(**vars(p.parse_args())),indent=2))
