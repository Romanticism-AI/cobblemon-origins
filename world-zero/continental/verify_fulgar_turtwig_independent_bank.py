"""Verify an independent native dry L6 Turtwig bank without editing the old land."""
from argparse import ArgumentParser
from collections import deque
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

BASE='e5494ae5ba44dad4bafcf77a896cf494a04aa126cee4f57f11e6bd153e1b707c'
WOODLAND='60f6fb65d47625e172bd1fa30ecf02b56b9fe2e152927be467a9bc515f01eeba'
POLICY='764a16c2ad866b0fe880a8f403738267084f13d9e86bc04048de7de16c57a533'
BED=(2282,103,227);OBS=(2284,103,235);ANCHOR=(2381,113,227)
WEST=(2266,99,246);EAST=(2298,99,238)
OLD=(2263,103,268);OLDOBS=(2271,103,268)
ROOTS=((2276,104,228),(2290,101,228))
def eye(p):return F(2*p[0]+1,2),F(p[1]*100+162,100),F(2*p[2]+1,2)
def path(ng,start,goal,blocked):
    q=deque([start]);prev={start:None}
    while q:
        p=q.popleft()
        if p==goal:
            out=[]
            while p is not None:out.append(p);p=prev[p]
            return out[::-1]
        for n in ng.get(p,()):
            if n not in prev and n not in blocked:prev[n]=p;q.append(n)
    return []
def envelope(p):
    x,y,z=p
    return ({(x+i,y-1,z+j) for i in (-1,0,1) for j in (-1,0,1)},
            {(x+i,yy,z+j) for i in (-1,0,1) for j in (-1,0,1) for yy in range(y,y+3)})
def verify(candidate,woodland,policy,jar,rotation,guard,topo):
    need(tuple(h(p.read_bytes()) for p in (candidate,woodland,policy,jar,rotation))==(BASE,WOODLAND,POLICY,JAR,ROT),'wrong exact current, policy or released species source')
    g=guard_data(guard,topo);policy_rows=json.loads(policy.read_bytes())['rows'];need(len(policy_rows)==72,'wrong old native physical seat roster')
    p0=[p for p in policy_rows if p['slot']=='fulgar-leeward-basin-mareep/bed-01']
    need(len(p0)==1 and tuple(p0[0]['bed'])==OLD and tuple(p0[0]['observer'])==OLDOBS and p0[0]['family']=='F048' and p0[0]['role']=='Priest','old primary F048 identity differs')
    nearest=min(hypot(BED[0]-p['bed'][0],BED[2]-p['bed'][2]) for p in policy_rows)
    need(all(tuple(p['bed'])!=BED and tuple(p['observer'])!=OBS for p in policy_rows) and nearest>=20,'new independent Turtwig site aliases old physical roster')
    registry={r['family']:r for r in json.loads(rotation.read_bytes())['rows']};r=registry['F061']
    need(r['proposedRealm']=='Zapdos' and r['groundModelAllowed'] and r['physicalSlotPrimaryFamily']=='F048' and r['canonicalPlacement']['level']=='6','old independent Turtwig role/rotation context differs')
    with ZipFile(jar) as J:
        blob=J.read(r['speciesNativePath']);sp=json.loads(blob);b=r['declaredBody']
        need(h(blob)==r['speciesNativeSha256'] and sp['baseScale']==b['baseScale'] and sp['hitbox']=={'fixed':b['fixed'],'height':b['rawHeight'],'width':b['rawWidth']} and sp['behaviour']['moving']==r['nativeDeclaredMoving'],'released exact Turtwig body or movement declaration differs')
    with ZipFile(woodland) as a,ZipFile(candidate) as c:
        old=wide(a,BED[0],BED[2],140);current=wide(c,BED[0],BED[2],140)
    support,air=envelope(BED);os,oa=envelope(OLD)
    need(sum(current.get(p)=={'Name':'minecraft:moss_block'} for p in support)==6 and sum(current.get(p)=={'Name':'minecraft:andesite'} for p in support)==3 and not air&current.keys() and not {p[::2] for p in support}&g,'actual new firm moss/andesite body landing obstructed or protected')
    need(all(old.get(p)==current.get(p) for p in os|oa),'old F048 body raw cells changed')
    need(all(old.get(p)==current.get(p) for p in support|air),'new independent bank body raw states did not retain Woodland source')
    roots=[]
    for x,y,z in ROOTS:
        p=x,y,z;root=(x,y-1,z)
        need(current.get(p,{}).get('Name')=='minecraft:spruce_log' and current[p].get('Properties',{}).get('axis','y')=='y' and current.get(root,{}).get('Name') in ('minecraft:moss_block','minecraft:tuff','minecraft:andesite','minecraft:stone') and old.get(p)==current[p] and old.get(root)==current[root],'actual rooted spruce support differs')
        roots.append({'log':[p,current[p]],'support':[root,current[root]],'horizontalDistance':hypot(x-BED[0],z-BED[2])})
    fern=[]
    for p,s in current.items():
        if abs(p[0]-BED[0])<=15 and abs(p[2]-BED[2])<=15 and s['Name']=='minecraft:fern':
            q=p[0],p[1]-1,p[2]
            need(current.get(q)=={'Name':'minecraft:moss_block'} and old.get(p)==s and old.get(q)==current[q],'existing local fern ecology changed')
            fern.append({'host':[p,s],'support':[q,current[q]],'paidMaterialAuthority':False})
    need(len(fern)==11,'actual native local fern host roster differs')
    solid=solids(current);ng=native_dry_graph(solid);d=distances(ng,OBS);a=distances(ng,ANCHOR);o=distances(ng,OLDOBS)
    need(a[BED]==147 and a[OBS]==137 and o[BED]==52 and o[OBS]==46,'actual distinct rooted bank route spacing differs')
    target=F(2*BED[0]+1,2),F(BED[1])+F(str(b['conservativeHeight']))/2,F(2*BED[2]+1,2)
    need(not ray(solid,eye(OBS),target),'actual native dry Turtwig eye ray obstructed')
    capacity={p[::2] for p in d if abs(p[0]-BED[0])<=14 and abs(p[2]-BED[2])<=14 and p[::2] not in g}
    need(len(capacity)==540,'actual broad rooted dry habitat capacity differs')
    blocked={p for p in ng if hypot(p[0]-BED[0],p[2]-BED[2])<=2 and p!=OBS}
    pa=path(ng,OBS,WEST,blocked);pb=path(ng,OBS,EAST,blocked|set(pa[1:]))
    need(len(pa)==30 and len(pb)==20 and not set(pa[1:])&set(pb[1:]),'actual independent Turtwig withdrawals absent')
    need(len(path(ng,WEST,OBS,blocked|set(pb[1:])))==len(pa) and len(path(ng,EAST,OBS,blocked|set(pa[1:])))==len(pb),'actual reciprocal dry rooted withdrawals differ')
    wa=path(ng,WEST,ANCHOR,blocked|set(pb[1:]));wb=path(ng,EAST,ANCHOR,blocked|set(pa[1:]))
    need(len(wa)==145 and len(wb)==121 and len(path(ng,ANCHOR,WEST,blocked|set(pb[1:])))==len(wa) and len(path(ng,ANCHOR,EAST,blocked|set(pa[1:])))==len(wb),'actual independent onward district returns differ')
    return {'schema':'origins/fulgar-independent-turtwig-bank-static-review/1','archive':BASE,'oldWoodland':WOODLAND,'oldPolicy':POLICY,
            'family':'F061','species':'Turtwig','role':'Guardian','canonicalPlacement':r['canonicalPlacement'],'canonicalApproval':r['canonicalApproval'],
            'releasedSpeciesSha256':r['speciesNativeSha256'],'declaredBody':b,
            'actualIndependentDryBedFeet':BED,'actualDryObserverFeet':OBS,'actualDryBodySupportRaw':[[p,current[p]] for p in sorted(support)],
            'actualDryBodyAirEnvelope':sorted(air),'actualRealRootedSpruce':roots,'actualExistingLocalFernHosts':sorted(fern,key=lambda v:v['host'][0]),
            'actualClearDryBodyRationalEyeRay':True,'actualDistinctOldRosterNearestHorizontalDistance':nearest,
            'actualOldF048PrimarySlotRawEnvelopeExact':len(os|oa),'actualOldWoodlandNewBedRawEnvelopeExact':len(support|air),
            'actualDistrictAnchor':ANCHOR,'actualDistrictToDryBedSteps':147,'actualDistrictToObserverSteps':137,
            'actualPriorF048ObserverToNewDryBedSteps':52,'actualPriorF048ObserverToNewObservationSteps':46,
            'actualBroadDryColumns':len(capacity),'actualBroadExtentBlocks':[29,29],
            'actualWesternWithdrawal':pa,'actualEasternWithdrawal':pb,'actualWestReciprocalSteps':29,'actualEastReciprocalSteps':19,
            'actualWestOnwardDistrictReciprocalSteps':144,'actualEastOnwardDistrictReciprocalSteps':120,
            'actualRuntimeBboxRecheckRequired':True,'nativeBehaviorApproved':False,'nativeSpawnApproved':False,
            'nativeActivation':False,'original72BedsRepinned':False,'newTerrainAdded':False,
            'reason':'A separate existing rooted firm moss bank already supports a broad canonical ground habitat; no duplicate geometry or paid resource authority.'}
if __name__=='__main__':
    p=ArgumentParser()
    for k in ('candidate','woodland','policy','jar','rotation','guard','topo'):p.add_argument(k,type=Path)
    print(json.dumps(verify(**vars(p.parse_args())),sort_keys=True,indent=2))
