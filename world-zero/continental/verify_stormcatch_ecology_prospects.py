"""Existing OFF Stormcatch V3 real L4 dry fen/canopy prospects, no new authority."""
from argparse import ArgumentParser
from collections import Counter
from fractions import Fraction as F
from math import hypot
from pathlib import Path
from zipfile import ZipFile
import json,sys
W=Path(__file__).resolve().parents[1];sys.path[:0]=[str(W/p)for p in ('','continental','qa','platform','zapdos','moltres','wildlife','wildlife/renewable_population','articuno','economy')]
from late_cold_shore_habitats import wide,JAR,ROT
from main_route_rock_relief import solids
from macro_native_landmass_build import h,need
from verify_macro_late_landmarks import native_dry_graph,distances,ray
from verify_fulgar_turtwig_independent_bank import path,eye
V3='75f6a1069066f1ade63de2c9ecd35e618306e99e26bd2466728b580d355a828c'
V4='8730bb8765c1ad7eb9960a88254cac2945db1331154367e4098af393f698b5fa'
V6='4ac05523217dd39d6334a84ae5078ed21ee83f53d8d5116727ab75548b09b63b'
POLICY='764a16c2ad866b0fe880a8f403738267084f13d9e86bc04048de7de16c57a533'
START=(1728,70,300);ANCH=(1534,69,672)
SITES={'F036':{'species':'Bulbasaur','role':'Mage','niche':'Drained sunny fen edge','bed':(1777,65,300),'observer':(1768,65,300),'a':(1779,65,304),'b':(1753,66,300),'steps':[49,40],'onward':[55,25],'materialCounts':[17,63,0,0]},
       'F037':{'species':'Caterpie','role':'Hunter','niche':'Low broadleaf canopy','bed':(1805,68,163),'observer':(1801,67,171),'a':(1816,68,171),'b':(1805,67,182),'steps':[214,202],'onward':[217,195],'materialCounts':[0,81,8,24]}}
PROSPECTS=[((1775,65,309),(1776,66,309),57),((1786,64,275),(1787,65,275),84),((1790,64,280),(1791,65,280),83)]
def verify(candidate,jar,rotation,policy):
    scope=h(candidate.read_bytes());need(scope in (V3,V4,V6) and tuple(h(p.read_bytes())for p in (jar,rotation,policy))==(JAR,ROT,POLICY),'wrong exact current ecology source')
    rows={r['family']:r for r in json.loads(rotation.read_bytes())['rows']}
    old=json.loads(policy.read_bytes())['rows'];need(len(old)==72,'wrong prior native 72')
    previous=[p['bed']for p in old if p['realm']=='Zapdos'];need(len(previous)==24,'wrong prior Zapdos 24')
    with ZipFile(candidate)as a:
        raw=wide(a,1792,240,125);m=json.loads(a.read('geometry-receipt.json'))['composition']['stormcatchBasin']
        district=wide(a,1700,450,260)
    g0=native_dry_graph(solids(district));anchor=distances(g0,ANCH)
    need(anchor[START]==distances(g0,START)[ANCH]==566==abs(START[0]-ANCH[0])+abs(START[2]-ANCH[2]),'actual signed Reedglass district approach differs')
    del district,g0,anchor
    s=solids(raw);ng=native_dry_graph(s);d=distances(ng,START)
    need(len(d)==56899 if scope==V3 else len(d)>55000 if scope==V6 else len(d)>56000,'actual bounded new watershed connected stances differ')
    result=[]
    with ZipFile(jar)as j:
        for f,v in SITES.items():
            r=rows[f];b=r['declaredBody'];canonical=next(x for x in r['canonicalPlacements']if x['realm']=='Zapdos')
            need(r['species']==v['species'] and canonical['district']=='Reedglass Sluice' and canonical['level']=='4' and canonical['niche']==v['niche']and r['groundModelAllowed'],'canonical L4 ecology identity differs')
            blob=j.read(r['speciesNativePath']);sp=json.loads(blob);need(h(blob)==r['speciesNativeSha256'] and sp['hitbox']=={'fixed':b['fixed'],'height':b['rawHeight'],'width':b['rawWidth']} and sp['baseScale']==b['baseScale'],'released native body differs')
            BED,OBS,A,B=(v[k]for k in ('bed','observer','a','b'));x,y,z=BED
            support={(x+i,y-1,z+k)for i in(-1,0,1)for k in(-1,0,1)};air={(x+i,yy,z+k)for i in(-1,0,1)for k in(-1,0,1)for yy in range(y,y+3)}
            need(all(raw.get(q)=={'Name':'minecraft:moss_block'}for q in support)and not air&raw.keys(),'native firm moss body footprint differs')
            counts=Counter(raw.get((a,b0,c),{}).get('Name','air')for a in range(x-4,x+5)for c in range(z-4,z+5)for b0 in range(y-2,y+12))
            roof=sum(any(raw.get((a,yy,c),{}).get('Name')=='minecraft:oak_leaves'for yy in range(y+3,y+10))for a in range(x-2,x+3)for c in range(z-2,z+3))
            need([counts['minecraft:clay'],counts['minecraft:moss_block'],counts['minecraft:oak_log'],roof]==v['materialCounts'],'actual fen/canopy niche differs')
            if f=='F037':
                rooted=[]
                for a,yy,c,var in m['actualTreeRoots']:
                    if hypot(a-x,c-z)<=4 and raw.get((a,yy+1,c),{}).get('Name')=='minecraft:oak_log'and raw.get((a,yy,c),{}).get('Name')=='minecraft:moss_block':rooted.append((a,yy,c))
                need(rooted,'actual low broadleaf site lacks real rooted oak')
            else:rooted=[];need(not any(x-2<=xx<=x+2 and z-2<=zz<=z+2 and yy>=y+3 for xx,yy,zz in raw),'actual sunny fen not exposed')
            need([d[BED],d[OBS]]==v['steps'] and all(d[p]==abs(p[0]-START[0])+abs(p[2]-START[2])for p in (BED,OBS)),'actual local shortest dry routes differ')
            need(all(566+d[p]==abs(p[0]-ANCH[0])+abs(p[2]-ANCH[2])for p in (BED,OBS)),'actual regional route does not meet global horizontal lower bound')
            nearest=min(hypot(x-a,z-c)for a,b0,c in previous);need(nearest>300,'old72 physical slot alias')
            target=(F(2*x+1,2),F(y)+F(str(b['conservativeHeight']))/2,F(2*z+1,2));need(not ray(s,eye(OBS),target),'actual body observer ray obstructed')
            blocked={p for p in ng if any(hypot(p[0]-w['bed'][0],p[2]-w['bed'][2])<=3 for w in SITES.values())and p!=OBS}
            pa=path(ng,OBS,A,blocked);pb=path(ng,OBS,B,blocked|set(pa[1:]))
            need(len(pa)==len(pb)==16 and not set(pa[1:])&set(pb[1:]) and len(path(ng,A,OBS,blocked|set(pb[1:])))==16 and len(path(ng,B,OBS,blocked|set(pa[1:])))==16,'actual local reciprocal withdrawal differs')
            wa=path(ng,A,START,blocked);wb=path(ng,B,START,blocked);need([len(wa)-1,len(wb)-1]==v['onward'] and len(path(ng,START,A,blocked))==len(wa)and len(path(ng,START,B,blocked))==len(wb),'actual onward reciprocal gate paths differ')
            result.append({'family':f,'species':v['species'],'role':v['role'],'canonicalPlacement':canonical,'actualBodySupportRaw':[[q,raw[q]]for q in sorted(support)],'actualBodyAir':sorted(air),'actualIndependentCandidateBed':BED,'actualIndependentObserver':OBS,'releasedSpeciesSha256':r['speciesNativeSha256'],'declaredBody':b,'actualClayMossOakLogAndRoofCounts':v['materialCounts'],'actualNativeRootedOak':rooted,
                           'actualNearestOldPhysicalBedHorizontalDistance':nearest,'actualGateToBedAndObserverSteps':v['steps'],'actualReedglassDistrictToBedAndObserverSteps':[566+n for n in v['steps']],'actualDryBodyRayClear':True,
                           'actualTwoDisjointLocalWithdrawals':[pa,pb],'actualLocalReciprocalSteps':[15,15],'actualOnwardGatePaths':[wa,wb],'actualOnwardGateReciprocalSteps':v['onward'],'actualIndependentGlobalOnward':False,'nativeBodyRecheckRequired':True,'nativeBehaviorApproved':False,'nativeSpawnApproved':False})
    prospects=[]
    for p,O,k in PROSPECTS:
        need(raw.get(p)=={'Name':'minecraft:clay'}and d[O]==k and ray(s,eye(O),(F(2*p[0]+1,2),F(2*p[1]+1,2),F(2*p[2]+1,2)))==[list(p)],'actual clay prospect first-hit or stand differs')
        prospects.append({'actualNativeClayBlock':p,'actualDryWorkStand':O,'actualGateToStandSteps':k,'actualReedglassDistrictViaGateSteps':566+k,'actualNativeFirstHitExact':True,'paidResourceAuthority':False})
    need(hypot(SITES['F036']['bed'][0]-SITES['F037']['bed'][0],SITES['F036']['bed'][2]-SITES['F037']['bed'][2])>130,'new candidate niches not well separated')
    return {'schema':'origins/stormcatch-actual-native-dry-ecology-prospects/1','archive':scope,'actualReedglassSignedDistrictAnchor':ANCH,'actualExistingGateApproach':START,'actualDistrictToGateReciprocalDrySteps':566,'actualBoundedBasinReachableStances':len(d),'actualCandidateHabitats':result,'actualClayProspects':prospects,'nativeActivation':False,'original72BedsRepinned':False,'newPaidResourceAuthority':False,'spawnRatesAssigned':False,'nativeCaptureApproved':False}
if __name__=='__main__':
    p=ArgumentParser()
    for k in ('candidate','jar','rotation','policy'):p.add_argument(k,type=Path)
    print(json.dumps(verify(**vars(p.parse_args())),sort_keys=True,indent=2))
