"""Existing L9 native glacier-wall cavity hover geometry; no ordinary ground spawn."""
from argparse import ArgumentParser
from fractions import Fraction as F
from math import ceil,floor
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
from verify_thunderhead_dreepy_hover_envelope import sweep,centers,point,BASE
PRIOR='cb094dbb983a16ec2381f7ba904d0d0c5e4965dca66744402ec6c1d7f3d4ee4e'
BED=(-959,146,-2450);OBS=(-966,148,-2455);ENTRY=(-969,149,-2462);ROAD=(-980,150,-2468)
P=[tuple(F(str(v)) for v in p) for p in [(-959.5,147.125,-2449.5),(-959.5,147.625,-2449.5),(-959.5,147.625,-2447.5),(-958.5,147.625,-2448.5),(-959.5,147.625,-2449.5),(-959.5,147.125,-2449.5)]]
def verify(candidate,prior,jar,rotation):
    need(tuple(h(p.read_bytes()) for p in (candidate,prior,jar,rotation))==(BASE,PRIOR,JAR,ROT),'wrong exact native archive or released species source')
    r=next(r for r in json.loads(rotation.read_bytes())['rows'] if r['family']=='F015');b=r['declaredBody']
    need(r['species']=='Misdreavus' and b['conservativeWidth']==1.1 and b['conservativeHeight']==1.2 and not r['groundModelAllowed'] and r['flyCapableDeclared'],'wrong F015 aerial declaration')
    with ZipFile(jar) as j:
        blob=j.read(r['speciesNativePath']);sp=json.loads(blob)
        need(h(blob)==r['speciesNativeSha256'] and sp['hitbox']=={'fixed':b['fixed'],'height':b['rawHeight'],'width':b['rawWidth']} and sp['baseScale']==b['baseScale'] and sp['behaviour']['moving']==r['nativeDeclaredMoving'],'released Misdreavus body or movement differs')
    with ZipFile(candidate) as c,ZipFile(prior) as o:
        raw=wide(c,-964,-2455,100);old=wide(o,-964,-2455,27)
    need(len(old)==42817 and all(raw.get(p)==v for p,v in old.items()),'old actual Glacier Grotto native states did not remain exact')
    s=solids(raw);ng=native_dry_graph(s);d=distances(ng,OBS)
    need(BED in ng and OBS in ng and ENTRY in ng and d[BED]==12 and len(d)==6622 and raw.get((BED[0],BED[1]-1,BED[2]))=={'Name':'minecraft:tuff'},'old actual native dry cavity marker or local graph differs')
    half=F(67,100);lower=F(12,100);upper=F(132,100);body=set();low=set();samples=set();roof_points=set()
    for a,c in zip(P,P[1:]):
        body|=sweep(a,c,(-half,-lower,-half),(half,upper,half))
        low|=sweep(a,c,(-half,F(-1),-half),(half,-F(1,2),half))
        n=ceil(sum(abs(u-v) for u,v in zip(a,c))*4);samples.update(point(a,c,F(i,n)) for i in range(n+1))
        roof_points|=centers(a,c,F(6,5))
    need(len(body)==36 and len(low-body)==18 and not (body|low)&raw.keys() and not (body|low)&old.keys(),'closed swept glacier cavity or lower-air envelope differs')
    need(len(samples)==26 and all(not ray(s,eye(OBS),(p[0],p[1]+F(3,5),p[2])) for p in samples),'actual sampled observer native eyes obstructed')
    roof={}
    for p in roof_points|samples:
        x,z=floor(p[0]),floor(p[2]);y=ceil(p[1]+F(6,5))
        q=next(((x,v,z) for v in range(y,y+6) if (x,v,z) in s),None)
        need(q is not None,'actual continuous centerline leaves secluded cavity roof');roof[q]=raw[q]
    a=path(ng,OBS,ENTRY,set());z=path(ng,ENTRY,ROAD,set())
    need(len(a)==11 and len(z)==20 and len(path(ng,ENTRY,OBS,set()))==len(a) and len(path(ng,ROAD,ENTRY,set()))==len(z),'actual normal reciprocal cave withdrawal differs')
    target=(P[0][0],P[0][1]+F(3,5),P[0][2]);screen=[bool(ray(s,eye(p),target)) for p in a]
    need(screen==[False]*3+[True]*8,'actual native hover screen no longer hides body')
    # Historical cave deliberately has one normal entrance. Never report
    # two independent exits: exact existing lip(-969,149,-2461) is unique.
    need(not path(ng,OBS,ENTRY,{a[-2]}),'actual one-mouth cave routing unexpectedly changed')
    return {'schema':'origins/rimeveil-misdreavus-static-sheltered-hover/1','archive':BASE,'priorStage72Archive':PRIOR,'family':'F015','species':'Misdreavus','canonicalPlacement':r['canonicalPlacements'],'declaredBody':b,'releasedSpeciesSha256':r['speciesNativeSha256'],'actualOldLocalRawStatesExact':len(old),'actualOldFloorMarker':BED,'actualPlayerDryObserver':OBS,'actualContinuousSweptBodyAir':sorted(body),'actualDistinctBelowBodyAir':sorted(low-body),'actualHoverLoop':[[float(v) for v in p] for p in P],'actualMaximumSampleL1':.25,'actualClearSampledEyeRays':len(samples),'actualContinuousRoofIntervalAndBoundarySamples':len(roof_points),'actualRoofWitnesses':[[p,roof[p]] for p in sorted(roof)],'actualDryScreenedWithdrawal':a,'actualDryRoadWithdrawal':z,'actualDryNormalEntranceUnique':True,'actualDryReciprocalSteps':[len(a)-1,len(z)-1],'actualFirstScreenedHoverRayStep':3,'actualLocalDryReachableStances':len(d),'actualDistinctIndependentExit':False,'nativeBodyRecheckRequired':True,'nativeFlightBehaviorApproved':False,'nativeAggressionApproved':False,'nativeSpawnApproved':False,'nativeActivation':False,'original72BedsRepinned':False,'newTerrainAdded':False,'scope':'An existing real single-mouth screened glacier cavity with independent F015 hover clearance; no open-air floor proxy, secondary exit, or ordinary roster authority.'}
if __name__=='__main__':
    p=ArgumentParser()
    for k in ('candidate','prior','jar','rotation'):p.add_argument(k,type=Path)
    print(json.dumps(verify(**vars(p.parse_args())),sort_keys=True,indent=2))
