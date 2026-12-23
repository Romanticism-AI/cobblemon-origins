"""Independent broadened dry-route review of existing F016/F088 shore habitats.

No new blocks or repin: the existing exact physical shore proof is retained
and independently reread on the explicit latest descendant.
"""
from argparse import ArgumentParser
from collections import deque
from pathlib import Path
from zipfile import ZipFile
from math import hypot
import json,sys
W=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(W/p) for p in ('','continental','qa','platform','zapdos','moltres','wildlife','wildlife/renewable_population','articuno','economy')]
from late_cold_shore_habitats import wide,habitat,approaches,SITES,JAR,ROT
from offline_anvil import LATE_COLD_SHORE_POOLS,macro_pool_columns
from main_route_rock_relief import solids,guard_data
from macro_native_landmass_build import h,need
from verify_macro_late_landmarks import native_dry_graph,distances

BASE='e5494ae5ba44dad4bafcf77a896cf494a04aa126cee4f57f11e6bd153e1b707c'
OLD_PROOF='1d4d61ae7edfcc62c2d3294fc045ca7070cac3b613e01df0f0f54a45981eb0da'
SIDES={
    'Moraine Pebble Run':('F016',(-1804,102,-1140),803,35,34,183),
    'Shelterwood Sedge Melt Pond':('F088',(-1310,104,-461),679,33,11,114),
}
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
def canon(p):return json.dumps(p,sort_keys=True,separators=(',',':'))
def verify(candidate,jar,rotation,old_proof,guard,topo):
    need(tuple(h(p.read_bytes()) for p in (candidate,jar,rotation,old_proof))==(BASE,JAR,ROT,OLD_PROOF),'wrong exact current or historical shore source')
    g=guard_data(guard,topo);registry={r['family']:r for r in json.loads(rotation.read_bytes())['rows']}
    report=json.loads(old_proof.read_bytes());out={}
    with ZipFile(candidate) as a,ZipFile(jar) as J:
        for spec in LATE_COLD_SHORE_POOLS:
            name,x,y,z,_=spec
            if name not in SIDES:continue
            family,side,expected_capacity,msteps,ssteps,osteps=SIDES[name]
            district,anchor,bed,entry,obs,_=SITES[name]
            raw=wide(a,x,z,100);old=report['sites'][name]
            hh=habitat(raw,spec,registry,J);app=approaches(raw,raw,name)
            need(canon(hh)==canon(old['actualWetHabitat']) and canon(app)==canon(old['actualWideDistrictDryApproach']),'exact historical shore body/rim/source/approach proof differs')
            actual=hh['speciesStaticRows'];need(len(actual)==1 and actual[0]['family']==family and actual[0]['groundModelAllowed'] and actual[0]['dryLanding'] is not None,'canonical Warrior dry family absent')
            ng=native_dry_graph(solids(raw));d=distances(ng,obs)
            capacity={p[::2] for p in d if abs(p[0]-x)<=14 and abs(p[2]-z)<=14 and p[::2] not in g}
            need(len(capacity)==expected_capacity,'actual broad Warrior shore dry capacity differs')
            blocked={p for p in ng if hypot(p[0]-bed[0],p[2]-bed[2])<=2 and p!=obs}
            main=path(ng,obs,anchor,blocked)
            second=path(ng,obs,side,blocked|set(main[1:]))
            need(len(main)==msteps+1 and len(second)==ssteps+1 and not set(main[1:])&set(second[1:]),'actual independent dry shore withdrawals differ')
            backmain=path(ng,anchor,obs,blocked|set(second[1:]));backside=path(ng,side,obs,blocked|set(main[1:]))
            need(len(backmain)==len(main) and len(backside)==len(second),'actual reverse withdrawal differs')
            onward=path(ng,side,anchor,blocked|set(main[1:-1]));reverse=path(ng,anchor,side,blocked|set(main[1:-1]))
            need(len(onward)==len(reverse)==osteps+1,'actual independent side return to district anchor differs')
            out[name]={'family':family,'role':'Warrior','actualCanonicalPlacement':actual[0]['canonical'],
                       'actualExistingShoreFootprintColumns':len(macro_pool_columns(spec)),
                       'actualHistoricalRawBodyAndWaterScopeExact':True,
                       'actualDryBodyFeet':bed,'actualDryObserverFeet':obs,'actualNativeDistrictAnchor':anchor,
                       'actualBroadReachableDryColumns':len(capacity),'actualBroadExtentBlocks':[29,29],
                       'actualMainWithdrawal':main,'actualSeparateSideWithdrawal':second,
                       'actualMainReciprocalDrySteps':msteps,'actualSideReciprocalDrySteps':ssteps,
                       'actualIndependentSideToDistrictReciprocalSteps':osteps,
                       'actualDryBodySupportRaw':actual[0]['dryLanding']['actualSolidSupportRaw'],
                       'actualDryBodyAirEnvelope':actual[0]['dryLanding']['actualDryBodyAir'],
                       'actualWaterBodySourceEnvelope':actual[0]['actualWaterBodySourceEnvelope'],
                       'actualExactReleasedSpeciesSha256':actual[0]['releasedSpeciesSha256'],
                       'actualDryAndWaterRaysExact':True,'actualNativeBboxRecheckRequired':True,
                       'nativeSpawnApproved':False,'nativeSwimmingBehaviorApproved':False}
    need(set(out)==set(SIDES),'incomplete exact Warrior shore cohort')
    return {'schema':'origins/articuno-warrior-shore-broad-dry-retention/1','archive':BASE,'historicalProof':OLD_PROOF,
            'sites':out,'newTerrainAdded':False,'original72BedsRepinned':False,'nativeActivation':False,
            'reason':'Existing two distinct native dry/wet beds already have broad connected terrain and reciprocal exits, no terrain duplication required.'}
if __name__=='__main__':
    p=ArgumentParser(description=__doc__)
    for k in ('candidate','jar','rotation','old_proof','guard','topo'):p.add_argument(k,type=Path)
    print(json.dumps(verify(**vars(p.parse_args())),sort_keys=True,indent=2))
