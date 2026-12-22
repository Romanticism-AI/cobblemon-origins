"""Actual source-water habitats and dry approaches. No live spawn or behavior approval."""
from argparse import ArgumentParser
from collections import Counter, defaultdict
from fractions import Fraction
from pathlib import Path
from zipfile import ZipFile
import json,sys
W=Path(__file__).resolve().parents[1];sys.path[:0]=[str(W/p) for p in ('','continental','qa','platform','zapdos','moltres','wildlife','wildlife/renewable_population','articuno','economy')]
from main_route_rock_relief import local,solids,guard_data,route_proof,GUARDS,TOPO
from macro_native_landmass_build import records,payload,encode,rebuild,zip_item,h,need,raw_states,region
from verify_early_nursery_world_combined import nursery_opts
from offline_anvil import parse_chunk,chunk_nbt,macro_pool_columns,late_cold_shore_cells,LATE_COLD_SHORE_POOLS,LATE_COLD_SHORE_SOURCES
from verify_macro_late_landmarks import native_dry_graph,distances,ray
BASE='a355ec602d4ca1fd155046fe7ddf79977b0d0e6279a168689aee42d38f88e551'
JAR='77c4866b2e4c38afb488ed09b62ffd2729ce291dc793fca9c055c087f0b03978';ROT='9a80624560badcc794f7a912c0cf2d554f13103c5d931717a87025bfee65ccb0'
D8=tuple((i,j) for i in(-1,0,1) for j in(-1,0,1) if i or j);D4=tuple((i,j) for i,j in D8 if not(i and j));WATER={'Name':'minecraft:water','Properties':{'level':'0'}}
SITES={
 'Shelterwood Sedge Melt Pond':('Shelterwood Basin',(-1285,108,-472),(-1305,104,-468),(-1304,104,-468),(-1299,104,-461),(('F088',2,103,0,1),)),
 'Moraine Pebble Run':('Moraine Intake',(-1791,84,-1092),(-1794,96,-1128),(-1793,96,-1128),(-1790,96,-1126),(('F016',3,93,0,2),)),
 'Iceglass Shiver Tarn':('Iceglass Relay',(-1450,123,-1902),(-1462,131,-1929),(-1461,131,-1929),(-1454,131,-1924),(('F020',7,128,1,2),('F021',7,127,0,1)))}
def wide(arc,X,Z,R=65):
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
def approaches(before,after,name):
 district,anchor,bed,entry,observer,roots=SITES[name];old=native_dry_graph(solids(before));new=native_dry_graph(solids(after));need(all(p in old and p in new for p in (anchor,bed,entry,observer)),'native district dry approach absent');a,b=distances(old,anchor),distances(new,anchor);proof=[]
 for p in (bed,entry,observer):
  need(p in a and a[p]==b.get(p)==distances(new,p).get(anchor),'earlier native district dry approach changed');proof.append({'feet':p,'actualAnchorReciprocalDrySteps':a[p]})
 d=distances(new,bed);e=distances(new,entry);o=distances(new,observer);need(d.get(entry)==e.get(bed)==1 and o.get(entry)==e.get(observer),'dry shore approach/entry changed')
 return {'actualNativeDistrictAnchor':anchor,'districtApproaches':proof,'actualDryBedToEntrySteps':1,'actualObserverToEntryReciprocalDrySteps':o[entry]}
def habitat(after,spec,prior,J):
 name,X,Y,Z,_=spec;district,anchor,bed,entry,observer,roots=SITES[name];f=macro_pool_columns(spec);wet=late_cold_shore_cells(spec);rim={(x+i,z+j) for x,z in f for i,j in D8}-f;props=solids(after);solid={p:m for p,m in props.items() if m!='minecraft:water'};top={}
 for x,y,z in after:top[x,z]=max(top.get((x,z),-999),y)
 floors={};contain=0;shoreChecks=0;airChecks=0
 for x,z in f:
  ys=sorted(y for xx,y,zz in wet if (xx,zz)==(x,z));floor=ys[0]-1;floors[x,z]=floor
  need((x,floor,z) in solid,'native dry pond bed missing')
  for y in ys:
   need(after.get((x,y,z))==WATER,'native water not exact source level0')
   for dx,dz in D4:need((x+dx,y,z+dz) in after,'uncontained actual source water');contain+=1
  for yy in range(Y+1,Y+5):need((x,yy,z) not in after,'native pool headspace obstructed');airChecks+=1
 for x,z in rim:
  need((x,z) in top and top[x,z]>=Y,'native dry rim too low')
  for dx,dz in D8:
   q=x+dx,z+dz
   if q in f:need(top[x,z]-floors[q]<=3,'unsafe dry-to-water floor fall');shoreChecks+=1
 bx,by,bz=bed;support={(bx+i,by-1,bz+j) for i in(-1,0,1) for j in(-1,0,1)};air={(bx+i,y,bz+j) for i in(-1,0,1) for j in(-1,0,1) for y in range(by,by+3)};need(support<=solid.keys() and not air&after.keys(),'native dry landing envelope obstructed')
 def eye(p):return(Fraction(2*p[0]+1,2),Fraction(p[1]*100+162,100),Fraction(2*p[2]+1,2))
 rows=[]
 for family,level,fy,r,d in roots:
  p=prior[family];native=J.read(p['speciesNativePath']);sp=json.loads(native);declared=p['declaredBody'];need(h(native)==p['speciesNativeSha256'] and sp['hitbox']=={'fixed':declared['fixed'],'height':declared['rawHeight'],'width':declared['rawWidth']} and sp['baseScale']==declared['baseScale'],'released species source/scale changed');canonical=[v for v in p['canonicalPlacements'] if v['realm']=='Articuno' and v['district']==district and int(v['level'])==level];need(len(canonical)==1,'canonical water/shore placement differs')
  env={(X+i,y,Z+j) for i in range(-r,r+1) for j in range(-r,r+1) for y in range(fy,fy+d)};need(env<=wet and all(after.get(q)==WATER for q in env),'actual static native water-body envelope not contained');height=Fraction(str(declared['conservativeHeight']));target=(Fraction(2*X+1,2),Fraction(fy)+height/2,Fraction(2*Z+1,2));need(not ray(solid,eye(observer),target),'actual transparent-water rational eye ray obstructed')
  ground=p['groundModelAllowed'];need(ground==(family!='F021'),'unexpected ground permission');land=None
  if ground:
   need(not ray(solid,eye(entry),(Fraction(2*bx+1,2),Fraction(by)+height/2,Fraction(2*bz+1,2))),'actual dry shore body ray obstructed');land={'actualDryBedFeet':bed,'actualEntryFeet':entry,'actualSolidSupportRaw':[[q,after[q]] for q in sorted(support)],'actualDryBodyAir':sorted(air),'actualRationalClearEyeRay':True}
  rows.append({'family':family,'species':p['species'],'canonical':canonical[0],'releasedSpeciesSha256':h(native),'declaredBody':declared,'actualWaterBodyFeetModel':[X,fy,Z],'actualWaterBodySourceEnvelope':[[q,after[q]] for q in sorted(env)],'actualDryObserverFeet':observer,'actualTransparentWaterRationalRay':True,'groundModelAllowed':ground,'dryLanding':land,'actualBboxRecheckRequired':True,'nativeSwimmingBehaviorApproved':False,'nativeSpawnApproved':False,'runtimeActivated':False})
 return {'actualSourceWaterCount':len(wet),'actualWaterColumns':len(f),'actualDryShoreColumns':len(rim),'actualWaterDepthRange':[1,max(Y-y for y in floors.values())],'actualSourceContainmentProbes':contain,'actualDryToWaterFloorProbes':shoreChecks,'actualSurfaceAirProbes':airChecks,'speciesStaticRows':rows,'mutuallyExclusiveBedSeat':len(rows)>1,'simultaneousNewEntitiesAuthorized':0}
def plan(base,jar,rotation,g):
 need((h(jar.read_bytes()),h(rotation.read_bytes()))==(JAR,ROT),'wrong exact species source/rotation evidence');prior={r['family']:r for r in json.loads(rotation.read_bytes())['rows']};edits={};sites={}
 with ZipFile(base) as a,ZipFile(jar) as J:
  for spec in LATE_COLD_SHORE_POOLS:
   name,X,Y,Z,_=spec;raw=local(a,X,Z);T={}
   for x,y,z in raw:T[x,z]=max(T.get((x,z),-999),y)
   f=macro_pool_columns(spec);wet=late_cold_shore_cells(spec);rim={(x+i,z+j) for x,z in f for i,j in D8}-f;need(not(f|rim)&g and (f|rim)<=T.keys(),'native wet/shore footprint crosses protected or void column');changed={}
   for x,z in sorted(f):
    ys=sorted(y for xx,y,zz in wet if (xx,zz)==(x,z));floor=ys[0]-1;need((x,floor,z) in raw and T[x,z]>=Y,'native pool would float');m='clay' if 'Shelterwood' in name else 'andesite' if 'Moraine' in name else 'packed_ice';changed[x,floor,z]={'Name':'minecraft:'+m}
    for y in range(floor+1,T[x,z]+1):
     need((x,y,z) in raw and raw[x,y,z]['Name']!='minecraft:water','new source would replace old fluid/void');changed[x,y,z]=WATER if (x,y,z) in wet else None
   for x,z in sorted(rim):
    y=T[x,z];m=('moss_block' if (x+z)%3 else 'andesite') if 'Shelterwood' in name else ('andesite' if (x+z)%3 else 'calcite') if 'Moraine' in name else ('andesite' if (x+z)%3 else 'snow_block');changed[x,y,z]={'Name':'minecraft:'+m}
   changed={p:s for p,s in changed.items() if raw.get(p)!=s};need(not edits.keys()&changed.keys(),'native wet site edits overlap');after={p:s for p,s in raw.items() if p not in changed};after.update({p:s for p,s in changed.items() if s is not None});r=route_proof(raw,after,X,Z,f,g);w=habitat(after,spec,prior,J);bw=wide(a,X,Z);aw={p:s for p,s in bw.items() if p not in changed};aw.update({p:s for p,s in changed.items() if s is not None});d=approaches(bw,aw,name);sites[name]={'center':[X,Y,Z],'localTopology':r,'actualWetHabitat':w,'actualWideDistrictDryApproach':d};edits.update(changed)
 need({p for p,s in edits.items() if s==WATER}==LATE_COLD_SHORE_SOURCES and len(LATE_COLD_SHORE_SOURCES)==140 and sum(s is None for s in edits.values())==63,'exact new water/air census differs');return edits,sites
def build(base,jar,rotation,guard,topo,out):
 need(h(base.read_bytes())==BASE,'wrong exact lamp-house parent');g=guard_data(guard,topo);edits,sites=plan(base,jar,rotation,g);by=defaultdict(lambda:defaultdict(dict))
 for (x,y,z),s in edits.items():
  cx,cz=x//16,z//16;by[region(cx,cz)][cx%32+32*(cz%32)][x%16,y,z%16]=s
 proof={};total=Counter();scopeNeg=0
 with ZipFile(base) as a,ZipFile(out,'x') as dst:
  meta=json.loads(a.read('geometry-receipt.json'));rows=meta['regions']
  for n in sorted(rows):
   original=a.read(n);need(h(original)==rows[n]['sha256'],'prior native region digest mismatch')
   if n not in by:zip_item(dst,n,original);continue
   packets=records(original);pack=dict(packets);rx,rz=map(int,n[9:-4].split('.'));count=Counter()
   for i,j in by[n].items():
    cx,cz=rx*32+i%32,rz*32+i//32;opts=nursery_opts(cx,cz);opts.update(macro_woodland=True,macro_habitat_sources=True,moltres_cool_sources=True,macro_vista_logs=True);before=parse_chunk(payload(packets[i]),cx,cz,**opts);after=dict(before)
    for k,s in j.items():
     need(k in before and before[k]!='minecraft:water','unexpected native cold-shore source')
     if s is None:del after[k];count['solidToAir']+=1
     elif s==WATER:after[k]='minecraft:water';count['solidToWater']+=1
     else:after[k]=s['Name'];count['dryMaterialChanged']+=1
    writeOpts={k:v for k,v in opts.items() if k!='extra_dry'};writeOpts['late_cold_shore_sources']=True;pack[i]=encode(chunk_nbt(cx,cz,after,**writeOpts));need(parse_chunk(payload(pack[i]),cx,cz,**dict(opts,late_cold_shore_sources=True))==after,'native cold-shore codec differs')
    u,v=raw_states(packets[i]),raw_states(pack[i]);need({k for k in u.keys()|v.keys() if u.get(k)!=v.get(k)}==j.keys() and all(v.get(k)==s for k,s in j.items()),'actual cold-shore raw changes differ')
    if any(s==WATER for s in j.values()):
     try:parse_chunk(payload(pack[i]),cx,cz,**opts)
     except ValueError:scopeNeg+=1
     else:raise ValueError('unscoped new native source accepted')
     p0=next(k for k,s in j.items() if s==WATER);x,y,z=p0;wrong=(x,y+4,z);need((cx*16+x,y+4,cz*16+z) not in LATE_COLD_SHORE_SOURCES,'bad negative scope fixture')
     try:chunk_nbt(cx,cz,dict(after)|{wrong:'minecraft:water'},**writeOpts)
     except ValueError:scopeNeg+=1
     else:raise ValueError('wrong-position new water accepted')
   raw=rebuild(original,pack);need(records(raw)==pack and raw[4096:8192]==original[4096:8192],'native region/header mismatch');need(all(pack[i]==packets[i] for i in packets if i not in by[n]),'unrelated native packet changed');rows[n]['sha256']=h(raw);rows[n]['source_water']=rows[n].get('source_water',0)+count['solidToWater'];rows[n]['dry_blocks']-=count['solidToWater']+count['solidToAir'];zip_item(dst,n,raw);proof[n]={'packets':sorted(by[n]),'sourceRegion':h(original),'targetRegion':h(raw),**count};total.update(count)
  need(total['solidToWater']==140 and total['solidToAir']==63,'actual cold-shore water/air census differs');meta['dry_blocks']-=203;meta['source_water']+=140;rec={'schema':'origins/late-cold-shore-static-habitats/1','base':BASE,'sites':sites,'regions':proof,'actualNativeChanges':dict(total),'exactNegativeUnscopedOrWrongPositionRefusals':scopeNeg,'newPhysicalWaterColumns':105,'newSourceWaterCells':140,'newDistinctStaticRootCandidates':4,'nativeBehaviorApproved':False,'simultaneousNewEntitiesAuthorized':0,'runtimeActivated':False,'stage33AuthorityRepinned':False,'visualApproval':False};meta['composition']['lateColdShoreHabitats']=rec;zip_item(dst,'geometry-receipt.json',json.dumps(meta,sort_keys=True).encode()+b'\n');zip_item(dst,'README.txt',b'OFF cold shore static geometry, no fishing, spawning, swimming or runtime authority.\n')
 prior={r['family']:r for r in json.loads(rotation.read_bytes())['rows']}
 with ZipFile(base) as a,ZipFile(out) as b,ZipFile(jar) as J:
  for spec in LATE_COLD_SHORE_POOLS:
   name,X,Y,Z,_=spec;f=macro_pool_columns(spec);before,after=local(a,X,Z),local(b,X,Z);chosen={p:s for p,s in edits.items() if abs(p[0]-X)<=27 and abs(p[2]-Z)<=27};expected={p:s for p,s in before.items() if p not in chosen};expected.update({p:s for p,s in chosen.items() if s is not None});need(after==expected and route_proof(before,after,X,Z,f,g)==sites[name]['localTopology'] and habitat(after,spec,prior,J)==sites[name]['actualWetHabitat'] and approaches(wide(a,X,Z),wide(b,X,Z),name)==sites[name]['actualWideDistrictDryApproach'],'actual native cold-shore post-write proof differs')
 return {'archive':h(out.read_bytes()),**rec,'actualPostWriteNativeHabitatAndDistrictProof':True}
if __name__=='__main__':
 p=ArgumentParser(description=__doc__)
 for k in ('base','jar','rotation','guard','topo','out'):p.add_argument(k,type=Path)
 print(json.dumps(build(**vars(p.parse_args())),sort_keys=True,indent=2))
