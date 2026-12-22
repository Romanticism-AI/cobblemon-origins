"""Actual static native water / shore envelopes for previously held canonical roots.
OFF: no insertion, AI, swimming, fishing, battle, capture, population or scope authority.
Each physical pool is one mutually-exclusive rotation seat; no new concurrent mobs.
"""
from argparse import ArgumentParser
from pathlib import Path
from zipfile import ZipFile
from hashlib import sha256
import math,json,sys
W=Path(__file__).resolve().parents[2]
sys.path[:0]=[str(W/p) for p in ('platform','continental','qa','wildlife','economy')]

ARCHIVE='654101c2306abc00f32a5e28db9e0a7a43e2f22692ce84063c2eeaa02dd2f907'
PREV='9a80624560badcc794f7a912c0cf2d554f13103c5d931717a87025bfee65ccb0'
PROOF='73ca07448c6c3594970641ee314fcb77ce21711854ba783c5d73982944791761'
MOLTRES='146bde2498a3437c426bf59ad0c3c8bb5b3093f51b2d959a4813e88e089e2306'
MOLTRES_PROOF='28bc342f8a81a4bdd9197253a75f4cedbd9da704a0a19f7eb61f9e86f8f226bb'
MOD='77c4866b2e4c38afb488ed09b62ffd2729ce291dc793fca9c055c087f0b03978'
D4=((-1,0),(1,0),(0,-1),(0,1))
D8=tuple((x,z) for x in (-1,0,1) for z in (-1,0,1) if x or z)
POOL={
 'Rimeglass Riffle':('Articuno','Hangingwater Cirque',(('F009','submerged'),('F017','shore'),('F025','shore'),('F026','shore'))),
 'Hollowice Tarn':('Articuno','Whiteout Roost',(('F012','submerged'),)),
 'Willowreed Oxbow':('Zapdos','Rushwater Flats',(('F003','submerged'),('F045','surface'))),
 'Scoria Cistern Runoff':('Moltres','Scoria Foothills',(('F003','submerged'),)),
 'Redwash Mineral Spring':('Moltres','Redwash Quarry',(('F005','submerged'),)),
}
def h(b):return sha256(b).hexdigest()
def need(c,m):
    if not c:raise ValueError(m)
def read(p,pin):
    b=p.read_bytes();need(h(b)==pin,'wrong exact source '+p.name);return b
def air(s):return s=={'Name':'minecraft:air'}
def wet(s):return s=={'Name':'minecraft:water','Properties':{'level':'0'}}
def dry(s):return s['Name'] in {'minecraft:stone','minecraft:andesite','minecraft:calcite','minecraft:packed_ice','minecraft:tuff','minecraft:clay','minecraft:moss_block','minecraft:grass_block','minecraft:basalt','minecraft:blackstone','minecraft:snow_block','minecraft:dirt','minecraft:podzol','minecraft:deepslate'}
def body_cells(cx,feet,cz,width,height):
    eps=1e-7
    return [(x,y,z) for x in range(math.floor(cx-width/2+eps),math.floor(cx+width/2-eps)+1) for y in range(math.floor(feet+eps),math.floor(feet+height-eps)+1) for z in range(math.floor(cz-width/2+eps),math.floor(cz+width/2-eps)+1)]
def find_dry(cell,columns,Y):
    rim={(x+dx,z+dz) for x,z in columns for dx,dz in D4}-columns
    out=[]
    for x,z in sorted(rim):
        for y in range(Y,Y+4):
            if dry(cell((x,y,z))) and air(cell((x,y+1,z))) and air(cell((x,y+2,z))) and air(cell((x,y+3,z))):out.append((x,y+1,z));break
    return out
def canray(cell,a,b):
    dist=math.dist(a,b);N=math.ceil(dist*16)
    points={tuple(math.floor(a[i]+(b[i]-a[i])*j/N) for i in range(3)) for j in range(1,N)}
    return all(air(cell(p)) or wet(cell(p)) for p in points)
def select(cell,spec,row,mode):
    from offline_anvil import macro_pool_columns,macro_pool_cells
    name,X,Y,Z,_=spec;columns=macro_pool_columns(spec);source=macro_pool_cells(spec);shore=find_dry(cell,columns,Y)
    need(shore,'no actual dry shoreline')
    w=row['declaredBody']['conservativeWidth'];height=row['declaredBody']['conservativeHeight']
    candidates=[]
    if mode=='shore':
        for x,y,z in shore:
            p=(x+.5,y,z+.5)
            bc=body_cells(*p,w,height)
            # one extra block across all sides; no vertically protruding neighbor
            safety=[(x+dx,y+j,z+dz) for dx,dz in ((0,0),*D8) for j in (0,1)]
            supports=[(xx,y-1,zz) for xx,yy,zz in bc if yy==y]
            if all(air(cell(v)) for v in set(bc+safety)) and all(dry(cell(v)) for v in supports):
                candidates.append((p,bc,safety,supports))
    else:
        for x,z in sorted(columns):
            y=Y-1+.05 if mode=='submerged' else Y+1.01
            p=(x+.5,y,z+.5);bc=body_cells(*p,w,height)
            if mode=='submerged':
                safety=[(x+dx,Y+j,z+dz) for dx,dz in ((0,0),*D8) for j in (-1,0)]
                supports=[]
                if not all(v in source and wet(cell(v)) for v in set(bc+safety)):continue
            else:
                safety=[(x+dx,Y+1+j,z+dz) for dx,dz in ((0,0),*D8) for j in (0,1)]
                supports=[(x+dx,Y,z+dz) for dx,dz in ((0,0),*D8)]
                if not all(air(cell(v)) for v in set(bc+safety)) or not all(v in source and wet(cell(v)) for v in supports):continue
            candidates.append((p,bc,safety,supports))
    valid=[]
    for p,bc,safety,supports in candidates:
        # A dry observing stance is only geometric readability, not player
        # acceptance, hook collision or native Pokemon attack/navigation.
        observers=[]
        for x,y,z in shore:
            eye=(x+.5,y+1.62,z+.5);target=(p[0],p[1]+height*.6,p[2])
            d=math.dist(eye,target)
            if 2.5<=d<=8 and canray(cell,eye,target):observers.append((d,(x,y,z)))
        if observers:
            near=min(observers)
            valid.append((abs(p[0]-X)+abs(p[2]-Z),near[0],p,bc,safety,supports,near[1]))
    need(valid,'static safe body and visible shore not proven for '+row['family'])
    _,distance,p,bc,safety,supports,observer=min(valid,key=lambda v:(v[0],v[1],v[2]))
    verified=set(bc+safety+supports+[(observer[0],observer[1]-1,observer[2]),observer])
    return {'mode':mode,'feetCenter':p,'width':w,'height':height,'nativeExactBodyCells':[[list(v),cell(v)] for v in sorted(bc)],'conservativeEnvelopeCells':[[list(v),cell(v)] for v in sorted(verified)],'candidateCentersWithVisibleShore':len(valid),'observerFeet':observer,'sampledEyeDistance':round(distance,4),'raySamplingOnly':True,'actualBboxRecheckRequired':True,'nativeSwimmingFlightAndEntryUnverified':True}
def build(archive,prior,proof,mod,moltres_proof=None):
    from offline_anvil import MACRO_HABITAT_POOLS,MOLTRES_COOL_POOLS
    from verify_signed_population_late_commercial_map import geom
    target=MOLTRES if moltres_proof else ARCHIVE
    read(archive,target);old=json.loads(read(prior,PREV));q=json.loads(read(proof,PROOF));read(mod,MOD)
    need(q['archive']==ARCHIVE and q['priorSigned42Habitat144Broad18AndMacro32Preserved'] is True and q['runtimeActivated'] is False,'missing exact pool topology')
    specs=MACRO_HABITAT_POOLS
    if moltres_proof:
        mq=json.loads(read(moltres_proof,MOLTRES_PROOF));need(mq['archive']==MOLTRES and mq['actualSourceWater']==600 and mq['priorSigned42Habitat144Broad18AndMacro32Preserved'] is True and mq['runtimeActivated'] is False,'wrong exact cool pools topology');specs=(*specs,*MOLTRES_COOL_POOLS)
    old_rows={r['family']:r for r in old['rows']};rows=[];held=[]
    with ZipFile(archive) as gz,ZipFile(mod) as cz:
        cell,_,_=geom(gz)
        for spec in specs:
            name=spec[0];realm,district,alternatives=POOL[name]
            for family,mode in alternatives:
                row=old_rows[family];need(row['disposition']=='HELD_NATIVE_WATER_OR_SHORE_ECOLOGY' and row['canonicalApproval'] in {'user_approved','agent_reviewed'},'wrong prior held species')
                canon=[p for p in row['canonicalPlacements'] if p['realm']==realm and p['district']==district]
                need(len(canon)==1,'wrong canonical realm/district')
                raw=cz.read(row['speciesNativePath']);native=json.loads(raw)
                need(h(raw)==row['speciesNativeSha256'] and native['behaviour']['moving']==row['nativeDeclaredMoving'],'native declared movement changed')
                if mode=='submerged':need(native['behaviour']['moving'].get('swim',{}).get('canBreatheUnderwater') is True,'not native declared underwater')
                if mode=='surface':need(native['behaviour']['moving'].get('swim',{}).get('canWalkOnWater') is True,'not native declared surface')
                try:shape=select(cell,spec,row,mode)
                except ValueError as e:held.append({'family':family,'species':row['species'],'pool':name,'reason':str(e)});continue
                rows.append({'family':family,'species':row['species'],'canonical':canon[0],'pool':name,'rotationSeat':name.lower().replace(' ','-')+'/water-shore-01','canonicalApproval':row['canonicalApproval'],'requiredRegionalMilestoneLevel':0 if int(canon[0]['level'])<=3 else 3 if int(canon[0]['level'])<=6 else 6,'nativeSpeciesSha256':row['speciesNativeSha256'],'bodyEnvelope':shape,'runtimeApproved':False,'nativeBehaviorApproved':False,'levelAndTemperamentFromCanon':True,'requiresIndependentNativeInsertionWaterAuthority':True})
    return {'schema':'origins/macro-water-species-static-envelopes/1','geometry':target,'priorRotationProof':PREV,'nativePoolProof':PROOF,'releasedCobblemon':MOD,'rotationSeatCapacity':len(specs),'moltresPoolProof':MOLTRES_PROOF if moltres_proof else None,'simultaneousNewEntitiesAuthorized':0,'qualifiedStaticAlternatives':len(rows),'rows':rows,'held':held,'all90NativePlayable':False,'nativeActivation':False,'visualApproval':False,'stage33AuthorityRepinned':False}
if __name__=='__main__':
    p=ArgumentParser(description=__doc__)
    for k in ('archive','prior','proof','mod'):p.add_argument(k,type=Path)
    p.add_argument('--moltres-proof',type=Path)
    print(json.dumps(build(**vars(p.parse_args())),sort_keys=True,indent=2))
