"""Existing Whiteout L10 deep moraine floor F089 native large-body review, OFF."""
from argparse import ArgumentParser
from fractions import Fraction as F
from math import hypot
from pathlib import Path
from zipfile import ZipFile
import json,sys
W=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(W/p) for p in ('','continental','qa','platform','zapdos','moltres','wildlife','wildlife/renewable_population','articuno','economy')]
from late_cold_shore_habitats import wide,JAR,ROT
from main_route_rock_relief import solids,guard_data
from macro_native_landmass_build import h,need
from verify_macro_late_landmarks import native_dry_graph,distances,ray
from verify_fulgar_turtwig_independent_bank import path,eye
from verify_thunderhead_dreepy_hover_envelope import BASE
WOODLAND='60f6fb65d47625e172bd1fa30ecf02b56b9fe2e152927be467a9bc515f01eeba'
POLICY='764a16c2ad866b0fe880a8f403738267084f13d9e86bc04048de7de16c57a533'
BED=(-794,148,-2365);OBS=(-785,148,-2360);ANCH=(-694,166,-2330)
A=(-770,149,-2357);B=(-761,151,-2353)
def envelope(p):
    x,y,z=p
    return ({(x+i,y-1,z+j) for i in range(-2,3) for j in range(-2,3)},
            {(x+i,yy,z+j) for i in range(-2,3) for j in range(-2,3) for yy in range(y,y+5)})
def verify(candidate,woodland,jar,rotation,policy,guard,topo):
    need(tuple(h(p.read_bytes())for p in (candidate,woodland,jar,rotation,policy))==(BASE,WOODLAND,JAR,ROT,POLICY),'wrong exact source')
    r=next(r for r in json.loads(rotation.read_bytes())['rows']if r['family']=='F089');b=r['declaredBody'];g=guard_data(guard,topo)
    need(r['species']=='Onix' and b['conservativeWidth']==2 and b['conservativeHeight']==4 and r['groundModelAllowed'],'wrong stock Onix declaration')
    canonical=next(p for p in r['canonicalPlacements']if p['realm']=='Articuno')
    need(canonical['district']=='Whiteout Roost' and canonical['level']=='10' and canonical['niche']=='Deep channeled moraine floor','wrong F089 Articuno niche')
    with ZipFile(jar)as j:
        blob=j.read(r['speciesNativePath']);sp=json.loads(blob)
        need(h(blob)==r['speciesNativeSha256'] and sp['hitbox']=={'fixed':b['fixed'],'width':b['rawWidth'],'height':b['rawHeight']} and sp['baseScale']==b['baseScale'] and sp['behaviour']['moving']==r['nativeDeclaredMoving'],'released body or movement differs')
    rows=json.loads(policy.read_bytes())['rows'];need(len(rows)==72,'wrong old original72 roster')
    old=[p['bed']for p in rows if p['realm']=='Articuno'];need(len(old)==24,'wrong prior Articuno 24')
    nearest=min(hypot(BED[0]-x,BED[2]-z)for x,y,z in old);need(nearest>175,'not independent of original native seats')
    with ZipFile(candidate)as c,ZipFile(woodland)as o:
        raw=wide(c,-820,-2405,180);prior=wide(o,BED[0],BED[2],27)
    s=solids(raw);ng=native_dry_graph(s);d=distances(ng,ANCH)
    need(len(d)==9697 and d[BED]==135 and d[OBS]==121,'actual authored district approach differs')
    x,y,z=BED;top={}
    for xx,yy,zz in s:top[xx,zz]=max(yy,top.get((xx,zz),-999))
    sides=[]
    for a,bb in ((-22,-11),(12,23)):
        p=max(((xx,top[xx,zz],zz)for xx in range(x+a,x+bb)for zz in range(z-3,z+4)),key=lambda p:p[1])
        sides.append([p,p[1]-(y-1)])
    need([v[1]for v in sides]==[13,16],'actual opposed high moraine banks differ')
    valid=set()
    for p in ng:
        if abs(p[0]-x)>8 or abs(p[2]-z)>8 or p[1]!=y:continue
        support,air=envelope(p)
        if support<=raw.keys() and all(raw[q]['Name']=='minecraft:tuff'for q in support) and not air&raw.keys() and not {q[::2]for q in support}&g:
            valid.add(p)
    bodygraph={p:[q for q in ng[p]if q in valid]for p in valid};bodyd=distances(bodygraph,BED)
    need(len(valid)==25 and len(bodyd)==21 and max(bodyd.values())==12,'actual broad oversized cardinal mobility envelope differs')
    bodySupport=set();bodyAir=set()
    for p in bodyd:
        a,b0=envelope(p);bodySupport|=a;bodyAir|=b0
    need(all(prior.get(p)==raw.get(p)for p in bodySupport|bodyAir),'original actual Woodland body movement cells not exact')
    support,air=envelope(BED);target=(F(2*x+1,2),F(y+2),F(2*z+1,2))
    need(not ray(s,eye(OBS),target),'actual native Onix observer ray obstructed')
    blocked={p for p in ng if hypot(p[0]-x,p[2]-z)<=4 and p!=OBS}
    p=path(ng,OBS,A,blocked);q=path(ng,OBS,B,blocked|set(p[1:]))
    need(len(p)==19 and len(q)==32 and not set(p[1:])&set(q[1:]),'independent local dry retreats differ')
    need(len(path(ng,A,OBS,blocked|set(q[1:])))==len(p) and len(path(ng,B,OBS,blocked|set(p[1:])))==len(q),'reciprocal local dry retreats differ')
    wa=path(ng,A,ANCH,blocked);wb=path(ng,B,ANCH,blocked)
    need(len(wa)==104 and len(wb)==91 and len(path(ng,ANCH,A,blocked))==len(wa) and len(path(ng,ANCH,B,blocked))==len(wb),'both reciprocal onward local routes differ')
    capacity={p[::2]for p in d if abs(p[0]-x)<=14 and abs(p[2]-z)<=14}
    need(len(capacity)==433,'actual 29x29 broad lower channel dry capacity differs')
    return {'schema':'origins/whiteout-onix-deep-moraine-static-envelope/1','archive':BASE,'priorWoodland':WOODLAND,'priorOriginal72Policy':POLICY,'family':'F089','species':'Onix','canonicalPlacement':canonical,'declaredBody':r['declaredBody'],'releasedSpeciesSha256':r['speciesNativeSha256'],
            'actualNewIndependentCandidateBed':BED,'actualDryObserver':OBS,'actualBodySupportRaw':[[p,raw[p]]for p in sorted(support)],'actualBodyAir':sorted(air),'actualIndependentNearOldArticunoSeatHorizontalDistance':nearest,
            'actualNearbyOversizedFlatSupportBodyCenters':sorted(valid),'actualConnectedOversizedBodyCenters':sorted(bodyd),'actualLongestSameHeightCardinalBodyRoute':max(bodyd.values()),'actualConnectedBodyUnionSupportRaw':[[p,raw[p]]for p in sorted(bodySupport)],'actualConnectedBodyUnionAir':sorted(bodyAir),'actualPriorNativeBodyUnionRawExact':len(bodySupport|bodyAir),
            'actualOpposingNativeMoraineShoulders':sides,'actualClearRationalObserverRay':True,'actualDistrictAnchor':ANCH,'actualDistrictToBedSteps':135,'actualDistrictToObserverSteps':121,'actualBroadDryColumns':len(capacity),
            'actualIndependentLocalRetreatA':p,'actualIndependentLocalRetreatB':q,'actualLocalReciprocalSteps':[18,31],'actualOnwardA':wa,'actualOnwardB':wb,'actualOnwardReciprocalSteps':[103,90],'actualGlobalOnwardRoutesIndependent':False,
            'newTerrainAdded':False,'nativeBehaviorApproved':False,'nativeAggressionApproved':False,'nativeSpawnApproved':False,'nativeRuntimeBodyRecheckRequired':True,'nativeActivation':False,'original72BedsRepinned':False}
if __name__=='__main__':
    p=ArgumentParser()
    for k in ('candidate','woodland','jar','rotation','policy','guard','topo'):p.add_argument(k,type=Path)
    print(json.dumps(verify(**vars(p.parse_args())),sort_keys=True,indent=2))
