"""OFF actual vanilla-safe three-realm nursery groundworks on exact cb094 terrain.

This archive deliberately does not place any Cobblemon fruit, leaf or log.
It prepares compact distinct rooted soil pockets and retaining lips, and
three real exposed copper ore nodes. The native future crop sockets remain
empty. No native host, resource credit, stage cutover or spawn is authorized.
"""
from argparse import ArgumentParser
from collections import defaultdict
from itertools import product
from io import BytesIO
from pathlib import Path
from zipfile import ZipFile,ZipInfo,ZIP_DEFLATED
import json,zlib
from capture_nursery_native_design import plan,GEOMETRY,SURVEY,SURVEY_SHA,Actual,REALMS,APR,RAW,ORE,add,h,need,canon
from offline_anvil import chunk_nbt,parse_chunk,SECTOR,MELTWATER_SOURCES
from galespine_lee_spall import records,payload,chunk_key
from compact_realm_access_routes import PASSABLE
WORLD=Path(__file__).resolve().parents[1]
LAYOUT='1631f0a748fbc5850a34d10c00852b57184d55f5f925593d4336e0ec0f9bb16c'
PROVIDERS=WORLD/'qa/evidence/Final-Physical-Providers-33-OFF.json'
SOIL={'Articuno':'minecraft:podzol','Zapdos':'minecraft:dirt','Moltres':'minecraft:podzol'}
LIP={'Articuno':('minecraft:tuff','minecraft:polished_tuff'),'Zapdos':('minecraft:cobblestone','minecraft:polished_andesite'),'Moltres':('minecraft:blackstone','minecraft:smooth_basalt')}
GROUND={'Articuno':{'minecraft:tuff','minecraft:andesite','minecraft:stone'},'Zapdos':{'minecraft:clay','minecraft:tuff','minecraft:andesite','minecraft:basalt'},'Moltres':{'minecraft:terracotta','minecraft:tuff','minecraft:basalt','minecraft:smooth_basalt','minecraft:blackstone'}}
def decode(raw,cx,cz):
 return parse_chunk(raw,cx,cz,extra_dry={'moss_block'},persistent_spruce=True,wetland_plants=True,cook_plants=True,commercial_shelf=True,stormfern_hosts=True,meltwater_sources=(cx,cz)==(-81,-28))
def region(p):return f'region/r.{p[0]//512}.{p[2]//512}.mca'
def plan_groundworks(jar,geometry):
 raw=canon(plan(jar,geometry,SURVEY.read_bytes()))+b'\n';need(h(raw)==LAYOUT,'exact native future palette design changed')
 layout=json.loads(raw);survey=json.loads(SURVEY.read_bytes());old=Actual(geometry)
 guard=json.loads(PROVIDERS.read_bytes());need(guard['geometry']==GEOMETRY and len(guard['exactPhysicalStates'])==276,'native profession/court guard scope differs')
 protected={}
 for _,_,x,y,z,m in guard['exactPhysicalStates']:
  if (x,y,z) in protected:need(protected[x,y,z]==m,'ambiguous physical provider guard')
  protected[x,y,z]=m
 for realm in REALMS:
  for x,y,z in survey['realms'][realm]['route']:
   for dy in (-1,0,1,2):protected[x,y+dy,z]=old.get(x,y+dy,z)
  for n in survey['realms'][realm]['nodes']:
   x,y,z=n['host'];sx,sy,sz=n['stance']
   for p,m in (((x,y-1,z),n['hostSupport']),((sx,sy-1,sz),n['stanceSupport']),((sx,sy,sz),'minecraft:air'),((sx,sy+1,sz),'minecraft:air')):
    if p in protected:need(protected[p]==m,'survey guard conflict')
    protected[p]=m
 sockets={tuple(c['at']) for n in layout['nodes'] if n['materialOutput']==APR for c in n['states']}
 ray={tuple(p) for n in layout['nodes'] for p in n['rayAirCells']}
 need(all(old.get(*p)=='minecraft:air' for p in sockets|ray),'future socket/eye corridor changed')
 edits={};details=[]
 def get(p):
  try:return old.get(*p)
  except KeyError:return None
 def safe(p,material):
  return p not in protected and p not in sockets and p not in ray and p not in edits and get(p)==material
 try:
  for n in layout['nodes']:
   realm=n['realm'];target=tuple(n['target']);stance=tuple(n['stance']);steps=[]
   def put(p,before,after,kind):
    need(safe(p,before) and before!=after,'invalid explicit groundworks cell')
    edits[p]=(before,after);steps.append({'at':list(p),'before':before,'after':after,'kind':kind})
   if n['materialOutput']==RAW:
    put(target,'minecraft:air',ORE,'real_ore_node')
    dx,_,dz=tuple(a-b for a,b in zip(target,stance));side=(-dz,0,dx)
    # One or two grounded rock ribs behind the exposed ore, never in its dry stance/ray.
    candidates=[add(target,(dx,0,dz)),add(target,side),add(target,tuple(-v for v in side))]
    for p in candidates:
     if safe(p,'minecraft:air') and get(add(p,(0,-1,0))) in GROUND[realm]:
      put(p,'minecraft:air',LIP[realm][0],'natural_ore_backing')
      break
   else:
    root=tuple(n['rootGround']['at']);material=n['rootGround']['material'];support=tuple(n['support'])
    dx,_,dz=tuple(a-b for a,b in zip(support,target));side=(-dz,0,dx)
    need(material in GROUND[realm],'unexpected original root terrain')
    put(root,material,SOIL[realm],'rooted_soil_pocket')
    # Wind-pruned glacial, floodbank and ash beds use two neighboring exact
    # top cells where possible. No new solid height in the planting sockets.
    soilcells=[root]
    for direction in ((dx,0,dz),side,tuple(-v for v in side)):
     for rise in (0,1,-1):
      p=add(root,add(direction,(0,rise,0)));m=get(p)
      if m in GROUND[realm] and safe(p,m) and get(add(p,(0,1,0)))=='minecraft:air' and add(p,(0,1,0)) not in protected and add(p,(0,1,0)) not in ray:
       put(p,m,SOIL[realm],'soil_pocket_shoulder');soilcells.append(p)
       break
     if len(soilcells)==3:break
    # Low stone checks behind the root beds visually distinguish designed
    # worked drainage; at most two cells and no path/canopy intrusion.
    for i,direction in enumerate(((2*dx,0,2*dz),(dx+side[0],0,dz+side[2]),(dx-side[0],0,dz-side[2]))):
     for rise in (0,1,-1):
      p=add(root,add(direction,(0,1+rise,0)))
      if safe(p,'minecraft:air') and get(add(p,(0,-1,0))) in GROUND[realm]:
       put(p,'minecraft:air',LIP[realm][len(steps)%2],'low_retaining_lip')
       break
     if sum(v['kind']=='low_retaining_lip' for v in steps)==2:break
    need(len(soilcells)>=2,'no visually coherent soil bed at '+n['id'])
   details.append({'id':n['id'],'realm':realm,'futureNativeFruit':n['materialOutput']==APR,'changes':steps})
  need(all(old.get(*p)==m for p,m in protected.items()) and not edits.keys()&(set(protected)|sockets|ray),'existing profession or route envelope guard conflict')
 finally:old.z.close()
 return edits,details,protected,sockets,ray

def build(jar,geometry):
 need(h(geometry)==GEOMETRY,'exact stage33 ancestor only')
 edits,details,protected,sockets,ray=plan_groundworks(jar,geometry)
 with ZipFile(BytesIO(geometry)) as z:
  meta=json.loads(z.read('geometry-receipt.json'));regions={n:z.read(n) for n in meta['regions']}
 need(all(h(raw)==meta['regions'][n]['sha256'] for n,raw in regions.items()),'actual ancestor region mismatch')
 by_region=defaultdict(dict)
 for p,delta in edits.items():by_region[region(p)][p]=delta
 touched=[];changed={}
 for name,delta in sorted(by_region.items()):
  old=regions[name];original=records(old);out=dict(original);by=defaultdict(dict)
  for (x,y,z),values in delta.items():by[x//16,z//16][x%16,y,z%16]=values
  for (cx,cz),d in sorted(by.items()):
   k=chunk_key(cx,cz);src=payload(original[k]);prior=decode(src,cx,cz)
   need(all(prior.get(p,'minecraft:air')==a for p,(a,b) in d.items()),'native precondition changed')
   wet=(cx,cz)==(-81,-28)
   # Strict raw old metadata reproducibility, never reconstruct unseen native packet metadata.
   need(any(src==chunk_nbt(cx,cz,prior,persistent_spruce=p,wetland_plants=w,cook_plants=c,commercial_shelf=s,stormfern_hosts=f,meltwater_sources=wet) for p,w,c,s,f in product((True,False),repeat=5)),'old native packet metadata not reproducible')
   expected=prior|{p:b for p,(a,b) in d.items()}
   dst=chunk_nbt(cx,cz,expected,persistent_spruce=True,wetland_plants=True,cook_plants=True,commercial_shelf=True,stormfern_hosts=True,meltwater_sources=wet)
   need(decode(dst,cx,cz)==expected,'native packet readback differs')
   blob=zlib.compress(dst,9);packet=(len(blob)+1).to_bytes(4,'big')+b'\2'+blob;out[k]=packet+bytes(-len(packet)%SECTOR)
   touched.append({'region':name,'chunk':[cx,cz],'packet':k,'before':h(src),'after':h(dst),'oldOccupiedExact':len(prior)-sum(a!='minecraft:air' for a,b in d.values()),'additions':sum(a=='minecraft:air' for a,b in d.values()),'materialReplacements':sum(a!='minecraft:air' for a,b in d.values())})
  header=bytearray(SECTOR);parts=[];sector=2
  for k,p in sorted(out.items()):
   n=len(p)//SECTOR;need(0<n<256,'invalid packet size');header[k*4:k*4+4]=sector.to_bytes(3,'big')+bytes([n]);sector+=n;parts.append(p)
  new=bytes(header)+old[SECTOR:2*SECTOR]+b''.join(parts);need(records(new)==out,'packet table mismatch')
  changed[name]={'before':h(old),'after':h(new),'changedPackets':sorted(chunk_key(cx,cz) for cx,cz in by)}
  regions[name]=new;meta['regions'][name]['sha256']=h(new);meta['regions'][name]['dry_blocks']+=sum(a=='minecraft:air' for a,b in delta.values())
 additions=sum(a=='minecraft:air' for a,b in edits.values());replacements=len(edits)-additions
 meta['dry_blocks']+=additions
 meta['composition']['captureNurseryGroundworks']={'parent':GEOMETRY,'layout':LAYOUT,'details':details,'nativeCropSocketsReserved':len(sockets),'addedDryBlocks':additions,'intentionalSoilReplacements':replacements,'runtimeActivated':False}
 result=BytesIO()
 with ZipFile(result,'w') as z:
  def put(k,v):z.writestr(ZipInfo(k,(2026,1,1,0,0,0)),v,ZIP_DEFLATED,compresslevel=9)
  for k,v in sorted(regions.items()):put(k,v)
  put('geometry-receipt.json',json.dumps(meta,sort_keys=True).encode());put('README.txt',b'OFF actual vanilla-safe nursery groundworks, real copper, empty genuine Apricorn sockets; no activation.')
 proof={'schema':'origins/capture-nursery-groundworks/1','base':GEOMETRY,'archive':h(result.getvalue()),'layout':LAYOUT,'survey':SURVEY_SHA,
  'regions':changed,'touched':touched,'unrelatedRegions':len(regions)-len(changed),'details':details,'additions':additions,'soilReplacements':replacements,
  'allSourceGuards':len(protected),'emptyNativeCropSockets':len(sockets),'rayAirCells':len(ray),'physicalCopperNodes':3,
  'nativeApricornBlocksPlaced':0,'resourceCreditAuthorized':False,'activated':False}
 return result.getvalue(),proof
if __name__=='__main__':
 p=ArgumentParser(description=__doc__)
 for k in ('jar','geometry','out','proof'):p.add_argument(k,type=Path)
 a=p.parse_args();raw,proof=build(a.jar.read_bytes(),a.geometry.read_bytes())
 with a.out.open('xb') as f:f.write(raw)
 with a.proof.open('x') as f:json.dump(proof,f,sort_keys=True)
 print(json.dumps(proof,sort_keys=True))
