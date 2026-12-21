"""Hand-authored three mid-progression landforms: quiet grove, meadow and volcanic wash. OFF."""
from argparse import ArgumentParser
from collections import Counter,deque,defaultdict
from gzip import decompress
from hashlib import sha256
from math import exp,sin,cos,dist,hypot
from pathlib import Path
from zipfile import ZipFile
import json,sys
ROOT=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(ROOT/p) for p in ('','continental','qa','platform','moltres','wildlife','articuno')]
from offline_anvil import chunk_nbt,parse_chunk
from galespine_lee_spall import records,payload,first_hit
from stormlee_rainweir import rebuild,encode,zip_item
from dove_gully_native_join import stance_graph,walk,reconstruct
from sparse_world import parse_masks
from three_realm_starter_hunt_acreage import dig,need,collision,topmap,profile,D6,D8
PARENT='ac0923d79a4c1f5af1019da5c9eaa17c25b360495bae960803ae9f9122048787'
MASK='6b1c4fc1ea08f957619ded766040073577c012febd0fca04af5c1bf21ea71658'
CAT='4c547803542a6755e661988d5627c7a778b4af85e32e0339c338b653432484b2'
OPTS=dict(persistent_spruce=True,wetland_plants=True,cook_plants=True,commercial_shelf=True,extra_dry={'moss_block'})
# Direction frame: u outward, v lateral. Three actual existing dry
# gate lanes and old anchor, separate surveyed local geometry.
SITES={
'articuno':dict(name='Hangingwater Rimewood',oldWorld=(-1675,102,-1635),tieWorld=(-1671,98,-1561),direction=(0,1),bounds=(-1805,-1545,-1680,-1450),
 profile=((-31,12,41),(-25,6,63),(-16,2,75),(-8,1,79),(0,1,82),(10,3,78),(20,7,65),(30,16,51)),
 beds=(('F007','Abra',4,20,-13,'tuff_bricks','ruin'),('F029','Togepi',4,36,16,'snow_block','grove'),('F023','Snom',5,60,-12,'packed_ice','ice'),('F019','Rufflet',6,57,16,'andesite','perch')),
 trees=((14,-25,3),(28,-24,2),(32,22,1),(45,23,3),(58,-22,1),(65,5,2),(72,-5,3),(21,12,2))),
'zapdos':dict(name='Gale Reed Commons',corners=((0,-2),),oldWorld=(2002,79,861),tieWorld=(1959,92,927),direction=(0,1),bounds=(1820,2100,805,1022),
 profile=((-29,16,43),(-23,6,61),(-16,2,73),(-7,1,77),(0,1,80),(9,2,78),(19,8,69),(29,16,49),(33,23,39)),
 beds=(('F035','Budew',4,20,-12,'moss_block','glade'),('F049','Oddish',4,37,16,'moss_block','grove'),('F048','Mareep',5,59,-12,'andesite','meadow'),('F051','Riolu',6,58,15,'tuff_bricks','rock')),
 trees=((15,-24,2),(28,-24,3),(32,25,1),(46,24,3),(57,-23,2),(69,2,1),(73,-5,3),(20,11,2))),
'moltres':dict(name='Blackglass Cinderwood',oldWorld=(-2004,77,1609),tieWorld=(-2031,75,1648),direction=(1,0),bounds=(-2130,-1910,1550,1750),
 profile=((-30,13,42),(-23,6,63),(-15,2,73),(-6,1,77),(0,1,79),(10,2,76),(20,7,64),(30,16,51)),
 beds=(('F070','Ekans',4,24,-14,'blackstone','den'),('F067','Cyndaquil',5,36,16,'terracotta','glade'),('F077','Nacli',5,60,-12,'calcite','mineral'),('F073','Growlithe',6,58,15,'andesite','perch')),
 trees=((13,-24,4),(27,-24,5),(30,23,4),(46,24,5),(58,-23,4),(69,3,5),(21,10,4))),
}
def natural_height(realm,x,z,tie):
 base=tie[1]-1;u=x;v=z
 if realm=='articuno':return round(base+6.2*exp(-((u-55)/18)**2-((v+19)/14)**2)+4.0*exp(-((u-25)/16)**2-((v-18)/11)**2)-2.1*exp(-((v-(.20*u-6))/7)**2)+.8*sin(u/12))
 if realm=='zapdos':return round(base+5.3*exp(-((u-56)/17)**2-((v+18)/13)**2)-2.5*exp(-((v-(.26*u-7))/7)**2)+4.3*exp(-((u-18)/12)**2-((v-14)/11)**2))
 return round(base+6.5*exp(-((u-55)/17)**2-((v+15)/13)**2)-2.3*exp(-((v-(.17*u-7))/6)**2)+4.0*exp(-((u-22)/13)**2-((v-17)/11)**2))
def soil(realm,x,z,y,H,outer,site):
 u=x;v=z;d=H-y
 if realm=='articuno':
  if d>8:return 'stone'
  if d in (6,7):return 'andesite'
  if d in (3,4):return 'packed_ice' if abs(v-.20*u+6)<8 else 'tuff'
  if d>0:return 'tuff' if d>1 else 'andesite'
  if abs(v-.20*u+6)<2:return 'packed_ice'
  if abs(v-.20*u+6)<4:return 'andesite'
  return 'snow_block' if exp(-((u-28)/26)**2-((v-17)/17)**2)>.42 or sin(u/18-v/14)>.7 else 'andesite' if outer else 'tuff'
 if realm=='zapdos':
  if d>8:return 'basalt'
  if d in (5,6):return 'tuff' if abs(v-.26*u+7)<8 else 'andesite'
  if d==3:return 'clay' if abs(v-.26*u+7)<6 else 'tuff'
  if d>0:return 'tuff'
  if abs(v-.26*u+7)<1.7:return 'clay'
  if abs(v-.26*u+7)<4:return 'tuff'
  return 'moss_block' if exp(-((u-25)/28)**2-((v-15)/21)**2)>.4 or exp(-((u-53)/21)**2-((v+13)/17)**2)>.4 else 'andesite' if outer else 'tuff'
 if d>8:return 'basalt'
 if d in (5,6):return 'terracotta' if sin(u/15+v/13)>.1 else 'blackstone'
 if d in (2,3):return 'smooth_basalt' if abs(v-.17*u+7)<7 else 'blackstone'
 if d>0:return 'tuff' if d==1 else 'basalt'
 if abs(v-.17*u+7)<2:return 'terracotta'
 if abs(v-.17*u+7)<4:return 'smooth_basalt'
 return 'blackstone' if outer or exp(-((u-57)/19)**2-((v+18)/15)**2)>.5 else 'andesite' if sin(u/17-v/24)>.15 else 'tuff'
def design(realm,site,old,mask,registry):
 T=topmap(collision(old));oldcols={p[::2] for p in old}
 origin=site['old'];tie=site['tie'];ox,oy,oz=tie
 rows=site['profile'];foot=set()
 for z in range(rows[0][0],rows[-1][0]+1):
  lo,hi=profile(rows,z)
  for x in range(lo,hi+1):
   if (x,z) in oldcols:continue
   need(mask.get((x//16,z//16),(0,)*16)[z%16]&(1<<(x%16)),'outside signed reserve '+realm+str((x,z)))
   foot.add((x,z))
 for corner in site.get('corners',()):
  x,z=corner;need(corner not in oldcols and mask.get((x//16,z//16),(0,)*16)[z%16]&(1<<(x%16)),'gate corner not valid new reserve');foot.add(corner)
 # Three real straight old edge lanes are the only accessible new
 # contacts. Closed native edges become contiguous natural high berm.
 gates={(x,z) for x in range(ox+1,ox+5) for z in (oz-1,oz,oz+1)}
 need(gates<=foot,'profile omits actual broad native contact '+realm+str(gates-foot))
 need(all(T.get((ox,z))==oy-1 for z in (oz-1,oz,oz+1)),'old gate levels drift')
 outer={p for p in foot if any((p[0]+dx,p[1]+dz) not in foot and (p[0]+dx,p[1]+dz) not in T for dx,dz in D8)}
 closed={p for p in foot if any((p[0]+dx,p[1]+dz) in T for dx,dz in D8)}
 outer=(outer|closed)-gates;inner=foot-outer
 height_fn=site.get('heightFunction',natural_height);soil_fn=site.get('soilFunction',soil)
 H={p:height_fn(realm,*p,tie) for p in foot}
 # Dry graded entrance and coherent shaped bed clearings.
 flat={p:oy-1 for p in gates};beds=[]
 for id,name,lv,x,z,k,feature in site['beds']:
  c=registry[id];need(c['species']==name and realm.title() in c['realms'],'canonical eligible species changed')
  y=H[x,z];bed=(x,y+1,z);obs=(x-8,y+1,z)
  clear={(X,Z) for X in range(x-2,x+3) for Z in range(z-2,z+3)}|{(X,Z) for X in range(x-9,x+1) for Z in range(z-2,z+3)}
  need(clear<=inner,'bed/observer clear corridor outside inner land '+realm+name+str(sorted(clear-inner)[:8]))
  need(not flat.keys()&clear,'flat hunt corridors overlap')
  flat.update({p:y for p in clear})
  beds.append((id,name,lv,bed,obs,k,clear,feature))
 # Smooth ordinary dry steps near designed bed/entrance corridors.
 for p in inner:
  for q,Y in flat.items():
   d=abs(p[0]-q[0])+abs(p[1]-q[1])
   if d<=4:H[p]=max(Y-d,min(Y+d,H[p]))
 H.update(flat)
 for x,z in outer:
  near=[H[p] for p in inner if max(abs(p[0]-x),abs(p[1]-z))<=1]
  near += [T.get((x+dx,z+dz),-255) for dx,dz in D8]
  raise_by=3+round(2.8*exp(-((x-56)/17)**2-((z+18)/11)**2)+2.5*exp(-((x-38)/12)**2-((z-24)/9)**2))
  H[x,z]=max([H[x,z]+raise_by]+[v+raise_by for v in near])
 add={};tags={}
 for x,z in sorted(foot):
  h=H[x,z]
  near=[H[X,Z] for X,Z in ((x+dx,z+dz) for dx,dz in D8) if (X,Z) in inner]
  near += [T[X,Z] for X,Z in ((x+dx,z+dz) for dx,dz in D8) if (X,Z) in T]
  root_floor=min([h-16]+[v-12 for v in near])
  for y in range(root_floor,h+1):
   k=soil_fn(realm,x,z,y,h,(x,z) in outer,site)
   if y==h:
    for id,n,lv,bed,obs,m,clear,feature in beds:
     if abs(x-bed[0])<=2 and abs(z-bed[2])<=2:k=m
   add[x,y,z]=k;tags[x,y,z]='closed natural erosion rim' if (x,z) in outer else 'continuous ecological hunt terrace'
 allclear=set().union(*(b[-2] for b in beds))
 def put(p,k,t):
  if t.startswith(('rooted mineral face','weathered den root','low sheltered glade stones','wind-exposed perch shoulder')) and any((p[0]+dx,p[2]+dz) in outer for dx,dz in D8):return
  need(p not in old and p[::2] in foot and p[::2] not in allclear,'feature outside its authored terrain or intersects bed/observer '+realm+str(p))
  add[p]=k;tags[p]=t
 # Purposeful ecology: four different terrain features are backed by
 # whole contiguous natural terrain, not four unrelated micro islands.
 for j,(id,n,lv,bed,obs,m,clear,feature) in enumerate(beds):
  x,y,z=bed
  # Asymmetric rooted stone outwash behind Geodude and Rattata.
  if feature in ('rock','den','ice','ruin','mineral'):
   for dx,dz,height in ((3,-2,1),(4,-2,2),(5,-2,3),(5,-1,3),(6,-1,2),(5,0,2),(4,1,1),(5,1,2),(6,1,2),(6,2,1)):
    X,Z=x+dx,z+dz
    if (X,Z) not in inner or (X,Z) in allclear:continue
    height=min(height,min(H.get((X+dx0,Z+dz0),H[X,Z]-3) for dx0,dz0 in D8)+3-H[X,Z])
    if height<1:continue
    for yy in range(H[X,Z]+1,H[X,Z]+height+1):
     k='packed_ice' if feature=='ice' else 'calcite' if feature=='mineral' else 'tuff_bricks' if feature=='ruin' else 'andesite' if realm=='articuno' else 'tuff' if realm=='zapdos' else 'blackstone'
     if yy==H[X,Z]+height:k='blue_ice' if feature=='ice' else 'polished_tuff' if feature=='ruin' else 'calcite' if feature=='mineral' or realm=='articuno' else 'moss_block' if realm=='zapdos' else 'blackstone'
     put((X,yy,Z),k,'rooted mineral face for '+n)
  if feature=='den':
   # An exposed bent root/trunk behind the Rattata bank, dry,
   # no enclosed tunnel or forced narrow retreat.
   for dx,dz,dy in ((3,2,1),(4,2,1),(5,2,1),(5,2,2),(6,2,2)):
    X,Z=x+dx,z+dz
    if (X,Z) in inner and (X,Z) not in allclear:
     for yy in range(H[X,Z]+1,H[X,Z]+dy+1):put((X,yy,Z),'spruce_log','weathered den root')
  if feature in ('glade','grove','meadow','ruin'):
   for dx,dz in ((3,-3),(2,4),(4,3)):
    X,Z=x+dx,z+dz
    if (X,Z) in inner and (X,Z) not in allclear:
     put((X,H[X,Z]+1,Z),'calcite' if realm=='articuno' else 'moss_block' if realm=='zapdos' else 'tuff','low sheltered glade stones')
  if feature in ('perch','shelf','meadow','ice'):
   for dx,dz,dh in ((3,-3,1),(4,-3,2),(5,-3,2),(6,-3,1)):
    X,Z=x+dx,z+dz
    if (X,Z) in inner and (X,Z) not in allclear:
     for yy in range(H[X,Z]+1,H[X,Z]+dh+1):put((X,yy,Z),'packed_ice' if realm=='articuno' else 'tuff' if realm=='zapdos' else 'andesite','wind-exposed perch shoulder')
 # Hand-sited asymmetrical conifer groups / volcanic scrub. Distinct
 # sizes and lean; no random vertical pole forest.
 for x,z,variant in site['trees']:
  if (x,z) not in foot or (x,z) in allclear:continue
  h=H[x,z]
  if variant<=3:
   height={1:8,2:6,3:10}[variant]
   for i in range(1,height+1):
    xx=x+(1 if i>=4 else 0)+(1 if i>=7 else 0)
    if (xx,z) in foot and (xx,z) not in allclear:
     put((xx,h+i,z),'spruce_log','hand-sited bent trunk')
     if i in (4,7) and (xx-1,z) in foot:put((xx-1,h+i,z),'spruce_log','hand-sited bent trunk joint')
   for i,(dx,dz) in enumerate(((-1,0),(1,-1),(2,0))):
    X,Z=x+dx,z+dz
    if (X,Z) in foot and (X,Z) not in allclear:put((X,h+height-2+i//2,Z),'spruce_log','wind-swept branch')
   for yy,rx,rz,cx,cz in ((h+height-4,3,2,x+1,z),(h+height-3,3,2,x+1,z+1),(h+height-2,2,3,x+2,z),(h+height-1,2,2,x+2,z),(h+height,2,1,x+2,z-1),(h+height+1,1,1,x+2,z)):
    for dx in range(-rx,rx+1):
     for dz in range(-rz,rz+1):
      X,Z=cx+dx,cz+dz
      if abs(dx)+abs(dz)>rx+rz-1 or (X,Z) not in foot or (X,Z) in allclear:continue
      p=X,yy,Z
      if add.get(p)!='spruce_log':put(p,'spruce_leaves','asymmetric rooted wind crown')
  else:
   for i in range(1,4 if variant==4 else 3):
    put((x,h+i,z),'spruce_log','dry emberthorn scrub trunk')
   for dx,dz in ((1,0),(0,1)):
    X,Z=x+dx,z+dz
    if (X,Z) in foot and (X,Z) not in allclear:
     put((X,h+2,Z),'spruce_log','crooked dry branch')
     if variant==5:put((X,h+3,Z),'spruce_leaves','sparse ash-sheltered leaf')
 # Native non-solid decorative vegetation only in sheltered
 # coherent patches, no gathering registration or bed/eye overlap.
 if realm in ('articuno','zapdos'):
  for X,Z in sorted(inner):
   if (X,Z) in allclear:continue
   if not (exp(-((X-25)/9)**2-((Z-17)/7)**2)>.45 or exp(-((X-54)/9)**2-((Z+16)/7)**2)>.52):continue
   if (X+2*Z)%5 not in (0,1):continue
   p=X,H[X,Z]+1,Z
   if p not in add:put(p,'fern' if realm=='articuno' or Z%2 else 'short_grass','sheltered native plant patch')
 oldc=collision(old);new=old|add;newc=collision(new)
 # Every emitted block must face-connect to old actual terrain.
 roots={p for p in add if any(tuple(a+b for a,b in zip(p,d)) in old for d in D6)}
 seen=set(roots);q=deque(roots)
 while q:
  p=q.popleft()
  for d in D6:
   t=tuple(a+b for a,b in zip(p,d))
   if t in add and t not in seen:seen.add(t);q.append(t)
 need(seen==add.keys() and roots,'ungrounded hunt cluster '+realm+str(sorted(add.keys()-seen)[:30]))
 g0,g1=stance_graph(oldc),stance_graph(newc)
 # Equal actual old topology from old survey bed and all three old
 # gate lanes. No earlier disconnected terrain becomes connected.
 before={}
 for f in (origin,(ox,oy,oz-1),tie,(ox,oy,oz+1)):
  _,a=walk(oldc,g0,f);_,b=walk(newc,g1,f)
  need(f in a and all(b.get(p)==v for p,v in a.items()),'old route shortened/blocked '+realm+str(f)+str([(p,v,b.get(p)) for p,v in a.items() if b.get(p)!=v][:10]))
  need(all(p[::2] in foot for p in b.keys()-a.keys()),'new cluster connects unrelated old terrain '+realm)
  before[f]=a
 prev,d=walk(newc,g1,tie)
 bad=sorted([(d[x,H[x,z]+1,z],(x,H[x,z]+1,z)) for x,z in outer if (x,H[x,z]+1,z) in d]);need(not bad,'outer erosion rim standable '+realm+str(bad[:5])+' path '+str(reconstruct(prev,bad[0][1])[-12:] if bad else []))
 # Exact free-edge safety on every new reachable stance, including
 # diagonal probes. Ordinary walking cannot enter unsupported fall.
 hazards=[];checked=0
 for x,y,z in d:
  if (x,z) not in foot:continue
  for dx,dz in D8:
   X,Z=x+dx,z+dz;checked+=1
   if any((X,y+i,Z) in newc for i in (0,1)):continue
   if not any((X,h-1,Z) in newc for h in range(y-3,y+1)):hazards.append(((x,y,z),(X,Z)))
 need(not hazards,'new unsupported fall '+realm+str(hazards[:16]))
 review=[];reserved_retreats=set()
 for id,n,lv,bed,obs,k,clear,feature in beds:
  x,y,z=bed
  need(bed in d and obs in d,'bed/observer unreachable '+realm+n)
  for X in range(x-2,x+3):
   for Z in range(z-2,z+3):
    need(new.get((X,y-1,Z))==k and all((X,y+i,Z) not in new for i in range(4)),'bed support/clearance changed '+realm+n)
  eye=(obs[0]+.5,obs[1]+1.62,obs[2]+.5);tar=(x+.5,y+.4,z+.5)
  need(first_hit(new,eye,tar) is None,'bed sightline blocked '+realm+n)
  # Find two independent safe outward routes from the observer.
  excluded={b[3] for b in beds}|{(X,y,Z) for X in range(x-2,x+3) for Z in range(z-2,z+3)}|reserved_retreats
  if site.get('independentRetreats'):excluded|={b[4] for b in beds if b[4]!=obs};excluded.discard(obs)
  p,a=walk(newc,g1,obs,exclude=excluded)
  choices=sorted((p0 for p0,v in a.items() if 12<=v<=32 and p0[::2] in inner and p0[2]<=z-4 and hypot(p0[0]-x,p0[2]-z)>=13),key=lambda p0:(a[p0],p0))
  need(bool(choices),'no first dry retreat '+realm+n);aa=reconstruct(p,choices[0])
  p,b=walk(newc,g1,obs,exclude=excluded|set(aa[1:]))
  choices=sorted((p0 for p0,v in b.items() if 12<=v<=32 and p0[::2] in inner and p0[2]>=z+4 and hypot(p0[0]-x,p0[2]-z)>=13),key=lambda p0:(b[p0],p0))
  need(bool(choices),'no second independent dry retreat '+realm+n);bb=reconstruct(p,choices[0])
  need(set(aa[1:]).isdisjoint(bb[1:]),'retreat paths alias')
  if site.get('independentRetreats'):
   need(not (set(aa)|set(bb))&reserved_retreats,'capacity retreats cross prior slot');reserved_retreats.update(aa);reserved_retreats.update(bb)
  review.append({'family':id,'species':n,'level':lv,'bed':bed,'observer':obs,'bedSupport':k,'bedClearance':4,'rayDistance':round(dist(eye,tar),3),'tieToBed':d[bed],'tieToObserver':d[obs],'retreatA':aa,'retreatB':bb})
 need(all(dist(a['bed'],b['bed'])>=site.get('minBedSpacing',20) for i,a in enumerate(review) for b in review[i+1:]),'species beds too close')
 return add,{'name':site['name'],'oldAnchor':origin,'oldTie':tie,'oldOriginToTie':before[origin][tie],'oldLocalStances':len(before[origin]),'oldDistancesFromFourOriginsExact':True,'newNativeColumns':len(foot),'newReachableColumns':len({p[::2] for p in d if p[::2] in foot}),'newNativeBlocks':len(add),'rootContacts':len(roots),'outerBermColumns':len(outer),'actualFreeEdgeChecks':checked,'unsupportedDropsOverThree':0,'beds':review,'authoredFamilies':dict(Counter(tags.values())),'installed':False,'nativeClient':False,'visualApproval':False}

def world_to_local(site,p):
 x,y,z=p;X,Y,Z=site['tieWorld'];dx,dz=site['direction'];vx,vz=dz,-dx
 return (x-X)*dx+(z-Z)*dz,y,(x-X)*vx+(z-Z)*vz
def local_to_world(site,p):
 u,y,v=p;X,Y,Z=site['tieWorld'];dx,dz=site['direction'];vx,vz=dz,-dx
 return X+u*dx+v*vx,y,Z+u*dz+v*vz
def region_id(x,z):return f'region/r.{x//512}.{z//512}.mca'
def coords(n,i):
 rx,rz=map(int,n[9:-4].split('.'));return rx*32+i%32,rz*32+i//32
def decode(n,i,p):return parse_chunk(payload(p),*coords(n,i),**OPTS)
def read_world(base,site):
 xa,xb,za,zb=site['bounds'];w={}
 for rx in range(xa//512,xb//512+1):
  for rz in range(za//512,zb//512+1):
   n=f'region/r.{rx}.{rz}.mca'
   if n not in base.namelist():continue
   for i,p in records(base.read(n)).items():
    cx,cz=coords(n,i)
    if cx*16+15<xa or cx*16>xb or cz*16+15<za or cz*16>zb:continue
    for (x,y,z),k in decode(n,i,p).items():
     X,Z=cx*16+x,cz*16+z
     if xa<=X<=xb and za<=Z<=zb:w[X,y,Z]=k.removeprefix('minecraft:')
 return w
def frame(site,mask,old):
 local={world_to_local(site,p):k for p,k in old.items()}
 localmask={}
 for v in range(site['profile'][0][0],site['profile'][-1][0]+1):
  a,b=profile(site['profile'],v)
  for u in range(a,b+1):
   x,_,z=local_to_world(site,(u,0,v))
   if not mask.get((x//16,z//16),(0,)*16)[z%16]&(1<<(x%16)):continue
   arr=localmask.setdefault((u//16,v//16),[0]*16);arr[v%16]|=1<<(u%16)
 for u,v in site.get('corners',()):
  x,_,z=local_to_world(site,(u,0,v));need(mask.get((x//16,z//16),(0,)*16)[z%16]&(1<<(x%16)),'corner outside signed mask')
  arr=localmask.setdefault((u//16,v//16),[0]*16);arr[v%16]|=1<<(u%16)
 cfg=dict(site);cfg.update({'old':world_to_local(site,site['oldWorld']),'tie':world_to_local(site,site['tieWorld'])})
 return local,localmask,cfg
def to_world_review(site,r):
 r=dict(r)
 for k in ('oldAnchor','oldTie'):r[k]=local_to_world(site,r[k])
 for b in r['beds']:
  for k in ('bed','observer'):b[k]=local_to_world(site,b[k])
  for k in ('retreatA','retreatB'):b[k]=[local_to_world(site,p) for p in b[k]]
 return r
def export(parent,mask,catalog,out,codec,*,sites=SITES,parent_pin=PARENT,receipt_key='threeRealmMidHuntLandforms',readme=b'OFF three realm mid hunt landforms.\n'):
 need(dig(parent.read_bytes())==parent_pin and dig(mask.read_bytes())==MASK and dig(catalog.read_bytes())==CAT,'wrong exact inputs')
 masks=parse_masks(json.loads(decompress(mask.read_bytes())));reg={r['id']:r for r in json.loads(catalog.read_text())['registry']}
 results={};allbins={}
 with ZipFile(parent) as base:
  receipt=json.loads(base.read('geometry-receipt.json'))
  for realm,site in sites.items():
   old=read_world(base,site);local,m,cfg=frame(site,masks[realm],old)
   add,review=design(realm,cfg,local,m,reg);worldadd={local_to_world(site,p):k for p,k in add.items()}
   for (x,y,z),k in worldadd.items():
    n=region_id(x,z);need(n in receipt['regions'],'new acreage outside existing native region inventory '+n)
    i=x//16%32+32*(z//16%32);bins=allbins.setdefault(n,{});p=(x%16,y,z%16)
    need(p not in bins.setdefault(i,{}),'cluster overlap');bins[i][p]='minecraft:'+k
   r=to_world_review(site,review);r['source']=parent_pin;r['direction']=site['direction'];r['worldBounds']=site['bounds']
   results[realm]=r;print(realm,r['newNativeColumns'],r['newReachableColumns'],file=sys.stderr,flush=True)
  regions={};codec_regions={};codec_meta={};regions_proof={}
  for n,bins in sorted(allbins.items()):
   raw=base.read(n);prior=records(raw);cand=dict(prior);oldexact=0
   for i,delta in sorted(bins.items()):
    p=decode(n,i,prior[i]) if i in prior else {};need(not p.keys()&delta.keys(),'old native voxel overwritten')
    oldexact+=len(p);data=chunk_nbt(*coords(n,i),p|delta,persistent_spruce=True,wetland_plants=True,cook_plants=True,commercial_shelf=True)
    need(parse_chunk(data,*coords(n,i),**OPTS)==p|delta,'native codec drift');cand[i]=encode(data)
   native=rebuild(raw,cand);need(records(native)==cand,'native packet replay drift')
   row=receipt['regions'][n];net=len(cand)-len(prior);added=sum(len(v) for v in bins.values())
   row['dry_blocks']+=added;row['chunks']+=net;row['sha256']=dig(native);receipt['dry_blocks']+=added;receipt['terrain_chunks']+=net
   regions[n]=native
   packets={i:cand[i] for i in bins};blob=rebuild(raw,packets);num=sum(len(decode(n,i,p)) for i,p in packets.items())
   codec_regions[n]=blob;codec_meta[n]={'chunks':len(bins),'dry_blocks':num,'sha256':dig(blob)}
   regions_proof[n]={'sourceRegion':dig(raw),'changedPackets':sorted(bins),'newPackets':net,'oldVoxelsInChangedPackets':oldexact,'added':added}
  # Exact native +/-8 envelope coverage for every new physical bed.
  envelopes=0
  for r in results.values():
   for bed in r['beds']:
    x,y,z=bed['bed'];needed=[]
    for cx in range((x-8)//16,(x+8)//16+1):
     for cz in range((z-8)//16,(z+8)//16+1):
      n=f'region/r.{cx//32}.{cz//32}.mca'
      need(n in receipt['regions'],'bed envelope outside region inventory')
      p=records(regions[n] if n in regions else base.read(n));need(cx%32+32*(cz%32) in p,'missing actual native +/-8 envelope chunk '+str(bed['bed'])+str((cx,cz)))
      needed.append((cx,cz));envelopes+=1
    bed['nativeEnvelopeChunks']=needed
  review={'realms':results,'regions':regions_proof,'source':parent_pin,'newBeds':sum(len(v['beds']) for v in results.values()),'nativeEnvelopeChunkOccurrences':envelopes,'installed':False,'visualApproval':False,'nativeClient':False}
  receipt['composition'][receipt_key]=review
  with ZipFile(out,'x') as z:
   for n in sorted(receipt['regions']):zip_item(z,n,regions[n] if n in regions else base.read(n))
   zip_item(z,'geometry-receipt.json',json.dumps(receipt,sort_keys=True).encode()+b'\n');zip_item(z,'README.txt',readme)
  rr={'schema':'origins.world-zero.offline-anvil-receipt.v1','terrain_chunks':sum(v['chunks'] for v in codec_meta.values()),'dry_blocks':sum(v['dry_blocks'] for v in codec_meta.values()),'regions':codec_meta}
  with ZipFile(codec,'x') as z:
   for n in sorted(codec_regions):zip_item(z,n,codec_regions[n])
   zip_item(z,'geometry-receipt.json',json.dumps(rr,sort_keys=True).encode()+b'\n');zip_item(z,'README.txt',b'OFF changed native packet fixture.\n')
 return {'candidate':dig(out.read_bytes()),'codec':dig(codec.read_bytes()),**review}
if __name__=='__main__':
 p=ArgumentParser(description=__doc__)
 for n in ('parent','mask','catalog','out','codec'):p.add_argument(n,type=Path)
 print(json.dumps(export(**vars(p.parse_args())),sort_keys=True,indent=2))
