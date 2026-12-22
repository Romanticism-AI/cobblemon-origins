"""Iceglass Relay abandoned Lamp House: rooted original architecture and F014 static niche."""
from argparse import ArgumentParser
from collections import Counter,defaultdict
from fractions import Fraction
from pathlib import Path
from zipfile import ZipFile
import json,sys
W=Path(__file__).resolve().parents[1];sys.path[:0]=[str(W/p) for p in ('','continental','qa','platform','zapdos','moltres','wildlife','wildlife/renewable_population','articuno','economy')]
from main_route_rock_relief import local,solids,guard_data,route_proof,GUARDS,TOPO
from wayside_utility_ruins import rooted
from macro_native_landmass_build import records,payload,encode,rebuild,zip_item,h,need,raw_states,region
from verify_early_nursery_world_combined import nursery_opts
from offline_anvil import parse_chunk,chunk_nbt
from verify_macro_late_landmarks import native_dry_graph,distances,ray
BASE='c2e4371ea160c6176a7faffd52f02e732237e6dc554cc6625f75d71c3d936637'
X,Z,FLOOR=-1480,-1939,132
BED=(-1481,133,-1938);DUNGEON=(-1450,123,-1902)
EXITS=((-1480,132,-1934),(-1487,132,-1938),(-1487,132,-1939));OLD_DUNGEON_STEPS=(62,73,74)
def wide(arc,R=60):
    raw={};cache={}
    for cx in range((X-R)//16,(X+R)//16+1):
      for cz in range((Z-R)//16,(Z+R)//16+1):
        n=region(cx,cz)
        if n not in arc.namelist():continue
        if n not in cache:cache[n]=records(arc.read(n))
        p=cache[n].get(cx%32+32*(cz%32))
        if p is None:continue
        for (i,y,j),s in raw_states(p).items():
          x,z=cx*16+i,cz*16+j
          if abs(x-X)<=R and abs(z-Z)<=R:raw[x,y,z]=s
    return raw
def niche(before,after):
    a,b=solids(before),solids(after);g=native_dry_graph(b);old=native_dry_graph(a);need(BED in g,'missing actual lamp bed')
    support=[];air=[];roof=[]
    for dx in (-1,0,1):
      for dz in (-1,0,1):
        x,z=BED[0]+dx,BED[2]+dz;p=x,FLOOR,z
        need(p in after and p in b and b[p]!='minecraft:water','native bed lacks exact solid support');support.append([p,after[p]])
        for y in range(FLOOR+1,FLOOR+4):
          p0=x,y,z;need(p0 not in after,'native F014 envelope obstructed');air.append(p0)
        tops=sorted(y for (xx,y,zz) in b if (xx,zz)==(x,z) and y>FLOOR+3);need(tops,'unroofed lamp niche');roof.append([[x,tops[0],z],after[x,tops[0],z]])
    d=distances(g,BED);exits=[]
    for p in EXITS:
      need(p in old and p in g and p in d and distances(g,p).get(BED)==d[p],'missing reciprocal native lamp exit')
      start=(Fraction(2*p[0]+1,2),Fraction(p[1]*100+162,100),Fraction(2*p[2]+1,2));end=(Fraction(2*BED[0]+1,2),Fraction(2*BED[1]+1,2),Fraction(2*BED[2]+1,2));need(not ray(b,start,end),'native lamp shelter eye ray obstructed');exits.append({'feet':p,'actualReciprocalDrySteps':d[p],'exactRationalClearEyeRay':True})
    return {'family':'F014','species':'litwick','district':'Iceglass Relay','level':7,'temperament':'defensive','niche':'abandoned sheltered lamp niches','actualBedFeet':BED,'actualSupport':support,'actualThreeBlockAirEnvelope':air,'actualRoofContacts':roof,'actualExits':exits,'actualBboxRecheckRequired':True,'staticGeometryCandidateOnly':True,'nativeSpeciesBehaviorApproved':False,'runtimeActivated':False}
def district(before,after):
    a=native_dry_graph(solids(before));b=native_dry_graph(solids(after));need(DUNGEON in a and DUNGEON in b and BED in b,'district approach missing');da,db=distances(a,DUNGEON),distances(b,DUNGEON)
    for p,n in zip(EXITS,OLD_DUNGEON_STEPS):need(da.get(p)==db.get(p)==n and distances(b,p).get(DUNGEON)==n,'prior actual Iceglass dungeon-to-exit route changed')
    need(BED in db and distances(b,BED).get(DUNGEON)==db[BED],'lamp bed not connected to actual signed dungeon waypoint')
    return {'actualSignedDungeonWaypoint':DUNGEON,'unchangedNativeDungeonToLampExits':[[p,n] for p,n in zip(EXITS,OLD_DUNGEON_STEPS)],'actualDungeonToLampBedDrySteps':db[BED],'actualReciprocalBedToDungeonDrySteps':db[BED]}
def plan(base,g):
    with ZipFile(base) as arc:raw=local(arc,X,Z);beforeWide=wide(arc)
    top={}
    for x,y,z in raw:top[x,z]=max(top.get((x,z),-999),y)
    ed={};roots=set();F={(i,j) for i in range(-6,7) for j in range(-3,5)}|{(i,j) for i in range(5,11) for j in range(-2,4)}
    need(all((X+i,Z+j) not in g and (X+i,Z+j) in top and top[X+i,Z+j]<=FLOOR for i,j in F),'native lamp footing absent, elevated or protected')
    def put(i,y,j,m):
      p=X+i,y,Z+j;need(p not in raw and p[::2] not in g,'lamp touches existing native voxel or protected column');ed[p]={'Name':'minecraft:'+m}
    for i,j in F:
      for y in range(top[X+i,Z+j]+1,FLOOR+1):
        put(i,y,j,'polished_tuff' if y==FLOOR and (i+j)%4==0 else 'stone_bricks' if y==FLOOR else 'tuff');roots.add((X+i,Z+j))
    for i,j in F:
      hall=(i in (-6,6) and -3<=j<=4) or (j in (-3,4) and -6<=i<=6);tower=(i in (5,10) and -2<=j<=3) or (j in (-2,3) and 5<=i<=10)
      if not(hall or tower):continue
      H=7 if tower else 6
      if tower and i in (5,10) and j in (-2,3):H=10
      for dy in range(1,H+1):
        if (j==4 and abs(i)<=1 and dy<=4) or (i==-6 and j in (0,1) and dy<=3) or (i in (5,6) and j in (0,1) and dy<=4):continue
        m='tuff_bricks' if dy<=2 else 'deepslate_bricks' if tower and dy>=5 else 'stone_bricks' if (i+j+dy)%5 else 'polished_tuff'
        if j==-3 and i in (-2,2) and dy==3:m='sea_lantern'
        if j==4 and abs(i)==2 and dy in (3,5):m='calcite'
        put(i,FLOOR+dy,j,m);roots.add((X+i,Z+j))
    for i in range(-6,7):
      for j in range(-3,5):
        if (i<=-3 and j>=2) or (i>=4 and j<=-2):continue
        y=FLOOR+7+6-abs(i);put(i,y,j,'snow_block' if (i*3+j*7)%5<2 else 'dark_oak_planks')
        if i not in (-6,0,6):put(i,y-1,j,'spruce_planks')
    for j in (-3,4):
      for i in range(-5,6):
        if j==4 and i<=-3:continue
        for y in range(FLOOR+7,FLOOR+7+6-abs(i)):put(i,y,j,'spruce_planks' if abs(i)<4 else 'stone_bricks')
    for i in range(5,11):
      for j in range(-2,4):
        if i in (5,10) or j in (-2,3):put(i,FLOOR+10,j,'deepslate_bricks');put(i,FLOOR+11,j,'polished_tuff')
        if i in (6,7,8,9) and j in (-1,0,1,2) and not(i==8 and j==1):put(i,FLOOR+11,j,'dark_oak_planks')
    for i,j in [(6,-1),(9,-1),(6,2),(9,2)]:
      for y in range(FLOOR+12,FLOOR+15):put(i,y,j,'copper_block')
    for i in range(6,10):
      for j in range(-1,3):
        if not(i==9 and j==2):put(i,FLOOR+15,j,'dark_oak_planks' if (i+j)%3 else 'snow_block')
    for i,j in [(7,0),(8,0),(7,1),(8,1)]:put(i,FLOOR+12,j,'copper_block');put(i,FLOOR+13,j,'sea_lantern')
    need(len(ed)==828 and len(roots)==128,'authored lamp native census differs');r=rooted(raw,ed);after=raw|ed;route=route_proof(raw,after,X,Z,roots,g);np=niche(raw,after);dp=district(beforeWide,beforeWide|ed)
    rec={'name':'Iceglass Lamp House','realm':'articuno','architecture':'Abandoned human mountain relay station with gabled snow roof, ruined southwest wing and copper beacon tower','centerXZ':[X,Z],'floorY':FLOOR,'nativeRootColumns':sorted(roots),'actualNativeAddedBlocks':len(ed),'actualRootedNativeBlocks':r,'materials':dict(Counter(s['Name'] for s in ed.values())),'localTopology':route,'actualF014StaticNiche':np,'actualDistrictRoute':dp}
    return ed,rec
def build(base,guard,topo,out):
    need(h(base.read_bytes())==BASE,'wrong exact side-bank parent');g=guard_data(guard,topo);edits,site=plan(base,g);by=defaultdict(lambda:defaultdict(dict))
    for (x,y,z),s in edits.items():
      cx,cz=x//16,z//16;by[region(cx,cz)][cx%32+32*(cz%32)][x%16,y,z%16]=s
    proof={}
    with ZipFile(base) as a,ZipFile(out,'x') as dst:
      meta=json.loads(a.read('geometry-receipt.json'));rows=meta['regions']
      for n in sorted(rows):
        original=a.read(n);need(h(original)==rows[n]['sha256'],'prior region digest mismatch')
        if n not in by:zip_item(dst,n,original);continue
        p=records(original);pack=dict(p);rx,rz=map(int,n[9:-4].split('.'));count=0
        for i,j in by[n].items():
          cx,cz=rx*32+i%32,rz*32+i//32;opts=nursery_opts(cx,cz);opts.update(macro_woodland=True,macro_habitat_sources=True,moltres_cool_sources=True,macro_vista_logs=True)
          before=parse_chunk(payload(p[i]),cx,cz,**opts);need(not(j.keys()&before.keys()),'native planned lamp edit not empty');after=before|{k:s['Name'] for k,s in j.items()};writeopts={k:v for k,v in opts.items() if k!='extra_dry'}
          pack[i]=encode(chunk_nbt(cx,cz,after,**writeopts));need(parse_chunk(payload(pack[i]),cx,cz,**opts)==after,'native lamp codec differs')
          u,v=raw_states(p[i]),raw_states(pack[i]);need(v.keys()-u.keys()==j.keys() and all(v[k]==u[k] for k in u) and all(v[k]==s for k,s in j.items()),'native lamp raw additions differ');count+=len(j)
        raw=rebuild(original,pack);need(records(raw)==pack and raw[4096:8192]==original[4096:8192],'native lamp region/header differs');need(all(pack[i]==p[i] for i in p if i not in by[n]),'unrelated native packet changed')
        rows[n]['sha256']=h(raw);rows[n]['dry_blocks']+=count;zip_item(dst,n,raw);proof[n]={'packets':sorted(by[n]),'sourceRegion':h(original),'targetRegion':h(raw),'nativeAddedBlocks':count}
      meta['dry_blocks']+=len(edits);rec={'schema':'origins/iceglass-lamp-house/1','base':BASE,'site':site,'regions':proof,'protectedColumns':GUARDS,'priorTopology':TOPO,'runtimeActivated':False,'stage33AuthorityRepinned':False,'paidMaterialAuthority':False,'visualApproval':False};meta['composition']['iceglassLampHouse']=rec;zip_item(dst,'geometry-receipt.json',json.dumps(meta,sort_keys=True).encode()+b'\n');zip_item(dst,'README.txt',b'OFF actual Iceglass Lamp House and F014 static geometry; no runtime, spawn or paid authority.\n')
    with ZipFile(base) as a,ZipFile(out) as b:
      before,after=local(a,X,Z),local(b,X,Z);roots={tuple(v) for v in site['nativeRootColumns']};need(after==before|edits and route_proof(before,after,X,Z,roots,g)==site['localTopology'] and niche(before,after)==site['actualF014StaticNiche'] and rooted(before,edits)==site['actualRootedNativeBlocks'],'actual native lamp local readback differs');bw,aw=wide(a),wide(b);need(aw==bw|edits and district(bw,aw)==site['actualDistrictRoute'],'actual signed district native readback route differs')
    return {'archive':h(out.read_bytes()),**rec,'actualPostWriteLocalAndDistrictNativeProof':True}
if __name__=='__main__':
    p=ArgumentParser(description=__doc__)
    for k in ('base','guard','topo','out'):p.add_argument(k,type=Path)
    print(json.dumps(build(**vars(p.parse_args())),sort_keys=True,indent=2))
