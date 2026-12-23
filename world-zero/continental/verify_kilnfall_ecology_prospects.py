"""Actual native separate canonical Blackglass L6 habitat prospects, OFF."""
from kilnfall_ash_basin import *
from verify_kilnfall_native_boundary import CAND,V2,V3,V4,V5,V6,V7
from verify_fulgar_turtwig_independent_bank import path,eye
from late_cold_shore_habitats import JAR,ROT
from math import hypot
from fractions import Fraction as F
from collections import Counter
POLICY='764a16c2ad866b0fe880a8f403738267084f13d9e86bc04048de7de16c57a533'
ANCHOR=(-1208,101,2053);START=(-1370,108,1918)
SITES={
'F063':{'species':'Axew','niche':'Broken volcanic ledge','bed':(-1434,101,1832),'obs':(-1430,100,1840),'radius':1,'a':(-1430,99,1855),'b':(-1415,96,1840),'steps':(150,138),'onward':123},
'F080':{'species':'Ponyta','niche':'Wide connected ash meadow','bed':(-1446,101,1745),'obs':(-1442,101,1753),'radius':2,'a':(-1442,101,1768),'b':(-1427,101,1753),'steps':(249,237),'onward':222}}
def verify(candidate,jar,rotation,policy):
    scope=h(candidate.read_bytes());need(scope in(CAND,V2,V3,V4,V5,V6,V7)and tuple(h(p.read_bytes())for p in(jar,rotation,policy))==(JAR,ROT,POLICY),'wrong exact current habitat sources')
    rows={r['family']:r for r in json.loads(rotation.read_bytes())['rows']};old=json.loads(policy.read_bytes())['rows'];previous=[p['bed']for p in old if p['realm']=='Moltres'];need(len(old)==72 and len(previous)==24,'old72 realm scope differs')
    with ZipFile(candidate)as a:raw=wide(a,-1390,1860,120);district=wide(a,-1370,1900,255)
    s=solids(raw);ng=native_dry_graph(s);d=distances(ng,START);g0=native_dry_graph(solids(district))
    need(distances(g0,ANCHOR)[START]==distances(g0,START)[ANCHOR]==365 and (len(d)==55886 if scope==CAND else len(d)>55000),'Blackglass approach or new basin reach differs');del district,g0
    result=[]
    with ZipFile(jar)as j:
        for f,v in SITES.items():
            r=rows[f];b=r['declaredBody'];canon=next(x for x in r['canonicalPlacements']if x['realm']=='Moltres')
            need(r['species']==v['species'] and canon['district']=='Blackglass Hoist' and canon['level']=='6' and canon['niche']==v['niche']and r['groundModelAllowed'],'actual canonical Blackglass L6 species differs')
            blob=j.read(r['speciesNativePath']);sp=json.loads(blob);need(h(blob)==r['speciesNativeSha256']and sp['hitbox']=={'fixed':b['fixed'],'height':b['rawHeight'],'width':b['rawWidth']}and sp['baseScale']==b['baseScale'],'released body differs')
            BED,OBS,A,B=v['bed'],v['obs'],v['a'],v['b'];x,y,z=BED;R=v['radius']
            support={(x+i,y-1,z+k)for i in range(-R,R+1)for k in range(-R,R+1)};air={(x+i,q,z+k)for i in range(-R,R+1)for k in range(-R,R+1)for q in range(y,y+3)}
            need(all(s.get(q)in ('minecraft:basalt','minecraft:smooth_basalt','minecraft:blackstone','minecraft:tuff','minecraft:red_terracotta','minecraft:gray_terracotta')for q in support)and not air&raw.keys(),'actual native firm body support/head envelope differs')
            floor=Counter(s.get((x+i,y-1,z+k),'air')for i in range(-5,6)for k in range(-5,6))
            if f=='F063':
                clast=(x+1,y,z-3);need(any(s.get((x+i,y+q,z+k))in ('minecraft:smooth_basalt','minecraft:blackstone')for i in range(-4,5)for k in range(-4,5)for q in range(4)),'actual broken basalt ledge absent')
            else:need(floor['air']==0 and sum(floor.values())==121,'actual broad ash meadow support not continuous')
            target=(F(2*x+1,2),F(y)+F(str(b['conservativeHeight']))/2,F(2*z+1,2));need(not ray(s,eye(OBS),target),'actual native body ray obstructed')
            need((d[BED],d[OBS])==v['steps'],'actual dry route steps differ')
            nearest=min(hypot(x-a,z-c)for a,b0,c in previous);need(nearest>200,'candidate aliases old72 physical bed')
            deny={p for p in ng if any(hypot(p[0]-w['bed'][0],p[2]-w['bed'][2])<=3 for w in SITES.values())and p!=OBS}
            pa=path(ng,OBS,A,deny);pb=path(ng,OBS,B,deny|set(pa[1:]));need(len(pa)==len(pb)==16 and not set(pa[1:])&set(pb[1:])and len(path(ng,A,OBS,deny|set(pb[1:])))==16 and len(path(ng,B,OBS,deny|set(pa[1:])))==16,'actual disjoint local reciprocal withdrawals differ')
            wa=path(ng,A,START,deny);wb=path(ng,B,START,deny);need(len(wa)==len(wb)==v['onward']+1 and len(path(ng,START,A,deny))==len(wa)and len(path(ng,START,B,deny))==len(wb),'actual reciprocal onward gate paths differ')
            result.append({'family':f,'species':v['species'],'canonicalPlacement':canon,'actualBed':BED,'actualObserver':OBS,'actualNativeReleasedSpeciesSha256':r['speciesNativeSha256'],'declaredBody':b,'actualExactFullSupport':[[q,raw[q]]for q in sorted(support)],'actualFullBodyAir':sorted(air),'actualLocal11x11FloorCounts':dict(floor),'actualIndependentEyeRayClear':True,'actualNearestExistingPhysicalBed':nearest,'actualGateToBedAndObserverSteps':v['steps'],'actualBlackglassAnchorToBedAndObserverViaGate':[365+k for k in v['steps']],'actualTwoDisjointLocalReciprocalWithdrawals':[pa,pb],'actualLocalReciprocalSteps':[15,15],'actualOnwardGatePaths':[wa,wb],'actualOnwardGateReciprocalSteps':[v['onward']]*2,'actualIndependentGlobalOnward':False,'nativeBodyRecheckRequired':True,'nativeSpawningApproved':False})
    p,q=(v['bed']for v in SITES.values());need(hypot(p[0]-q[0],p[2]-q[2])>80,'independent niches too close')
    return {'schema':'origins/kilnfall-native-static-blackglass-habitats/1','archive':scope,'actualBlackglassDistrictAnchor':ANCHOR,'actualStableGateApproach':START,'actualDistrictToGateReciprocalDrySteps':365,'actualBoundedBasinReachableStances':len(d),'actualSeparateHabitatCandidates':result,'original72BedsRepinned':False,'spawnRatesAssigned':False,'nativeActivation':False,'visualApproval':False}
if __name__=='__main__':
    p=ArgumentParser()
    for k in ('candidate','jar','rotation','policy'):p.add_argument(k,type=Path)
    print(json.dumps(verify(**vars(p.parse_args())),sort_keys=True,indent=2))
