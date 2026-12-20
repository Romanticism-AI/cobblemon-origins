"""Slatejaw Gible L8 exact native proof: mouths, retreat and signed-route placement."""
from argparse import ArgumentParser
from pathlib import Path
from zipfile import ZipFile

import json,sys
ROOT=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(ROOT),str(ROOT/'continental'),str(ROOT/'platform')]
from slatejaw_gully import (OLD,PARENT,REGION,SEAM,SITE,WATCH,RETREAT,CHAMBER,OLD_ROAD,HOME,BLACKGLASS,ASHEN,
                            digest,records,decode,rebuild_region,zip_item,need,load,sight,walking,standable)
from pooled_native_route_graph import PooledNativeRouteGraph
from compare_landscape_routes import CENTRAL
from compose_realm_accesses import REFERENCE

C='48c6cbc99f51719dfe7cdc925bd9f427a3eff35fae3c6729f620f0d8fa8ced25'
PROGRAM=(OLD_ROAD,SEAM,RETREAT,WATCH,SITE,CHAMBER)

def check(original,parent,candidate,signed,fixture=None,local=False):
    need(tuple(digest(p.read_bytes()) for p in (original,parent,candidate,signed))==(OLD,PARENT,C,REFERENCE),'Unreviewed Slatejaw branch or baseline')
    if fixture or local:
        with ZipFile(parent) as a,ZipFile(candidate) as b:
            meta=json.loads(b.read('geometry-receipt.json'));p=meta['composition']['slatejawGully']
            need(all(a.read(r)==b.read(r) for r in meta['regions'] if r!=REGION),'A protected dungeon or realm region changed')
            f=records(a.read(REGION));r=b.read(REGION);g=records(r)
            need(f.keys()<=g.keys(),'Existing Kilnward native packet removed')
            D={i:v for i,v in g.items() if f.get(i)!=v}
            voxels=0
            for i,P in D.items():
                old=decode(i,f[i]) if i in f else {};new=decode(i,P)
                need(all(new.get(k)==m for k,m in old.items()),'Earlier signed Kilnward voxel changed')
                need(not any(new[q] in {'minecraft:water','minecraft:fire','minecraft:lava'} for q in new.keys()-old.keys()),
                     'Candidate unexpectedly created runtime fluid/fire')
                voxels+=len(new)
            x,y=load(f),load(g);add=y.keys()-x.keys();W=[len(walking(y,a,b))-1 for a,b in zip(PROGRAM,PROGRAM[1:])]
            need(len(add)==p['addedDryVoxels'] and len(y)-len(x)==len(add),'Exact native addition count changed')
            need(W[0]==len(walking(x,OLD_ROAD,SEAM))-1==17,'Signed earlier road stance distance drift')
            watch=SITE[0]+.5,SITE[1]+.85,SITE[2]+.5
            first=sight(y,WATCH,watch);second=sight(y,RETREAT,watch)
            need(first is None and second in add,'Native geometry no longer hides the mouth from the retreat')
            initially=walking(y,WATCH,RETREAT)
            break_edges,break_feet=next((i,q) for i,q in enumerate(initially) if sight(y,q,watch))
            exposed=frozenset((x,z) for x,k,z in y
                             if standable(y,(x,k+1,z)) and sight(y,(x,k+1,z),watch) is None)
            screened=walking(y,break_feet,RETREAT,forbidden=exposed)
            need(break_edges==9 and len(screened)-1==18 and all(sight(y,q,watch) for q in screened),
                 'No continuously screened dry tail to retreat decision')

            aim=(CHAMBER[0]+.5,CHAMBER[1]+.85,CHAMBER[2]+.5)
            need(sight(y,SITE,aim) is None and sight(y,WATCH,aim) in add,'Chamber is not naturally shaded by the elbow')
            roof=(CHAMBER[0],CHAMBER[1]+6,CHAMBER[2]);need(roof in add,'Cave has no native ash roof')
            if fixture:
                blob=rebuild_region(r,D);meta['regions']={REGION:{'sha256':digest(blob),'chunks':len(D),'dry_blocks':voxels}}
                meta['terrain_chunks']=len(D);meta['dry_blocks']=voxels
                with ZipFile(fixture,'x') as z:
                    zip_item(z,REGION,blob);zip_item(z,'geometry-receipt.json',json.dumps(meta,sort_keys=True).encode()+b'\n')
                    zip_item(z,'README.txt',b'Slatejaw Gully changed native packet subset only. No Gible or gameplay.')
            return {'candidate':C,'roundTripDryPlanWaypointLegs':W,'oldRoadToMouthOnly':sum(W[:-1]),
                   'chamberToOldRoad':len(walking(y,CHAMBER,OLD_ROAD))-1,'retreatVisualBlocker':second,'firstMouthSightBreakEdgesFromWatch':break_edges,
                   'firstShelteredRetreatFeet':break_feet,'continuouslyScreenedSuffixEdges':len(screened)-1,
                   'actualCoveredBurrowRock':roof,'newAndChangedPackets':len(D),'voxelsInFixture':voxels,
                   'newDryVoxels':len(add),'nativeClient':False,'wildAggrOrDropsActivated':False}
    rows=json.loads(signed.read_bytes())['candidateWaypoints'];g=PooledNativeRouteGraph(candidate,C)
    a=g.distances(CENTRAL,{tuple(w['feet']) for w in rows})
    distances={}
    for realm in ('articuno','zapdos','moltres'):
        s=[r for r in rows if r['realm']==realm];h=next(tuple(w['feet']) for w in s if w['category']=='sanctuary')
        found={tuple(r['feet']) for r in s}
        if realm=='moltres':found|={SITE,OLD_ROAD,SEAM,WATCH,RETREAT,CHAMBER}
        d=g.distances(h,found)
        if realm=='moltres':distances.update({'emberwellToMouth':d[SITE],'emberwellToRoad':d[OLD_ROAD],
             'emberwellToShoulder':d[SEAM],'emberwellToWatch':d[WATCH],'emberwellToRetreat':d[RETREAT],'emberwellToChamber':d[CHAMBER]})
        for w in s:
            p=tuple(w['feet']);need((a[p],d[p])==(w['steps_from_archive'],w['steps_from_sanctuary']),'Old signed route drift')
    distances['blackglassToMouth']=g.distances(BLACKGLASS,{SITE})[SITE]
    distances['ashenCrownToMouth']=g.distances(ASHEN,{SITE})[SITE]
    need(distances['blackglassToMouth']<1300 and distances['ashenCrownToMouth']<1700,'Natural progression checkpoint too distant')
    return {'candidate':C,'oldCampaignSignedDistancesPreserved':42,'oldSignedDestinationsPreserved':21,
            'candidateProgressionTravel':distances,'runtimeActivated':False,'nativeClient':False}

if __name__=='__main__':
    p=ArgumentParser(description=__doc__)
    for k in ('original','parent','candidate','signed'):p.add_argument(k,type=Path)
    p.add_argument('--fixture',type=Path);p.add_argument('--local',action='store_true')
    print(json.dumps(check(**vars(p.parse_args())),indent=2))
