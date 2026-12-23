"""Reachable broad Reedlock wetland, mutually exclusive F005/F088 geometry only."""
from argparse import ArgumentParser
from collections import Counter,defaultdict,deque
from fractions import Fraction as F
from math import hypot
from pathlib import Path
from zipfile import ZipFile
import json,sys
W=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(W/p) for p in ('','continental','qa','platform','zapdos','moltres','wildlife','wildlife/renewable_population','articuno','economy')]
from main_route_rock_relief import local,solids,guard_data,route_proof,GUARDS,TOPO,FLORA
from macro_native_landmass_build import records,payload,encode,rebuild,zip_item,h,need,raw_states,region
from verify_early_nursery_world_combined import nursery_opts
from offline_anvil import parse_chunk,chunk_nbt,macro_pool_columns,REEDLOCK_SEDGE_POOL,REEDLOCK_SEDGE_SOURCES
from late_cold_shore_habitats import wide
from verify_macro_late_landmarks import native_dry_graph,distances,ray

BASE='f25c35e3a352ef0ad64f97a2e0e7c4703b06da8f0d2e56dd562efa2349ed9fcb'
JAR='77c4866b2e4c38afb488ed09b62ffd2729ce291dc793fca9c055c087f0b03978'
ROT='9a80624560badcc794f7a912c0cf2d554f13103c5d931717a87025bfee65ccb0'
NAME,X,Y,Z,_=REEDLOCK_SEDGE_POOL
BED=(1277,66,462);OBS=(1272,66,465)
OLD_BED=(1247,63,478);OLD_OBS=(1241,64,474)
NORTH=(1205,68,425);SOUTH=(1187,67,460)
D8=tuple((i,j) for i in (-1,0,1) for j in (-1,0,1) if i or j)
D4=tuple((i,j) for i,j in D8 if not(i and j))
WATER={'Name':'minecraft:water','Properties':{'level':'0'}}
PROSPECTS=(((1274,65,471),(1274,66,470)),
           ((1282,65,463),(1281,66,463)),
           ((1278,65,474),(1277,66,474)))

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

def district(before,after,f,g):
    a,b=native_dry_graph(solids(before)),native_dry_graph(solids(after))
    old,new=distances(a,OLD_OBS),distances(b,OLD_OBS)
    keep=(OLD_BED,OLD_OBS,NORTH,SOUTH,BED,OBS)
    need(all(p in old and p in new and old[p]==new[p] for p in keep),'actual prior Reedlock road, F062 or approach distance changed')
    lost=old.keys()-new.keys()
    need(len(lost)==100 and all(p[::2] in f for p in lost) and not new.keys()-old.keys(),'native dry capacity loss outside designed water footprint')
    need(all(new[p]>=old[p] for p in new),'native wet habitat shortened existing district routes')
    changed=[new[p]-old[p] for p in new if new[p]!=old[p]]
    d=distances(b,OBS);local_capacity={p for p in d if abs(p[0]-X)<=13 and abs(p[2]-Z)<=13 and p[::2] not in g}
    need(len(local_capacity)==268 and BED in local_capacity,'actual broad dry Reedlock habitat capacity differs')
    block={p for p in b if hypot(p[0]-BED[0],p[2]-BED[2])<=2 and p!=OBS}
    north=path(b,OBS,NORTH,block);south=path(b,OBS,SOUTH,block|set(north[1:]))
    need(len(north)==108 and len(south)==127 and not set(north[1:])&set(south[1:]),'two independent actual dry withdrawals missing')
    rn=path(b,NORTH,OBS,block|set(south[1:]));rs=path(b,SOUTH,OBS,block|set(north[1:]))
    need(len(rn)==len(north) and len(rs)==len(south),'actual withdrawal reverse routes differ')
    need(new[BED]==48 and new[OBS]==40,'actual Reedlock second wet habitat spacing differs')
    old_guard={(OLD_BED[0]+i,y,OLD_BED[2]+j) for i in (-1,0,1) for j in (-1,0,1) for y in range(OLD_BED[1]-1,OLD_BED[1]+3)}
    need(all(before.get(p)==after.get(p) for p in old_guard),'actual F062 native body envelope changed')
    return {'actualOldF062Observer':OLD_OBS,'actualOldF062Bed':OLD_BED,
            'actualOldObserverToNewDryBedSteps':new[BED],'actualOldObserverToNewObservationSteps':new[OBS],
            'actualPriorNamedRouteDistancesExact':[[p,old[p]] for p in keep],
            'oldDryStancesConvertedToWaterOnly':len(lost),'otherOldDryStancesLost':0,
            'oldUnprotectedSideStanceDistancesLengthened':len(changed),'maxAdditionalSideDetourSteps':max(changed,default=0),
            'actualLocalReachableDryStances':len(local_capacity),'actualLocalReachableDryColumns':len({p[::2] for p in local_capacity}),
            'actualIndependentNorthWithdrawal':north,'actualIndependentSouthWithdrawal':south,
            'actualNorthReciprocalDrySteps':len(north)-1,'actualSouthReciprocalDrySteps':len(south)-1,
            'actualDryRoutesAvoidBodyRadius':2,'actualPriorF062BodyRawCellsExact':len(old_guard)}

def habitat(after,rotation,J,district_proof):
    f=macro_pool_columns(REEDLOCK_SEDGE_POOL);wet=REEDLOCK_SEDGE_SOURCES
    rim={(x+i,z+j) for x,z in f for i,j in D8}-f
    solid={p:m for p,m in solids(after).items() if m!='minecraft:water'};top={}
    for x,y,z in after:top[x,z]=max(top.get((x,z),-999),y)
    floor={};contain=shore=surface_air=0
    for x,z in f:
        ys=sorted(y for xx,y,zz in wet if (xx,zz)==(x,z));y=ys[0]-1;floor[x,z]=y
        need((x,y,z) in solid,'new native dry pool bed absent')
        for yy in ys:
            need(after.get((x,yy,z))==WATER,'new native exact water source absent')
            for dx,dz in D4:
                need((x+dx,yy,z+dz) in after,'uncontained actual source');contain+=1
        for yy in range(Y+1,Y+5):
            need((x,yy,z) not in after,'pool surface body air obstructed');surface_air+=1
    for x,z in rim:
        need((x,z) in top and top[x,z]>=Y,'native dry rim too low')
        for dx,dz in D8:
            q=x+dx,z+dz
            if q in f:
                need(top[x,z]-floor[q]<=3,'unsafe actual dry-to-water bed fall');shore+=1
    bx,by,bz=BED
    sup={(bx+i,by-1,bz+j) for i in (-1,0,1) for j in (-1,0,1)}
    dryair={(bx+i,y,bz+j) for i in (-1,0,1) for j in (-1,0,1) for y in range(by,by+3)}
    need(sup<=solid.keys() and not dryair&after.keys(),'actual new 3×3 dry body support or air envelope absent')
    env={(X+i,yy,Z+j) for i in (-1,0,1) for j in (-1,0,1) for yy in (Y-1,Y)}
    need(env<=wet and all(after.get(p)==WATER for p in env),'actual 3×3×2 shallow water body envelope absent')
    registry={r['family']:r for r in rotation['rows']};species=[]
    for family,role in (('F005','Guardian'),('F088','Warrior')):
        e=registry[family];blob=J.read(e['speciesNativePath']);sp=json.loads(blob);b=e['declaredBody']
        need(h(blob)==e['speciesNativeSha256'] and sp['hitbox']=={'fixed':b['fixed'],'height':b['rawHeight'],'width':b['rawWidth']} and sp['baseScale']==b['baseScale'] and sp['behaviour']['moving']==e['nativeDeclaredMoving'] and e['groundModelAllowed'],'released exact ground/water species declaration changed')
        place=[p for p in e['canonicalPlacements'] if p['realm']=='Zapdos' and p['district']=='Reedlock Fen' and p['level']=='3']
        need(len(place)==1,'wrong exact canonical Reedlock placement')
        height=F(str(b['conservativeHeight']))
        # Psyduck fits the lower source cell; Poliwag's smaller upper
        # preview pose preserves an exact clear observer ray above the
        # bank lip. These are static body observations, not native AI.
        water_feet=Y-1 if family=='F005' else Y
        watert=(F(2*X+1,2),F(water_feet)+height/2,F(2*Z+1,2));dryt=(F(2*bx+1,2),F(by)+height/2,F(2*bz+1,2))
        need(not ray(solid,eye(OBS),watert) and not ray(solid,eye(OBS),dryt),'actual Reedlock native body eye ray obstructed')
        species.append({'family':family,'role':role,'species':e['species'],'canonicalPlacement':place[0],
                        'releasedSpeciesSha256':h(blob),'declaredBody':b,'declaredMoving':e['nativeDeclaredMoving'],
                        'actualDryBodyFeet':BED,'actualWaterBodyFeetModel':[X,water_feet,Z],
                        'actualDryAndTransparentWaterEyeRaysClear':True,'nativeBehaviorApproved':False,
                        'actualRuntimeBboxRecheckRequired':True,'nativeSpawnApproved':False})
    graph=native_dry_graph(solids(after));d=distances(graph,OBS);pro=[]
    for host,work in PROSPECTS:
        support=(host[0],host[1]-1,host[2]);ws=(work[0],work[1]-1,work[2]);air=(work,(work[0],work[1]+1,work[2]))
        need(after.get(host)=={'Name':'minecraft:clay'} and support in solid and ws in solid and not set(air)&after.keys() and work in d,'actual proposed clay face/stance envelope absent')
        target=tuple(F(2*v+1,2) for v in host);need(ray(solid,eye(work),target)==[list(host)],'actual clay prospect face not first native eye hit')
        pro.append({'proposedResourceContext':'Sedge clay prospect, Miner', 'host':host,'actualHostRaw':after[host],
                    'hostSupport':[support,after[support]],'actualWorkFeet':work,'workSupport':[ws,after[ws]],
                    'actualWorkAir':air,'actualFirstNativeFaceHit':True,'actualObserverToWorkDrySteps':d[work],
                    'paidMaterialAuthority':False,'markerRegistered':False})
    return {'actualWaterColumns':len(f),'actualSourceWaterCells':len(wet),'actualDryRimColumns':len(rim),
            'actualContainmentProbes':contain,'actualRimFallProbes':shore,'actualWaterSurfaceAirProbes':surface_air,
            'actualSourceWaterEnvelope':[[p,after[p]] for p in sorted(env)],
            'actualDryLandingFeet':BED,'actualDrySupportRaw':[[p,after[p]] for p in sorted(sup)],'actualDryAirEnvelope':sorted(dryair),
            'actualDryObserverFeet':OBS,'actualDistinctStaticFamilyCandidates':2,'mutuallyExclusiveSeat':True,
            'simultaneousEntitiesAuthorized':0,'speciesStaticRows':species,'actualClayProspects':pro,
            'nativeWaterInteractionApproved':False,'nativeSpawnApproved':False,'paidMaterialAuthority':False}

def plan(base,g,J,rotation):
    f=macro_pool_columns(REEDLOCK_SEDGE_POOL);wet=REEDLOCK_SEDGE_SOURCES
    rim={(x+i,z+j) for x,z in f for i,j in D8}-f;ed={}
    with ZipFile(base) as a:r=local(a,X,Z);w=wide(a,X,Z,105)
    top={}
    for x,y,z in r:top[x,z]=max(top.get((x,z),-999),y)
    need(not(f|rim)&g and (f|rim)<=top.keys(),'Reedlock source/rim overlaps prior protected or void column')
    for x,z in sorted(f):
        ys=sorted(yy for xx,yy,zz in wet if (xx,zz)==(x,z));fy=ys[0]-1
        need((x,fy,z) in r and top[x,z]>=Y,'actual new wetland source lacks prior solid floor')
        ed[x,fy,z]={'Name':'minecraft:clay' if (x-X+z-Z)%4 else 'minecraft:andesite'}
        for yy in range(fy+1,top[x,z]+1):
            p=x,yy,z;need(p in r and r[p]['Name'] not in ('minecraft:water',*FLORA) and 'log' not in r[p]['Name'] and 'ore' not in r[p]['Name'],'native Reedlock source would overwrite old water, flora, log, ore or void')
            ed[p]=WATER if p in wet else None
    for x,z in sorted(rim):
        p=x,top[x,z],z;ed[p]={'Name':'minecraft:moss_block' if ((x-X)*2+z-Z)%5 else 'minecraft:andesite'}
    for host,_ in PROSPECTS:
        need(host[::2] in rim and host in r,'new clay prospect outside actual native rim')
        ed[host]={'Name':'minecraft:clay'}
    ed={p:s for p,s in ed.items() if r.get(p)!=s}
    def apply(raw):return {p:s for p,s in raw.items() if p not in ed}|{p:s for p,s in ed.items() if s is not None}
    rr=route_proof(r,apply(r),X,Z,f,g)
    need(rr['orderedPriorPairsExact']==52900 and rr['oldReachableStances']==3038 and rr['newReachableStances']==2938 and rr['newlyReachableStances']==0,'actual wetland dry topology differs')
    d=district(w,apply(w),f,g);h0=habitat(apply(w),rotation,J,d)
    need({p for p,s in ed.items() if s==WATER}==wet,'exact new Reedlock water scope differs')
    return ed,{'name':NAME,'realm':'zapdos','district':'Reedlock Fen','level':3,
               'lore':'Broad off-towpath shallow sedge backswale and clay edge with two dry withdrawals; new water habitat distinct from the nearby Weedle bank.',
               'actualWetHabitat':h0,'localTopology':rr,'actualDistrict':d,
               'runtimeActivated':False,'visualApproval':False,'original72BedsRepinned':False}

def build(base,jar,rotation,guard,topo,out):
    need((h(base.read_bytes()),h(jar.read_bytes()),h(rotation.read_bytes()))==(BASE,JAR,ROT),'wrong exact native parent/species/rotation input')
    g=guard_data(guard,topo);registry=json.loads(rotation.read_bytes())
    with ZipFile(jar) as J:edits,site=plan(base,g,J,registry)
    by=defaultdict(lambda:defaultdict(dict))
    for (x,y,z),s in edits.items():
        cx,cz=x//16,z//16;by[region(cx,cz)][cx%32+32*(cz%32)][x%16,y,z%16]=s
    proof={};total=Counter();negative=0
    with ZipFile(base) as a,ZipFile(out,'x') as dst:
        meta=json.loads(a.read('geometry-receipt.json'));rows=meta['regions']
        for n in sorted(rows):
            original=a.read(n);need(h(original)==rows[n]['sha256'],'prior native region digest mismatch')
            if n not in by:zip_item(dst,n,original);continue
            packets=records(original);pack=dict(packets);rx,rz=map(int,n[9:-4].split('.'));count=Counter()
            for i,j in by[n].items():
                cx,cz=rx*32+i%32,rz*32+i//32;opts=nursery_opts(cx,cz)
                opts.update(macro_woodland=True,macro_habitat_sources=True,moltres_cool_sources=True,macro_vista_logs=True,late_cold_shore_sources=True,lamp_roof_shapes=True)
                before=parse_chunk(payload(packets[i]),cx,cz,**opts);after=dict(before)
                for k,s in j.items():
                    need(k in before and before[k]!='minecraft:water','unexpected old wetland edit source')
                    if s is None:del after[k];count['solidToAir']+=1
                    elif s==WATER:after[k]='minecraft:water';count['solidToWater']+=1
                    else:after[k]=s['Name'];count['dryMaterialChanged']+=1
                writeopts={k:v for k,v in opts.items() if k!='extra_dry'};writeopts['reedlock_sedge_sources']=True
                pack[i]=encode(chunk_nbt(cx,cz,after,**writeopts));need(parse_chunk(payload(pack[i]),cx,cz,**dict(opts,reedlock_sedge_sources=True))==after,'actual new wetland native codec differs')
                u,v=raw_states(packets[i]),raw_states(pack[i]);need({k for k in u.keys()|v.keys() if u.get(k)!=v.get(k)}==j.keys() and all(v.get(k)==s for k,s in j.items()),'actual Reedlock wetland raw states differ')
                if any(s==WATER for s in j.values()):
                    try:parse_chunk(payload(pack[i]),cx,cz,**opts)
                    except ValueError:negative+=1
                    else:raise ValueError('unscoped new Reedlock source decoded')
                    x,y,z=next(k for k,s in j.items() if s==WATER);wrong=x,y+5,z
                    need((cx*16+x,y+5,cz*16+z) not in REEDLOCK_SEDGE_SOURCES,'bad negative scope probe')
                    try:chunk_nbt(cx,cz,dict(after)|{wrong:'minecraft:water'},**writeopts)
                    except ValueError:negative+=1
                    else:raise ValueError('wrong-position Reedlock water encoded')
            rr=rebuild(original,pack);need(records(rr)==pack and rr[4096:8192]==original[4096:8192],'native Reedlock region/header differs')
            need(all(pack[i]==packets[i] for i in packets if i not in by[n]),'unrelated prior Reedlock native packet changed')
            rows[n]['sha256']=h(rr);rows[n]['source_water']=rows[n].get('source_water',0)+count['solidToWater'];rows[n]['dry_blocks']-=count['solidToWater']+count['solidToAir']
            zip_item(dst,n,rr);proof[n]={'packets':sorted(by[n]),'sourceRegion':h(original),'targetRegion':h(rr),**count};total.update(count)
        need(total['solidToWater']==156 and negative>=2,'new exact Reedlock source water census or negative scope evidence differs')
        meta['dry_blocks']-=total['solidToWater']+total['solidToAir'];meta['source_water']+=total['solidToWater']
        rec={'schema':'origins/reedlock-sedge-backswale-static-habitat/1','base':BASE,'site':site,'regions':proof,'actualNativeChanges':dict(total),
             'exactNegativeUnscopedOrWrongPositionRefusals':negative,'nativeBehaviorApproved':False,'original72BedsRepinned':False,
             'runtimeActivated':False,'stage33AuthorityRepinned':False,'visualApproval':False}
        meta['composition']['reedlockSedgeBackswale']=rec
        zip_item(dst,'geometry-receipt.json',json.dumps(meta,sort_keys=True).encode()+b'\n')
        zip_item(dst,'README.txt',b'OFF actual Reedlock wetland + dry habitat; mutually exclusive static species review only, no spawn, resource, encounter or runtime authority.\n')
    with ZipFile(base) as a,ZipFile(out) as b,ZipFile(jar) as J:
        old,new=local(a,X,Z),local(b,X,Z);ow,nw=wide(a,X,Z,105),wide(b,X,Z,105)
        def apply(raw):return {p:s for p,s in raw.items() if p not in edits}|{p:s for p,s in edits.items() if s is not None}
        d=district(ow,nw,macro_pool_columns(REEDLOCK_SEDGE_POOL),g)
        need(new==apply(old) and nw==apply(ow) and route_proof(old,new,X,Z,macro_pool_columns(REEDLOCK_SEDGE_POOL),g)==site['localTopology'] and d==site['actualDistrict'] and habitat(nw,registry,J,d)==site['actualWetHabitat'],'actual native Reedlock habitat/district readback differs')
    return {'archive':h(out.read_bytes()),**rec,'actualPostWriteNativeHabitatAndDistrictProof':True}

if __name__=='__main__':
    p=ArgumentParser(description=__doc__)
    for k in ('base','jar','rotation','guard','topo','out'):p.add_argument(k,type=Path)
    print(json.dumps(build(**vars(p.parse_args())),sort_keys=True,indent=2))
