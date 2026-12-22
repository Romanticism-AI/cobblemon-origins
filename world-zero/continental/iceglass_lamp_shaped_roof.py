"""Exact native partial roof shapes, timber braces and openings for Iceglass Lamp House."""
from argparse import ArgumentParser
from collections import Counter,defaultdict
from pathlib import Path
from zipfile import ZipFile
from itertools import product
import json,sys
W=Path(__file__).resolve().parents[1];sys.path[:0]=[str(W/p) for p in ('','continental','qa','platform','zapdos','moltres','wildlife','wildlife/renewable_population','articuno','economy')]
from main_route_rock_relief import local,solids,guard_data,route_proof,GUARDS,TOPO
from iceglass_lamp_house import wide,niche,district,X,Z,FLOOR
from macro_native_landmass_build import records,payload,encode,rebuild,zip_item,h,need,raw_states,region
from verify_early_nursery_world_combined import nursery_opts
from offline_anvil import parse_chunk,chunk_nbt,LAMP_ROOF_STATES,LAMP_ROOF_KEYS,lamp_shape_properties
from verify_macro_late_landmarks import native_dry_graph,distances
BASE='acc26b5883ab073938966b62e6443ae4d3a773e0bcb2d17293fd9cd6af63bde1'
def shape_state(key):return {'Name':key.split('[',1)[0],'Properties':lamp_shape_properties(key)}
def edits_for(raw,g):
 shape={p:shape_state(k) for p,k in LAMP_ROOF_STATES.items()};material={};remove=set()
 def m(i,y,j,name):material[X+i,y,Z+j]={'Name':'minecraft:'+name}
 for i in (-4,4):
  for dy in (3,4):remove.add((X+i,FLOOR+dy,Z+4))
  for ii in (i-1,i+1):
   for dy in (3,4):m(ii,FLOOR+dy,4,'dark_oak_planks')
  m(i,FLOOR+2,4,'dark_oak_planks');m(i,FLOOR+5,4,'polished_tuff')
 for i in (-6,6):
  for dy in (3,4,5,6):m(i,FLOOR+dy,4,'calcite' if dy==5 else 'polished_tuff')
 for j in (-3,4):
  for i in (range(-4,5) if j==-3 else range(-2,4)):m(i,FLOOR+7,j,'dark_oak_planks')
  for dy in range(7,13):m(0,FLOOR+dy,j,'dark_oak_planks')
  for i,dy in ((-3,8),(-2,9),(-1,10),(1,10),(2,9),(3,8)):
   p=X+i,FLOOR+dy,Z+j
   if p in raw and raw[p]['Name']=='minecraft:spruce_planks':m(i,FLOOR+dy,j,'dark_oak_planks')
 material={p:s for p,s in material.items() if raw.get(p)!=s and p not in shape};need(all(p in raw for p in material.keys()|remove),'historic facade source absent');need(not({p[::2] for p in shape.keys()|material.keys()|remove}&g),'roof/facade crosses prior protected columns');need(len(shape)==127 and len(shape.keys()&raw.keys())==121 and len(shape.keys()-raw.keys())==6 and len(material)==55 and len(remove)==4,'exact roof edit roster differs');need(all(raw[p]['Name'] in ('minecraft:dark_oak_planks','minecraft:snow_block','minecraft:polished_tuff') for p in shape.keys()&raw.keys()),'unexpected prior roof source state')
 return shape|material|{p:None for p in remove}
def apply(raw,edits):
 out={p:s for p,s in raw.items() if p not in edits};out.update({p:s for p,s in edits.items() if s is not None});return out
def topology(before,after,g):
 a=native_dry_graph(solids(before));b=native_dry_graph(solids(after));P={p for p in a if abs(p[0]-X)==27 or abs(p[2]-Z)==27 or p[::2] in g};Q={p for p in b if abs(p[0]-X)==27 or abs(p[2]-Z)==27 or p[::2] in g};need(P==Q,'roof local protected terminal set differs');ad={p:distances(a,p) for p in P};bd={p:distances(b,p) for p in P};need(all(ad[p].get(q)==bd[p].get(q) for p in P for q in P),'roof prior exact local route changed');r0=set().union(*(v.keys() for v in ad.values()));r1=set().union(*(v.keys() for v in bd.values()));need(r0==r1,'roof coarse occupancy changed reachable dry stances')
 checks=0
 for x,y,z in LAMP_ROOF_STATES:
  for dx,dy,dz in product(range(-4,5),range(-3,4),range(-4,5)):
   need((x+dx,y+dy,z+dz) not in r0 and (x+dx,y+dy,z+dz) not in r1,'partial roof shape adjacent to reachable dry feet');checks+=1
 return {'actualPriorProtectedAndBoundaryPairsExact':len(P)**2,'actualReachableDryStancesExact':len(r0),'actualConservativeShapeJumpNeighborhoodProbes':checks,'reachableFeetNearPartialShape':0,'collisionClaim':'partial shape cells strictly unreachable from old/new dry graph, not modeled as walkable stairs'}
def build(base,guard,topo,out):
 need(h(base.read_bytes())==BASE,'wrong exact cold-shore parent');g=guard_data(guard,topo)
 with ZipFile(base) as a:before=local(a,X,Z);bw=wide(a)
 edits=edits_for(before,g);after=apply(before,edits);route=topology(before,after,g);np=niche(before,after);dp=district(bw,apply(bw,edits));by=defaultdict(lambda:defaultdict(dict))
 for (x,y,z),s in edits.items():
  cx,cz=x//16,z//16;by[region(cx,cz)][cx%32+32*(cz%32)][x%16,y,z%16]=s
 proof={};total=Counter();negative=0
 with ZipFile(base) as a,ZipFile(out,'x') as dst:
  meta=json.loads(a.read('geometry-receipt.json'));rows=meta['regions']
  for n in sorted(rows):
   original=a.read(n);need(h(original)==rows[n]['sha256'],'prior native region digest mismatch')
   if n not in by:zip_item(dst,n,original);continue
   p=records(original);pack=dict(p);rx,rz=map(int,n[9:-4].split('.'));count=Counter()
   for i,j in by[n].items():
    cx,cz=rx*32+i%32,rz*32+i//32;opts=nursery_opts(cx,cz);opts.update(macro_woodland=True,macro_habitat_sources=True,moltres_cool_sources=True,macro_vista_logs=True,late_cold_shore_sources=True);old=parse_chunk(payload(p[i]),cx,cz,**opts);new=dict(old)
    for k,s in j.items():
     x,y,z=k;pos=cx*16+x,y,cz*16+z
     if s is None:need(k in old,'window source absent');del new[k];count['removedWindowVoxels']+=1
     elif pos in LAMP_ROOF_STATES:
      if k in old:count['replacedWithNativePartialShape']+=1
      else:count['addedNativeEaveSlab']+=1
      new[k]=LAMP_ROOF_STATES[pos]
     else:need(k in old,'facade source absent');new[k]=s['Name'];count['facadeMaterialChanges']+=1
    writeopts={k:v for k,v in opts.items() if k!='extra_dry'};writeopts['lamp_roof_shapes']=True;pack[i]=encode(chunk_nbt(cx,cz,new,**writeopts));need(parse_chunk(payload(pack[i]),cx,cz,**dict(opts,lamp_roof_shapes=True))==new,'native shape codec roundtrip differs')
    u,v=raw_states(p[i]),raw_states(pack[i]);need({k for k in u.keys()|v.keys() if u.get(k)!=v.get(k)}==j.keys() and all(v.get(k)==s for k,s in j.items()),'actual native shape raw changes differ')
    shapeKeys=[k for k in j if new.get(k) in LAMP_ROOF_KEYS]
    if shapeKeys:
     try:parse_chunk(payload(pack[i]),cx,cz,**opts)
     except ValueError:negative+=1
     else:raise ValueError('unscoped native lamp shape accepted')
     wrong=next((a,b,c) for b in range(130,150) for a in range(16) for c in range(16) if (cx*16+a,b,cz*16+c) not in LAMP_ROOF_STATES)
     try:chunk_nbt(cx,cz,new|{wrong:new[shapeKeys[0]]},**writeopts)
     except ValueError:negative+=1
     else:raise ValueError('wrong-position native shape accepted')
   raw=rebuild(original,pack);need(records(raw)==pack and raw[4096:8192]==original[4096:8192],'native roof region/header differs');need(all(pack[i]==p[i] for i in p if i not in by[n]),'unrelated packet changed');rows[n]['sha256']=h(raw);rows[n]['dry_blocks']+=count['addedNativeEaveSlab']-count['removedWindowVoxels'];zip_item(dst,n,raw);proof[n]={'packets':sorted(by[n]),'sourceRegion':h(original),'targetRegion':h(raw),**count};total.update(count)
  need(dict(total)=={'removedWindowVoxels':4,'replacedWithNativePartialShape':121,'addedNativeEaveSlab':6,'facadeMaterialChanges':55},'native shape census differs');meta['dry_blocks']+=2;rec={'schema':'origins/iceglass-lamp-shaped-roof/1','base':BASE,'nativePartialShapeScopes':[[p,shape_state(k)] for p,k in sorted(LAMP_ROOF_STATES.items())],'nativeChanges':dict(total),'negativeUnscopedOrWrongPositionRefusals':negative,'localTopology':route,'actualF014StaticNiche':np,'actualDistrictRoute':dp,'regions':proof,'runtimeActivated':False,'stage33AuthorityRepinned':False,'visualApproval':False};meta['composition']['iceglassLampShapedRoof']=rec;zip_item(dst,'geometry-receipt.json',json.dumps(meta,sort_keys=True).encode()+b'\n');zip_item(dst,'README.txt',b'OFF actual scoped native stair/slab roof, windows and timber details; no runtime or authority.\n')
 with ZipFile(base) as a,ZipFile(out) as b:
  old,new=local(a,X,Z),local(b,X,Z);need(new==apply(old,edits) and topology(old,new,g)==route and niche(old,new)==np and district(wide(a),wide(b))==dp,'actual native partial roof postwrite proof differs')
 return {'archive':h(out.read_bytes()),**rec,'actualPostWriteNativeProof':True}
if __name__=='__main__':
 p=ArgumentParser(description=__doc__)
 for k in ('base','guard','topo','out'):p.add_argument(k,type=Path)
 print(json.dumps(build(**vars(p.parse_args())),sort_keys=True,indent=2))
