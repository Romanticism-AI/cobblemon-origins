"""Late grounded hunt habitat studies on existing native terrain; OFF, no spawn/economy."""
from argparse import ArgumentParser
from hashlib import sha256
from pathlib import Path
from math import hypot,dist
from collections import Counter
from zipfile import ZipFile
import json,sys
from three_realm_mid_hunt_landforms import (need,dig,collision,topmap,read_world,records,decode,
    coords,region_id,chunk_nbt,parse_chunk,OPTS,encode,rebuild,zip_item,CAT,stance_graph,walk,reconstruct,first_hit)
PARENT='6b8338a06a30753c0ad74610ad7afe3e2839d79b03b6d24e013ec9bc77c69b44'
# group anchor and independent native bed witnesses, with intended landscape palette.
GROUPS={
 'Needlewind Tarns':('Articuno',(-1458,136,-1985),170,(
   ('F022','Sneasel',7,(-1462,131,-1932),(-1470,132,-1932),1,'packed_ice','frost'),
   ('F031','Zorua',8,(-1410,141,-1928),(-1418,141,-1928),1,'tuff','shadow'))),
 'Calcite Breach':('Articuno',(-1052,150,-2461),170,(
   ('F024','Snorunt',9,(-1006,159,-2480),(-998,159,-2480),1,'snow_block','frost'),
   ('F018','Ralts',8,(-950,149,-2446),(-950,151,-2454),1,'calcite','crystal'))),
 'Galespine High Pasture':('Zapdos',(2228,143,-581),150,(
   ('F056','Shinx',7,(2262,148,-603),(2270,148,-603),2,'moss_block','meadow'),
   ('F054','Scyther',8,(2358,146,-579),(2366,145,-579),2,'moss_block','meadow'),
   ('F039','Croagunk',8,(2145,72,-636),(2153,74,-636),2,'clay','channel'))),
 'Thunderhead Scree':('Zapdos',(2160,148,-936),150,(
   ('F052','Rookidee',9,(2091,140,-1011),(2083,140,-1011),2,'andesite','ridge'),)),
 'Embercrust Ravines':('Moltres',(-651,137,2237),150,(
   ('F072','Gible',7,(-633,127,2217),(-625,127,2217),2,'tuff','channel'),
   ('F075','Houndour',7,(-567,130,2208),(-559,131,2208),2,'blackstone','shadow'),
   ('F076','Larvitar',8,(-582,130,2241),(-582,130,2249),2,'basalt','ridge'))),
 'Ashen Crown Shoulders':('Moltres',(132,162,2128),150,(
   ('F081','Rhyhorn',9,(48,158,2139),(56,158,2139),2,'andesite','ridge'),)),
}
ALLOWED={'stone','andesite','tuff','polished_tuff','basalt','smooth_basalt','blackstone','terracotta','calcite','clay','snow_block','packed_ice','moss_block'}
def target(realm,style,dx,dz,y,by,old):
 # Exposed, broken strata follow elevation and asymmetric curved mineral traces.
 if realm=='Articuno':
  if style=='shadow':return 'tuff' if dx-0.35*dz>0 else 'andesite'
  if style=='crystal':return 'calcite' if abs(dz-.16*dx*dx+3)<2.3 else 'andesite'
  return 'packed_ice' if abs(dx-.18*dz*dz+4)<2.5 else 'snow_block' if y>=by-4 and dz<4 else 'andesite'
 if realm=='Zapdos':
  if style=='channel':return 'clay' if abs(dx-.13*dz*dz+2)<2.2 else 'moss_block' if dz<3 and y>=by-3 else 'tuff'
  if style=='meadow':return 'moss_block' if abs(dx+.08*dz*dz)<8 and y>=by-3 else 'andesite'
  return 'andesite' if (y+dx//4)%7 in (0,1,2) else 'tuff'
 if style=='channel':return 'terracotta' if abs(dx+.08*dz*dz-2)<2.2 else 'smooth_basalt' if y<by else 'tuff'
 if style=='shadow':return 'blackstone' if y>=by-4 and dz<4 else 'basalt'
 return 'smooth_basalt' if (y+dz//4)%7 in (0,1) else 'basalt' if dz>0 else 'andesite'
def bounds(anchor,R):
 x,_,z=anchor;return (x-R,x+R,z-R,z+R)
def design(realm,anchor,R,rows,w,registry):
 wc=collision(w);g=stance_graph(wc);_,d=walk(wc,g,anchor);T=topmap(wc)
 delta={};reviews=[];allbeds={v[3] for name,(r,a,s,vs) in GROUPS.items() for v in vs}
 for family,species,level,bed,obs,radius,material,style in rows:
  rec=registry[family];need(rec['species']==species and realm in rec['realms'],'registry mismatch')
  x,y,z=bed;need(bed in d and obs in d,'missing native observer or bed')
  base={(x+i,y-1,z+j) for i in range(-radius,radius+1) for j in range(-radius,radius+1)}
  need(all(w.get(p) in ALLOWED and all((p[0],p[1]+k,p[2]) not in w for k in range(1,5)) for p in base),'missing true flat bed/clearance')
  eye=(obs[0]+.5,obs[1]+1.62,obs[2]+.5);tar=(x+.5,y+.4,z+.5)
  need(first_hit(w,eye,tar) is None,'native observer ray obstructed')
  # Actual existing land, no guessed geometry; retain occupancy of every native cell.
  local={}
  for X in range(x-14,x+15):
   for Z in range(z-13,z+14):
    dx,dz=X-x,Z-z
    if (dx/14)**2+(dz/13)**2>1 or (X,Z) not in T:continue
    H=T[X,Z]
    for Y in range(max(y-10,H-5),H+1):
     p=(X,Y,Z);old=w.get(p)
     if old not in ALLOWED:continue
     if p not in base and all((X+i,Y+j,Z+k) in w for i,j,k in ((0,1,0),(1,0,0),(-1,0,0),(0,0,1),(0,0,-1))):continue
     k=material if p in base else target(realm,style,dx,dz,Y,y-1,old)
     if old!=k:local[p]=k
  for p in base:
   if w[p]!=material:local[p]=material
  need(not delta.keys()&local.keys(),'late bed material overlap')
  delta.update(local)
  excluded=allbeds|{(p[0],y,p[2]) for p in base}
  # Split retreat by lateral side of observer-to-bed line, retain native ordinary step graph.
  vx,vz=obs[2]-z,x-obs[0]
  routes=[]
  for s in (-1,1):
   prev,dd=walk(wc,g,obs,exclude=excluded|set(p for r in routes for p in r[1:]))
   choices=[p for p,n in dd.items() if 12<=n<=35 and ((p[0]-obs[0])*vx+(p[2]-obs[2])*vz)*s>=16 and hypot(p[0]-x,p[2]-z)>=12]
   need(bool(choices),'no independent late dry retreat '+species)
   end=min(choices,key=lambda p:(dd[p],p));routes.append(reconstruct(prev,end))
  reviews.append(dict(family=family,species=species,level=level,bed=bed,observer=obs,bedSupport=material,bedRadius=radius,bedClearance=4,anchorToBed=d[bed],anchorToObserver=d[obs],retreatA=routes[0],retreatB=routes[1],rayDistance=round(dist(eye,tar),3),recolored=len(local)))
 new=w|delta;need(w.keys()==new.keys(),'unexpected occupancy change')
 need(stance_graph(collision(new))==g,'native stance field changed')
 return delta,reviews
def export(parent,catalog,out,codec,*,groups=GROUPS,designer=design,parent_pin=PARENT,receipt_key="threeRealmLateHuntTerraces",readme=b"OFF late hunt terrace material study.\n"):
 need(dig(parent.read_bytes())==parent_pin and dig(catalog.read_bytes())==CAT,'wrong exact inputs')
 reg={r['id']:r for r in json.loads(catalog.read_text())['registry']};bins={};results={}
 with ZipFile(parent) as a:
  receipt=json.loads(a.read('geometry-receipt.json'))
  for name,(realm,anchor,R,rows) in groups.items():
   w=read_world(a,dict(bounds=bounds(anchor,R)));delta,review=designer(realm,anchor,R,rows,w,reg)
   for (x,y,z),v in delta.items():
    n=region_id(x,z);i=x//16%32+32*(z//16%32);p=(x%16,y,z%16);b=bins.setdefault(n,{}).setdefault(i,{})
    need(p not in b,'overlapping edited cell');b[p]='minecraft:'+v
   for row in review:
    x,y,z=row['bed'];keys=[]
    for cx in range((x-8)//16,(x+8)//16+1):
     for cz in range((z-8)//16,(z+8)//16+1):
      n=f'region/r.{cx//32}.{cz//32}.mca';need(cx%32+32*(cz%32) in records(a.read(n)),'missing native insertion envelope');keys.append((cx,cz))
    row['nativeEnvelopeChunks']=keys
   results[name]={'realm':realm,'anchor':anchor,'bounds':bounds(anchor,R),'beds':review,'recolored':len(delta)}
   print(name,len(delta),file=sys.stderr,flush=True)
  regions={};cr={};cm={};meta={}
  for n,patches in sorted(bins.items()):
   raw=a.read(n);old=records(raw);cand=dict(old);oldcount=0;count=0
   for i,delta in sorted(patches.items()):
    u=decode(n,i,old[i]);need(delta.keys()<=u.keys(),'unoccupied replacement');v=u|delta;count+=len(delta);oldcount+=len(u)
    data=chunk_nbt(*coords(n,i),v,persistent_spruce=True,wetland_plants=True,cook_plants=True,commercial_shelf=True)
    need(parse_chunk(data,*coords(n,i),**OPTS)==v,'changed codec');cand[i]=encode(data)
   native=rebuild(raw,cand);need(records(native)==cand,'native replay mismatch');regions[n]=native
   receipt['regions'][n]['sha256']=dig(native);selected={i:cand[i] for i in patches};part=rebuild(raw,selected);cr[n]=part
   cm[n]={'chunks':len(patches),'dry_blocks':oldcount,'sha256':dig(part)}
   meta[n]={'oldRegion':dig(raw),'changedPackets':sorted(patches),'oldVoxels':oldcount,'recolored':count}
  review={'groups':results,'regions':meta,'source':parent_pin,'newBeds':sum(len(v['beds']) for v in results.values()),'newColumns':0,'newBlocks':0,'installed':False,'visualApproval':False}
  receipt['composition'][receipt_key]=review
  with ZipFile(out,'x') as z:
   for n in sorted(receipt['regions']):zip_item(z,n,regions[n] if n in regions else a.read(n))
   zip_item(z,'geometry-receipt.json',json.dumps(receipt,sort_keys=True).encode()+b'\n');zip_item(z,'README.txt',readme)
  rr={'schema':'origins.world-zero.offline-anvil-receipt.v1','terrain_chunks':sum(v['chunks'] for v in cm.values()),'dry_blocks':sum(v['dry_blocks'] for v in cm.values()),'regions':cm}
  with ZipFile(codec,'x') as z:
   for n in sorted(cr):zip_item(z,n,cr[n])
   zip_item(z,'geometry-receipt.json',json.dumps(rr,sort_keys=True).encode()+b'\n');zip_item(z,'README.txt',b'OFF changed late material fixture.\n')
 return {'candidate':dig(out.read_bytes()),'codec':dig(codec.read_bytes()),**review}
if __name__=='__main__':
 p=ArgumentParser(description=__doc__)
 for n in ('parent','catalog','out','codec'):p.add_argument(n,type=Path)
 print(json.dumps(export(**vars(p.parse_args())),sort_keys=True,indent=2))
