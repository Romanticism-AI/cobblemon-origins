"""Independently inspect native Redwash Flint Grotto for the canonical held F069.
Static source only: no actual spawn, entity state, battle, drop or capture.
"""
from argparse import ArgumentParser
from pathlib import Path
from zipfile import ZipFile
import json,math,sys
from collections import deque
from macro_water_species_candidates import h,need,read,air,dry,body_cells,canray,MOD,PREV
GEO='ce79585055bbf9a38bdbc86e5892c24d544e080ae9f08ca893b88418e583b6f5'
SHAPE='41d488b88d04d9cf6d15de1d0a7fdceb6f0260ef3affde327092ff4294ed58ef'
TOPO='4471e61fe1c81908b734fd890df230ddd65acb580cdcb7234d5b47b47122c9fd'
def build(archive,shape,topology,prior,mod):
    from verify_signed_population_late_commercial_map import geom
    read(archive,GEO);a=json.loads(read(shape,SHAPE));t=json.loads(read(topology,TOPO));old=json.loads(read(prior,PREV));read(mod,MOD)
    need(a['archive']==t['archive']==GEO and a['candidateRoot']=='F069' and a['candidateLevel']==5 and t['actualCaveStances']==102 and t['actualBedToExitSteps']==16 and t['actualObserverToExitSteps']==8 and t['lostPriorPairs']==t['shorterPriorPairs']==0 and t['runtimeActivated'] is False,'exact cave proof')
    r=next(x for x in old['rows'] if x['family']=='F069');c=r['canonicalPlacement']
    need(c['realm']=='Moltres' and c['district']=='Redwash Quarry' and c['level']=='5' and r['disposition']=='HELD_STATIC_BODY_RAY_OR_ECOLOGY','wrong previously held root')
    with ZipFile(archive) as gz,ZipFile(mod) as cz:
        n=cz.read(r['speciesNativePath']);j=json.loads(n)
        need(h(n)==r['speciesNativeSha256'] and j['behaviour']['moving']==r['nativeDeclaredMoving'] and j['behaviour']['moving']['swim']['canSwimInWater'] is False,'wrong actual species movement')
        cell,_,_=geom(gz);x,y,z=a['bed'];w=r['declaredBody']['conservativeWidth'];ht=r['declaredBody']['conservativeHeight'];feet=(x+.5,y,z+.5)
        b=body_cells(*feet,w,ht)
        envelope=[(x+dx,y+dy,z+dz) for dx in (-1,0,1) for dz in (-1,0,1) for dy in (0,1)]
        sup=[(x+dx,y-1,z+dz) for dx in (-1,0,1) for dz in (-1,0,1)]
        need(all(air(cell(p)) for p in set(b+envelope)) and all(dry(cell(p)) for p in sup),'actual conservative cave body envelope not clear')
        priorObserver=a['observer'];aim=(feet[0],feet[1]+ht*.6,feet[2])
        # The original marked observer has an obstructed sampled eye ray.
        # Search only actual dry connected cave stances from the signed exit.
        exitPos=tuple(a['exit']);distances={exitPos:0};front=deque([exitPos])
        def stance(q):
            a0,b0,c0=q
            return dry(cell((a0,b0-1,c0))) and all(air(cell((a0,b0+j,c0))) for j in (0,1))
        need(stance(exitPos),'signed cave exit body blocked')
        while front:
            cur=front.popleft();a0,b0,c0=cur
            if distances[cur]>=35:continue
            for dx,dz in ((1,0),(-1,0),(0,1),(0,-1)):
                for dy in (-1,0,1):
                    q=(a0+dx,b0+dy,c0+dz)
                    if q in distances or abs(q[0]-x)>20 or abs(q[2]-z)>14 or abs(q[1]-y)>4 or not stance(q):continue
                    # Step up/down requires the swept adjacent two-block body.
                    if dy==1 and not air(cell((a0,b0+2,c0))):continue
                    if dy==-1 and not air(cell((q[0],b0+1,q[2]))):continue
                    distances[q]=distances[cur]+1;front.append(q)
        need(distances.get(tuple(a['bed']))==16,'independent local dry bed exit length changed')
        visible=[]
        for q,n in distances.items():
            eye=(q[0]+.5,q[1]+1.62,q[2]+.5);d=math.dist(eye,aim)
            if 3<=d<=8 and canray(cell,eye,aim):visible.append((math.dist(q,priorObserver),n,d,q))
        need(visible,'no actual dry connected observer with sampled eye clearance')
        _,observerSteps,_,o=min(visible);eye=(o[0]+.5,o[1]+1.62,o[2]+.5)
        roof=[];raw=[]
        for dx in range(-2,3):
            for dz in range(-2,3):
                for h0 in range(y+2,y+6):
                    p=(x+dx,h0,z+dz);v=cell(p)
                    if dry(v):roof.append([p,v]);break
        need(len(roof)>=12,'cave roof not present near body')
        for p in sorted(set(b+envelope+sup)):raw.append([p,cell(p)])
    return {'schema':'origins/redwash-dwebble-static-candidate/1','geometry':GEO,'family':'F069','species':'Dwebble','canonical':c,'canonicalApproval':r['canonicalApproval'],'nativeSpeciesSha256':r['speciesNativeSha256'],'feetCenter':feet,'actualConservativeBodyWidth':w,'actualConservativeBodyHeight':ht,'exactBodyAndSupport':raw,'actualDryRoofColumns':len(roof),'roofRaw':roof,'originalObserverBlockedSampledRay':True,'observerFeet':o,'exitFeet':a['exit'],'dryBedToExitSteps':16,'dryObserverToExitSteps':observerSteps,'sampledEyeDistance':round(math.dist(eye,aim),4),'raySamplingOnly':True,'regionalMilestoneRequirement':3,'actualBboxRecheckRequired':True,'nativeBehaviorApproved':False,'runtimeActivated':False,'stage33AuthorityRepinned':False,'visualApproval':False}
if __name__=='__main__':
    p=ArgumentParser(description=__doc__)
    for k in ('archive','shape','topology','prior','mod'):p.add_argument(k,type=Path)
    print(json.dumps(build(**vars(p.parse_args())),sort_keys=True,indent=2))
