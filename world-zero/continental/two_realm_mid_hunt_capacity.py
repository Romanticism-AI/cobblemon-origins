"""Moltres L3–4 and Zapdos L6–7 clustered additional native beds, OFF."""
from argparse import ArgumentParser
from pathlib import Path
from collections import Counter
from math import hypot,dist
from zipfile import ZipFile
import json,sys
from three_realm_mid_hunt_landforms import (CAT,dig,need,collision,topmap,read_world,records,decode,
    coords,region_id,chunk_nbt,parse_chunk,OPTS,encode,rebuild,zip_item,stance_graph,walk,reconstruct,first_hit,D8)
PARENT='40aa6f0c74f862fc140764db1f1c6b3a636c8398a0af2eff63b093b89c39efe0'
SITES={
 'Cinderline Warm Lee Upper Burrows':('Moltres',(-2004,77,1609),175,(
  ('warmlee-charmander-2','F065','Charmander',4,(-2046,89,1587),(-2046,88,1595),'smooth_basalt','rock'),
  ('warmlee-ekans-2','F070','Ekans',4,(-2052,88,1641),(-2052,88,1633),'blackstone','ash'),
  ('warmlee-numel-2','F078','Numel',3,(-2076,97,1677),(-2076,96,1669),'terracotta','ash'),
  ('warmlee-charmander-3','F065','Charmander',4,(-2019,92,1710),(-2019,93,1718),'smooth_basalt','rock'))),
 'Fulgar Leeward Training Ground':('Zapdos',(2381,113,227),170,(
  ('fulgar-riolu-2','F051','Riolu',6,(2358,112,198),(2358,112,190),'andesite','rock'),)),
 'Galespine High and Low Pasture':('Zapdos',(2228,143,-581),165,(
  ('galespine-croagunk-2','F039','Croagunk',7,(2109,73,-576),(2117,74,-576),'clay','wetland'),
  ('galespine-shinx-2','F056','Shinx',7,(2277,153,-645),(2285,153,-645),'moss_block','meadow'),
  ('galespine-shinx-3','F056','Shinx',7,(2307,145,-636),(2299,147,-636),'moss_block','meadow'))),
}
ALLOWED={'tuff','polished_tuff','andesite','basalt','smooth_basalt','blackstone','terracotta','yellow_terracotta','clay','moss_block','stone'}
def bounds(a,r):
 x,_,z=a;return x-r,x+r,z-r,z+r
def inherited_witnesses(receipt):
 feet=set();beds=set()
 def scan(obj):
  if isinstance(obj,dict):
   if isinstance(obj.get('bed'),(tuple,list)) and len(obj['bed'])==3 and all(isinstance(v,int) for v in obj['bed']):
    beds.add(tuple(obj['bed']));feet.add(tuple(obj['bed']))
    if isinstance(obj.get('observer'),(tuple,list)) and len(obj['observer'])==3:feet.add(tuple(obj['observer']))
    for k in ('retreatA','retreatB'):
     for p in obj.get(k,()):
      if isinstance(p,(tuple,list)) and len(p)==3:feet.add(tuple(p))
   for v in obj.values():scan(v)
  elif isinstance(obj,list):
   for v in obj:scan(v)
 scan(receipt)
 return beds,feet
def design(realm,anchor,R,rows,w,registry,priorbeds,priorfeet,global_new):
 W=collision(w);G=stance_graph(W);_,d=walk(W,G,anchor);T=topmap(W);delta={};reviews=[];reserved=set(priorfeet)
 allbeds={r[4] for v in SITES.values() for r in v[3]}
 for slot,family,species,level,bed,obs,material,style in rows:
  reg=registry[family];need(reg['species']==species and realm in reg['realms'],'registry mismatch')
  x,y,z=bed;need(bed in d and obs in d,'native bed observer absent')
  need(all(hypot(x-a,z-c)>=32 for a,b,c in priorbeds),'prior bed overlap '+slot)
  need(all(hypot(x-a,z-c)>=24 for a,b,c in allbeds-{bed}),'new candidate bed overlap '+slot)
  base={(X,y-1,Z) for X in range(x-2,x+3) for Z in range(z-2,z+3)}
  need(all(w.get(p) in ALLOWED and all((p[0],p[1]+i,p[2]) not in w for i in range(1,5)) for p in base),'native flat floor/air mismatch')
  eye=(obs[0]+.5,obs[1]+1.62,obs[2]+.5);tar=(x+.5,y+.4,z+.5);need(first_hit(w,eye,tar) is None,'native eye ray blocked')
  # Make threats/readability exact: separate actual protected bed floor,
  # narrow irregular ecological shoulder patch, no invented blocks or obstacles.
  loc={}
  for X in range(x-8,x+9):
   for Z in range(z-8,z+9):
    if (X,Z) not in T or ((X-x)/8)**2+((Z-z)/7)**2>1:continue
    H=T[X,Z];p=(X,H,Z);old=w.get(p)
    if old not in ALLOWED:continue
    if p not in base and any(hypot(X-a,Z-c)<=3 for a,b,c in priorfeet):continue
    if style=='ash':k='terracotta' if abs((Z-z)-.18*(X-x)**2+2)<2.5 else 'tuff'
    elif style=='wetland':k='clay' if abs(Z-z+.12*(X-x)**2)<2.5 else 'moss_block' if H>=y-2 else 'tuff'
    elif style=='meadow':k='moss_block' if abs(Z-z)<4 and H<=y+2 else 'andesite'
    else:k='andesite' if abs(Z-z)>3 else 'smooth_basalt'
    if p in base:k=material
    if old!=k:loc[p]=k
  for p in base:
   need(not any(hypot(p[0]-a,p[2]-c)<=2 for a,b,c in priorfeet),'prior retreat near new bed floor')
   if w[p]!=material:loc[p]=material
  need(not delta.keys()&loc.keys(),'capacity material overlap');delta.update(loc)
  # Retreat paths must not touch any old proof foot or another new retreat,
  # nor approach within five blocks of the other bed center.
  exclusions=set(reserved)|set(global_new)|{p for p in d if any(hypot(p[0]-a,p[2]-c)<5 for a,b,c in allbeds)}
  exclusions.discard(obs)
  vx,vz=obs[2]-z,x-obs[0];paths=[]
  for sign in (-1,1):
   p,dd=walk(W,G,obs,exclude=exclusions|{t for path in paths for t in path[1:]})
   ends=[t for t,v in dd.items() if 12<=v<=36 and ((t[0]-obs[0])*vx+(t[2]-obs[2])*vz)*sign>=20 and hypot(t[0]-x,t[2]-z)>=13]
   need(bool(ends),'independent retreat missing '+slot)
   end=min(ends,key=lambda t:(dd[t],t));paths.append(reconstruct(p,end))
  need(set(paths[0][1:]).isdisjoint(paths[1][1:]),'retreat alias')
  need(not (set(paths[0])|set(paths[1]))&global_new,'other slot retreat collision')
  global_new.update(paths[0]);global_new.update(paths[1]);reserved.update(paths[0]);reserved.update(paths[1])
  reviews.append(dict(slot=slot,family=family,species=species,level=level,bed=bed,observer=obs,bedSupport=material,bedRadius=2,bedClearance=4,anchorToBed=d[bed],anchorToObserver=d[obs],retreatA=paths[0],retreatB=paths[1],rayDistance=round(dist(eye,tar),3),recolored=len(loc)))
 C=collision(w|delta);need(stance_graph(C)==G,'native old collision/stance changed')
 return delta,reviews
def export(parent,catalog,out,codec):
 need(dig(parent.read_bytes())==PARENT and dig(catalog.read_bytes())==CAT,'wrong parent/catalog exact')
 registry={r['id']:r for r in json.loads(catalog.read_text())['registry']};bins={};groups={};global_new=set()
 with ZipFile(parent) as a:
  receipt=json.loads(a.read('geometry-receipt.json'));priorbeds,priorfeet=inherited_witnesses(receipt)
  # Prior explicitly known legacy sites not represented as bed records.
  priorbeds.update({(-2004,77,1609),(2005,81,966),(-263,172,2137)})
  priorfeet.update({(-2009,78,1605),(2005,81,958),(-269,170,2140)})
  for name,(realm,anchor,R,rows) in SITES.items():
   old=read_world(a,{'bounds':bounds(anchor,R)});delta,review=design(realm,anchor,R,rows,old,registry,priorbeds,priorfeet,global_new)
   for (x,y,z),v in delta.items():
    n=region_id(x,z);i=x//16%32+32*(z//16%32);p=x%16,y,z%16;b=bins.setdefault(n,{}).setdefault(i,{})
    need(p not in b,'site overlap');b[p]='minecraft:'+v
   for row in review:
    x,y,z=row['bed'];en=[]
    for cx in range((x-8)//16,(x+8)//16+1):
     for cz in range((z-8)//16,(z+8)//16+1):
      n=f'region/r.{cx//32}.{cz//32}.mca';need(cx%32+32*(cz%32) in records(a.read(n)),'missing +/-8 physical envelope');en.append((cx,cz))
    row['nativeEnvelopeChunks']=en
   groups[name]={'realm':realm,'anchor':anchor,'bounds':bounds(anchor,R),'beds':review,'recolored':len(delta)}
   print(name,len(delta),file=sys.stderr,flush=True)
  regions={};cr={};cm={};meta={}
  for n,patches in sorted(bins.items()):
   raw=a.read(n);old=records(raw);cand=dict(old);num=count=0
   for i,delta in sorted(patches.items()):
    u=decode(n,i,old[i]);need(delta.keys()<=u.keys(),'unexpected occupancy');v=u|delta;num+=len(u);count+=len(delta)
    data=chunk_nbt(*coords(n,i),v,persistent_spruce=True,wetland_plants=True,cook_plants=True,commercial_shelf=True)
    need(parse_chunk(data,*coords(n,i),**OPTS)==v,'native codec drift');cand[i]=encode(data)
   region=rebuild(raw,cand);need(records(region)==cand,'native replay drift');regions[n]=region;receipt['regions'][n]['sha256']=dig(region)
   part=rebuild(raw,{i:cand[i] for i in patches});cr[n]=part;cm[n]={'chunks':len(patches),'dry_blocks':num,'sha256':dig(part)}
   meta[n]={'oldRegion':dig(raw),'changedPackets':sorted(patches),'oldVoxels':num,'recolored':count}
  r={'source':PARENT,'groups':groups,'regions':meta,'priorBedWitnessCount':len(priorbeds),'priorFeetWitnessCount':len(priorfeet),'newBeds':8,'newBlocks':0,'newColumns':0,'installed':False,'visualApproval':False}
  receipt['composition']['twoRealmMidHuntCapacity']=r
  with ZipFile(out,'x') as z:
   for n in sorted(receipt['regions']):zip_item(z,n,regions[n] if n in regions else a.read(n))
   zip_item(z,'geometry-receipt.json',json.dumps(receipt,sort_keys=True).encode()+b'\n');zip_item(z,'README.txt',b'OFF two realm mid-hunt capacity.\n')
  rr={'schema':'origins.world-zero.offline-anvil-receipt.v1','terrain_chunks':sum(v['chunks'] for v in cm.values()),'dry_blocks':sum(v['dry_blocks'] for v in cm.values()),'regions':cm}
  with ZipFile(codec,'x') as z:
   for n in sorted(cr):zip_item(z,n,cr[n])
   zip_item(z,'geometry-receipt.json',json.dumps(rr,sort_keys=True).encode()+b'\n');zip_item(z,'README.txt',b'OFF capacity changed packet fixture.\n')
 return {'candidate':dig(out.read_bytes()),'codec':dig(codec.read_bytes()),**r}
if __name__=='__main__':
 p=ArgumentParser(description=__doc__)
 for k in ('parent','catalog','out','codec'):p.add_argument(k,type=Path)
 print(json.dumps(export(**vars(p.parse_args())),sort_keys=True,indent=2))
