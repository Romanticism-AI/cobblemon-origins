"""Exact existing weatherhouse F040 sheltered hover candidate, never an ordinary dry spawn."""
from argparse import ArgumentParser
from collections import deque
from fractions import Fraction as F
from math import ceil,floor,hypot
from pathlib import Path
from zipfile import ZipFile
import json,sys
W=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(W/p) for p in ('','continental','qa','platform','zapdos','moltres','wildlife','wildlife/renewable_population','articuno','economy')]
from late_cold_shore_habitats import wide,JAR,ROT
from main_route_rock_relief import solids
from macro_native_landmass_build import h,need
from verify_macro_late_landmarks import native_dry_graph,distances,ray
from verify_fulgar_turtwig_independent_bank import path,eye

BASE='e5494ae5ba44dad4bafcf77a896cf494a04aa126cee4f57f11e6bd153e1b707c'
OLD='acc26b5883ab073938966b62e6443ae4d3a773e0bcb2d17293fd9cd6af63bde1'
BED=(1763,133,-680);OBS=(1763,133,-674);DUSK=(1773,133,-680)
P=[tuple(map(F,q)) for q in (('1763.5','134.5','-679.5'),('1763.5','135.5','-679.5'),('1763.5','135.5','-682.5'),('1760.5','135.5','-677.5'),('1763.5','135.5','-679.5'),('1763.5','134.5','-679.5'))]
AIR=[(1762,134,-675),(1762,134,-676),(1762,134,-677),(1762,134,-678),(1762,134,-679),(1762,134,-680),(1761,134,-680),(1761,135,-680),(1761,135,-681),(1761,135,-682),(1761,135,-683)]
WEST=(1753,133,-674);SOUTH=(1763,133,-665)
def sweep(a,b,lower,upper):
    """Exact closed swept box vs closed voxel: touching a solid is rejected."""
    d=tuple(v-u for u,v in zip(a,b));out=set()
    for x in range(floor(min(a[0],b[0])+lower[0])-1,floor(max(a[0],b[0])+upper[0])+1):
        for y in range(floor(min(a[1],b[1])+lower[1])-1,floor(max(a[1],b[1])+upper[1])+1):
            for z in range(floor(min(a[2],b[2])+lower[2])-1,floor(max(a[2],b[2])+upper[2])+1):
                lo,hi=F(0),F(1);ok=True
                for u,v,q,L,U in zip(a,d,(x,y,z),lower,upper):
                    left,right=F(q)-U,F(q+1)-L
                    if not v:
                        if not left<=u<=right:ok=False;break
                    else:
                        x0,x1=(left-u)/v,(right-u)/v;lo=max(lo,min(x0,x1));hi=min(hi,max(x0,x1))
                if ok and lo<=hi:out.add((x,y,z))
    return out
def point(a,b,t):return tuple(u+(v-u)*t for u,v in zip(a,b))
def centers(a,b,body_height=F(1,2)):
    # Sample every grid-plane crossing, either adjacent interval midpoint, and endpoints:
    # floor(x/z) and ceil(y+bodyHeight) stay fixed within each open interval.
    cut={F(0),F(1)}
    for u,v,offset in zip(a,b,(F(0),body_height,F(0))):
        if u!=v:
            for k in range(floor(min(u,v)+offset),ceil(max(u,v)+offset)+1):
                t=(F(k)-offset-u)/(v-u)
                if 0<=t<=1:cut.add(t)
    q=sorted(cut);cut.update((l+r)/2 for l,r in zip(q,q[1:]))
    return {point(a,b,t) for t in cut}
def verify(candidate,old,jar,rotation):
    need(tuple(h(p.read_bytes()) for p in (candidate,old,jar,rotation))==(BASE,OLD,JAR,ROT),'wrong exact archive or released species source')
    r=next(r for r in json.loads(rotation.read_bytes())['rows'] if r['family']=='F040');b=r['declaredBody']
    need(r['species']=='Dreepy' and b['conservativeWidth']==.75 and b['conservativeHeight']==.5 and not r['groundModelAllowed'] and r['flyCapableDeclared'],'wrong F040 aerial declaration')
    with ZipFile(jar) as j:
        blob=j.read(r['speciesNativePath']);sp=json.loads(blob)
        need(h(blob)==r['speciesNativeSha256'] and sp['hitbox']=={'fixed':b['fixed'],'height':b['rawHeight'],'width':b['rawWidth']} and sp['baseScale']==b['baseScale'] and sp['behaviour']['moving']==r['nativeDeclaredMoving'],'released Dreepy body or movement differs')
    with ZipFile(candidate) as c,ZipFile(old) as o:
        landmark=json.loads(c.read('geometry-receipt.json'))['composition']['zapdosStormShelterLandmarks']['sites']['Thunderhead Weatherhouse']
        sites=landmark['candidateStaticSites']
        need(tuple(sites['F040']['bed'])==BED and tuple(sites['F040']['observer'])==OBS and sites['F040']['level']==10 and tuple(sites['F041']['bed'])==DUSK and sites['F041']['level']==7,'actual independent west/east authored chambers differ')
        raw=wide(c,1767,-677,100);prior=wide(o,1767,-677,27)
    current={p:v for p,v in raw.items() if abs(p[0]-1767)<=27 and abs(p[2]+677)<=27}
    need(current==prior,'weatherhouse actual native geometry changed')
    s=solids(raw);ng=native_dry_graph(s);d=distances(ng,OBS)
    need(OBS in ng and raw.get((BED[0],BED[1]-1,BED[2]))=={'Name':'minecraft:andesite'},'actual dry observer/floor marker missing')
    body=set();low=set();visible=set();roof_points=set()
    for a,c in zip(P,P[1:]):
        body|=sweep(a,c,(-F(1,2),-F(1,4),-F(1,2)),(F(1,2),F(3,4),F(1,2)))
        low|=sweep(a,c,(-F(1,2),-F(1),-F(1,2)),(F(1,2),-F(1,2),F(1,2)))
        n=ceil(sum(abs(u-v) for u,v in zip(a,c))*4)
        visible.update(point(a,c,F(i,n)) for i in range(n+1));roof_points|=centers(a,c)
    need(len(body)==73 and len(low-body)==32 and not (body|low)&raw.keys(),'closed exact body or below-air envelope differs')
    need(len(visible)==68 and all(not ray(s,eye(OBS),(p[0],p[1]+F(1,4),p[2])) for p in visible),'exact sampled eye-ray obstructed')
    roofs={}
    for p in visible|roof_points:
        x,z=floor(p[0]),floor(p[2]);lo=ceil(p[1]+F(1,2))
        roof=next(((x,y,z) for y in range(lo,lo+6) if (x,y,z) in s),None)
        need(roof is not None,'continuous centerline leaves overhead shelter')
        roofs[roof]=raw[roof]
    air=set()
    for x,y,z in AIR:air.update((x+i,yy,z+k) for i in (-1,0,1) for k in (-1,0,1) for yy in (y,y+1))
    need(not air&raw.keys(),'old actual exterior approach is obstructed')
    blocked={p for p in ng if (hypot(p[0]-DUSK[0],p[2]-DUSK[2])<=3 or hypot(p[0]-1762,p[2]+680)<=2) and p!=OBS}
    pa=path(ng,OBS,WEST,blocked);pb=path(ng,OBS,SOUTH,blocked|set(pa[1:]))
    need(len(pa)==13 and len(pb)==10 and not set(pa[1:])&set(pb[1:]),'independent dry player withdrawals differ')
    need(len(path(ng,WEST,OBS,blocked|set(pb[1:])))==len(pa) and len(path(ng,SOUTH,OBS,blocked|set(pa[1:])))==len(pb),'reciprocal dry player withdrawals differ')
    return {'schema':'origins/thunderhead-dreepy-static-sheltered-hover/1','archive':BASE,'priorExactArchive':OLD,'family':'F040','species':'Dreepy','canonicalPlacement':r['canonicalPlacements'],'declaredBody':b,'releasedSpeciesSha256':r['speciesNativeSha256'],'actualUnchangedLocalRawCells':len(prior),'actualOldFloorMarker':BED,'actualPlayerDryObserver':OBS,'independentEastDuskullFloorMarker':DUSK,'actualContinuousSweptBodyAir':sorted(body),'actualDistinctBelowBodyAir':sorted(low-body),'actualHoverLoop':[[float(v) for v in p] for p in P],'actualMaximumSampleL1Distance':.25,'actualClearSampledEyeRays':len(visible),'actualContinuousCenterlineRoofIntervalAndBoundarySamples':len(roof_points),'actualRoofWitnesses':[[p,roofs[p]] for p in sorted(roofs)],'actualOpenExteriorApproachCenters':AIR,'actualOpenExteriorApproachAir':sorted(air),'actualDryWesternWithdrawal':pa,'actualDrySouthernWithdrawal':pb,'actualDryReciprocalSteps':[len(pa)-1,len(pb)-1],'actualLocalDryReachableCells':len(d),'runtimeNativeBodyRecheckRequired':True,'nativeFlightBehaviorApproved':False,'nativeSpawnApproved':False,'nativeActivation':False,'original72BedsRepinned':False,'newTerrainAdded':False}
if __name__=='__main__':
    p=ArgumentParser()
    for k in ('candidate','old','jar','rotation'):p.add_argument(k,type=Path)
    print(json.dumps(verify(**vars(p.parse_args())),sort_keys=True,indent=2))
