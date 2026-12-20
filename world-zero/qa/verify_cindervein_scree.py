"""Cindervein Larvitar L7 native scree, retreat and route progression proof."""
from argparse import ArgumentParser
from pathlib import Path
from zipfile import ZipFile

import json,sys
ROOT=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(ROOT),str(ROOT/'continental'),str(ROOT/'platform')]
from cindervein_scree import (OLD,PARENT,REGION,SEAM,SITE,WATCH,RETREAT,KILNWARD,HOME,BLACKGLASS,ASHEN,
                            digest,records,decode,rebuild_region,zip_item,need,read,eye,walking,standable)
from pooled_native_route_graph import PooledNativeRouteGraph
from compare_landscape_routes import CENTRAL
from compose_realm_accesses import REFERENCE

C='f0d45d30351411f4fc07d7cab3261c2954eeb69ba343b80eca8bb48be0eaf66f'
PROGRAM=(KILNWARD,SEAM,RETREAT,WATCH,SITE)

def check(original,parent,candidate,signed,fixture=None,local=False):
    need(tuple(digest(p.read_bytes()) for p in (original,parent,candidate,signed))==(OLD,PARENT,C,REFERENCE),'Unreviewed Cindervein branch or baseline')
    if fixture or local:
        with ZipFile(parent) as a,ZipFile(candidate) as b:
            meta=json.loads(b.read('geometry-receipt.json'));p=meta['composition']['cinderveinScree']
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
            x,y=read(f),read(g);add=y.keys()-x.keys();W=[len(walking(y,a,b))-1 for a,b in zip(PROGRAM,PROGRAM[1:])]
            need(len(add)==p['addedDryVoxels'] and len(y)-len(x)==len(add),'Exact native addition count changed')
            need(W[0]==len(walking(x,KILNWARD,SEAM))-1==13,'Signed earlier road stance distance drift')
            watch=SITE[0]+.5,SITE[1]+.9,SITE[2]+.5
            first=eye(y,WATCH,watch);second=eye(y,RETREAT,watch)
            need(first is None and second in add,'Native geometry no longer hides the mouth from the retreat')
            initially=walking(y,WATCH,RETREAT)
            break_edges,break_feet=next((i,q) for i,q in enumerate(initially) if eye(y,q,watch))
            exposed=frozenset((x,z) for x,k,z in y
                             if standable(y,(x,k+1,z)) and eye(y,(x,k+1,z),watch) is None)
            screened=walking(y,break_feet,RETREAT,forbidden=exposed)
            need(break_edges==20 and len(screened)-1==2 and all(eye(y,q,watch) for q in screened),
                 'No continuously screened dry tail to retreat decision')

            cover=(-1103,138,2336)
            quick=walking(y,WATCH,cover);need(len(quick)-1==5 and eye(y,cover,watch) in add,'Near dry rock cover does not work')
            species_column={m for (x,k,z),m in y.items() if (x,z)==(SITE[0],SITE[2]) and k>=SITE[1]}
            need(not species_column,'Larvitar placement is inside a roofed chamber, not exposed scree')
            if fixture:
                blob=rebuild_region(r,D);meta['regions']={REGION:{'sha256':digest(blob),'chunks':len(D),'dry_blocks':voxels}}
                meta['terrain_chunks']=len(D);meta['dry_blocks']=voxels
                with ZipFile(fixture,'x') as z:
                    zip_item(z,REGION,blob);zip_item(z,'geometry-receipt.json',json.dumps(meta,sort_keys=True).encode()+b'\n')
                    zip_item(z,'README.txt',b'Cindervein Gully changed native packet subset only. No Larvitar or gameplay.')
            return {'candidate':C,'roundTripDryPlanWaypointLegs':W,'oldRoadToScreeViaWaypoints':sum(W),'retreatVisualBlocker':second,'firstHabitatSightBreakEdgesFromWatch':break_edges,
                   'firstShelteredRetreatFeet':break_feet,'continuouslyScreenedSuffixEdges':len(screened)-1,
                   'nearRockCoverFeet':cover,'nearRockCoverEdges':len(quick)-1,'nearCoverNotAContinuouslyScreenedExit':True,
                   'habitatFloor':y[SITE[0],SITE[1]-1,SITE[2]],'exposedRooflessScree':True,'newAndChangedPackets':len(D),'voxelsInFixture':voxels,
                   'newDryVoxels':len(add),'nativeClient':False,'wildSpecimenOrDropsActivated':False}
    rows=json.loads(signed.read_bytes())['candidateWaypoints'];g=PooledNativeRouteGraph(candidate,C)
    a=g.distances(CENTRAL,{tuple(w['feet']) for w in rows})
    distances={}
    for realm in ('articuno','zapdos','moltres'):
        s=[r for r in rows if r['realm']==realm];h=next(tuple(w['feet']) for w in s if w['category']=='sanctuary')
        found={tuple(r['feet']) for r in s}
        if realm=='moltres':found|={SITE,KILNWARD,SEAM,WATCH,RETREAT}
        d=g.distances(h,found)
        if realm=='moltres':distances.update({'emberwellToScree':d[SITE],'emberwellToRoad':d[KILNWARD],
             'emberwellToShoulder':d[SEAM],'emberwellToWatch':d[WATCH],'emberwellToRetreat':d[RETREAT]})
        for w in s:
            p=tuple(w['feet']);need((a[p],d[p])==(w['steps_from_archive'],w['steps_from_sanctuary']),'Old signed route drift')
    distances['blackglassToScree']=g.distances(BLACKGLASS,{SITE})[SITE]
    distances['ashenCrownToScree']=g.distances(ASHEN,{SITE})[SITE]
    need(4400<=distances['emberwellToScree']<=5100 and distances['blackglassToScree']<1000,'Scree outside Lv7 signed progression band')
    return {'candidate':C,'oldCampaignSignedDistancesPreserved':42,'oldSignedDestinationsPreserved':21,
            'candidateProgressionTravel':distances,'runtimeActivated':False,'nativeClient':False}

if __name__=='__main__':
    p=ArgumentParser(description=__doc__)
    for k in ('original','parent','candidate','signed'):p.add_argument(k,type=Path)
    p.add_argument('--fixture',type=Path);p.add_argument('--local',action='store_true')
    print(json.dumps(check(**vars(p.parse_args())),indent=2))
