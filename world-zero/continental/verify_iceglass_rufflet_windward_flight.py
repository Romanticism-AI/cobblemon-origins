"""Exact existing broader Iceglass windward crag F019 landing+flight geometry, OFF."""
from argparse import ArgumentParser
from fractions import Fraction as F
from math import ceil,hypot
from pathlib import Path
from zipfile import ZipFile
import csv,json,sys
W=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(W/p)for p in ('','continental','qa','platform','zapdos','moltres','wildlife','wildlife/renewable_population','articuno','economy')]
from late_cold_shore_habitats import wide,JAR
from main_route_rock_relief import solids,guard_data
from macro_native_landmass_build import h,need
from verify_macro_late_landmarks import native_dry_graph,distances,ray
from verify_fulgar_turtwig_independent_bank import path,eye
from verify_thunderhead_dreepy_hover_envelope import sweep,point,BASE
WOODLAND='60f6fb65d47625e172bd1fa30ecf02b56b9fe2e152927be467a9bc515f01eeba'
POLICY='764a16c2ad866b0fe880a8f403738267084f13d9e86bc04048de7de16c57a533'
PLACEMENT='0cdd82ae235c4d31dfb343078a9763f158a43813ce8cafd3b8c46737ec9a82b1'
SPECIES='0cdac9340c3adeead275c94230ab85cc45d23220bbcc7a6f210e938e5b8d0499'
SP='data/cobblemon/species/generation5/rufflet.json'
BED=(-1503,128,-2015);OBS=(-1497,127,-2007);ROAD=(-1482,126,-1983);ICE=(-1450,123,-1902)
A=(-1489,127,-2000);B=(-1488,126,-1991)
P=[tuple(F(str(v))for v in p)for p in [(-1502.5,128.125,-2014.5),(-1502.5,132,-2014.5),(-1506.5,132,-2017.5),(-1506.5,132,-2014.5),(-1502.5,132,-2014.5),(-1502.5,128.125,-2014.5)]]
def verify(candidate,woodland,jar,policy,placement,guard,topo):
    need(tuple(h(p.read_bytes())for p in (candidate,woodland,jar,policy,placement))==(BASE,WOODLAND,JAR,POLICY,PLACEMENT),'wrong exact native source')
    with placement.open()as f:canonical=next(p for p in csv.DictReader(f,delimiter='\t')if p['family']=='F019' and p['realm']=='Articuno')
    need(canonical['district']=='Iceglass Relay' and canonical['level']=='7' and canonical['niche']=='Windward ice-free crags','canonical F019 district differs')
    with ZipFile(jar)as j:
        blob=j.read(SP);sp=json.loads(blob);b=sp['hitbox'];moving=sp['behaviour']['moving']
        need(h(blob)==SPECIES and b['width']==.8 and b['height']==1.2 and sp['baseScale']==.75 and moving['fly']['canFly'] and moving['walk']['walkSpeed']==.17,'released native Rufflet shape/motion differs')
    rows=json.loads(policy.read_bytes())['rows'];need(len(rows)==72,'wrong prior72')
    old=[p for p in rows if p['realm']=='Articuno'];original=next(r for r in old if r['family']=='F019')
    need(original['level']==6 and original['disposition']=='HELD' and original['bed']==[-1655,97,-1504],'old F019 held L6 identity changed')
    nearest=min(hypot(BED[0]-p['bed'][0],BED[2]-p['bed'][2])for p in old)
    need(49.5<nearest<49.6,'not distinct from old original beds')
    guard_set=guard_data(guard,topo)
    with ZipFile(candidate)as c,ZipFile(woodland)as o:
        raw=wide(c,-1464,-1989,110);prior=wide(o,BED[0],BED[2],27)
    s=solids(raw);ng=native_dry_graph(s);d=distances(ng,ROAD);i=distances(ng,ICE);x,y,z=BED
    need(d[BED]==53 and d[OBS]==39 and i[BED]==168 and i[OBS]==154,'actual canonical Iceglass district/road connection differs')
    support={(x+a,y-1,z+b)for a in(-1,0,1)for b in(-1,0,1)};air={(x+a,yy,z+b)for a in(-1,0,1)for b in(-1,0,1)for yy in range(y,y+5)}
    need(all(raw.get(q)=={'Name':'minecraft:andesite'}for q in support)and not air&raw.keys() and not {q[::2]for q in support}&guard_set,'actual ice-free rocky landing differs')
    heights={}
    for xx,yy,zz in s:
        if abs(xx-x)<=8 and abs(zz-z)<=8:heights[xx,zz]=max(yy,heights.get((xx,zz),-999))
    lo=min(heights,key=heights.get);hi=max(heights,key=heights.get)
    need(heights[hi]-heights[lo]==28 and y-1-heights[lo]==17,'actual windward rocky relief differs')
    body=set();cruise=set();samples=set();m=F(52,100)
    for a,b0 in zip(P,P[1:]):
        body|=sweep(a,b0,(-m,-F(12,100),-m),(m,F(132,100),m))
        if a[1]==b0[1]==P[1][1]:cruise|=sweep(a,b0,(-m,-F(1),-m),(m,-F(1,2),m))
        n=ceil(sum(abs(u-v)for u,v in zip(a,b0))*4);samples.update(point(a,b0,F(j,n))for j in range(n+1))
    need(len(body)==126 and len(cruise-body)==24 and not (body|cruise)&raw.keys(),'exact closed inflated flight air or cruising lower clearance differs')
    # True grounded touchdown at exact support top. Closed voxel contact
    # with the nine expected floor cubes is intentional; no overhanging
    # air collision is allowed along the final eighth-block vertical leg.
    landing=(F(2*x+1,2),F(y),F(2*z+1,2))
    touchdown=sweep(landing,P[0],(-m,F(0),-m),(m,F(132,100),m))
    need(touchdown&raw.keys()==support and not (touchdown-support)&raw.keys(),'true native touchdown corridor intersects non-ground volume')

    need(len(samples)==72 and all(not ray(s,eye(OBS),(p[0],p[1]+F(3,5),p[2]))for p in samples),'actual complete sampled flight eye rays differ')
    need(all(prior.get(q)==raw.get(q)for q in support|air|body|cruise|touchdown),'prior Woodland grounded and flight raw cells do not remain exact')
    blocked={p for p in ng if hypot(p[0]-x,p[2]-z)<=5 and p!=OBS}
    a=path(ng,OBS,A,blocked);b0=path(ng,OBS,B,blocked|set(a[1:]))
    need(len(a)==16 and len(b0)==26 and not set(a[1:])&set(b0[1:]),'independent local dry retreats differ')
    need(len(path(ng,A,OBS,blocked|set(b0[1:])))==len(a) and len(path(ng,B,OBS,blocked|set(a[1:])))==len(b0),'local reciprocal retreats differ')
    wa=path(ng,A,ROAD,blocked);wb=path(ng,B,ROAD,blocked)
    need(len(wa)==25 and len(wb)==15 and len(path(ng,ROAD,A,blocked))==len(wa) and len(path(ng,ROAD,B,blocked))==len(wb),'both onward same road reciprocal routes differ')
    return {'schema':'origins/iceglass-rufflet-windward-crag-static-flight/1','archive':BASE,'priorWoodland':WOODLAND,'original72Policy':POLICY,'family':'F019','species':'Rufflet','canonicalPlacement':canonical,'releasedSpeciesSha256':SPECIES,'releasedBody':sp['hitbox'],'releasedScale':sp['baseScale'],'releasedMoving':moving,'oldHeldL6Bed':original['bed'],
            'actualIndependentRockLanding':BED,'actualLandingSupportRaw':[[q,raw[q]]for q in sorted(support)],'actualGroundApproachAir':sorted(air),'actualDryObserver':OBS,'actualPriorNativeLandingAndFlightRawExact':len(support|air|body|cruise|touchdown),'actualDistinctOld72NearestHorizontalDistance':nearest,
            'actualSignedIceglassWhiteoutRoadAnchor':ROAD,'actualRoadToBedSteps':53,'actualRoadToObserverSteps':39,'actualIceglassAnchor':ICE,'actualIceglassToBedSteps':168,'actualIceglassToObserverSteps':154,'actualWindwardReliefMin':[lo[0],heights[lo],lo[1]],'actualWindwardReliefMax':[hi[0],heights[hi],hi[1]],'actualLocalReliefHeight':28,'actualDownSlopeHeight':17,
            'actualAirborneTakeoffReturnLoop':[[float(v)for v in p]for p in P],'actualContinuousInflatedBodyAir':sorted(body),'actualIndependentCruiseBelowAir':sorted(cruise-body),'actualClearSampledObserverRays':len(samples),'actualGroundedTouchdownSeparate':True,'actualTrueGroundedLanding':[float(v)for v in landing],'actualAirborneTransitionStart':[float(v)for v in P[0]],'actualTrueTouchdownSweepIntentionalSupport':sorted(touchdown&support),'actualTrueTouchdownSweepAir':sorted(touchdown-support),
            'actualIndependentDryRetreats':[a,b0],'actualLocalReciprocalSteps':[15,25],'actualOnwardRoadPaths':[wa,wb],'actualOnwardRoadReciprocalSteps':[24,14],'actualIndependentGlobalOnwardPaths':False,
            'newTerrainAdded':False,'oldHeldL6SlotRepinned':False,'nativeBodyRecheckRequired':True,'nativeFlightBehaviorApproved':False,'nativeAggressionApproved':False,'nativeSpawnApproved':False,'nativeActivation':False}
if __name__=='__main__':
    p=ArgumentParser()
    for k in ('candidate','woodland','jar','policy','placement','guard','topo'):p.add_argument(k,type=Path)
    print(json.dumps(verify(**vars(p.parse_args())),sort_keys=True,indent=2))
