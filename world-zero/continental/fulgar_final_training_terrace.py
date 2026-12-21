"""Zapdos mid L5 abandoned storm training terrace, exact late-map predecessor. OFF."""
from argparse import ArgumentParser
from collections import Counter,deque
from gzip import decompress
from hashlib import sha256
from math import sin,cos,exp,dist
from pathlib import Path
from zipfile import ZipFile
import json,sys
ROOT=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(ROOT/p) for p in ('','continental','qa','platform','moltres','wildlife')]
from sparse_world import parse_masks
from dove_gully_native_join import stance_graph,walk,reconstruct
from galespine_lee_spall import records,payload,first_hit
from offline_anvil import chunk_nbt,parse_chunk
from stormlee_rainweir import rebuild,encode,zip_item
PARENT='9b3f74f904ce5b8b214d896c21bc734259c7708675cc3c64fc84d76878723abc'
CANDIDATE='264547f886991524bc74709b55372c2c9decde4daca1deaf92c3b19b5c10ff9d'
CODEC='9d727b4a1304d185d101b40af4d778fcf60f89e4a4ff884e0bf774ee45772b67'
SOURCE='276f2646aed6c031a6662b0cea0ce8ceb6c5b227002cd3b5d8858a33c5fdb9b6'
MASK='6b1c4fc1ea08f957619ded766040073577c012febd0fca04af5c1bf21ea71658'
CAT='4c547803542a6755e661988d5627c7a778b4af85e32e0339c338b653432484b2'
REGION='region/r.3.1.mca';OPTS=dict(persistent_spruce=True,wetland_plants=True,cook_plants=True,extra_dry={'moss_block'})
ROAD=(2002,79,861);WEST=(2004,80,941);EAST=(2008,78,942)
BED=(2005,81,966);STAND=(2005,81,958)
ARON=(1743,71,806);BRACKEN=(2334,95,811)
D6=((1,0,0),(-1,0,0),(0,1,0),(0,-1,0),(0,0,1),(0,0,-1))
D8=((1,0),(-1,0),(0,1),(0,-1),(1,1),(1,-1),(-1,1),(-1,-1))
PROFILE=((942,2002,2007),(944,1999,2011),(947,1995,2016),(951,1990,2020),(955,1987,2023),
         (960,1985,2025),(968,1984,2025),(976,1988,2023),(981,1994,2018),(985,2000,2011))
def need(ok,msg):
 if not ok:raise ValueError(msg)
def dig(b):return sha256(b).hexdigest()
def coords(i):return 96+i%32,32+i//32
def decode(i,p):return parse_chunk(payload(p),*coords(i),**OPTS)
def read(parent):
 need(dig(parent.read_bytes())==PARENT,'wrong exact physical late-map parent')
 w={}
 with ZipFile(parent) as a:
  for n in ('region/r.3.1.mca','region/r.4.1.mca'):
   raw=a.read(n)
   if n==REGION:need(dig(raw)==SOURCE,'wrong exact training margin region')
   rx,rz=map(int,n[9:-4].split('.'))
   for i,p in records(raw).items():
    cx,cz=rx*32+i%32,rz*32+i//32
    if not 119<=cx<=132 or not 48<=cz<=63:continue
    for (x,y,z),m in parse_chunk(payload(p),cx,cz,**OPTS).items():
     X,Z=cx*16+x,cz*16+z
     if 1900<=X<=2100 and 768<=Z<=1023:w[X,y,Z]=m.removeprefix('minecraft:')
 return w
def collision(w):
 return {p:('tuff' if k in ('moss_block','podzol') else k) for p,k in w.items() if k not in ('fern','short_grass','brown_mushroom')}
def profile(z):
 for (a,l,r),(b,L,R) in zip(PROFILE,PROFILE[1:]):
  if a<=z<=b:
   f=(z-a)/(b-a);return round(l+(L-l)*f),round(r+(R-r)*f)
 raise ValueError(z)
def shape(old,m):
 oldtop={}
 for x,y,z in collision(old):oldtop[x,z]=max(y,oldtop.get((x,z),-255))
 allcols={p[::2] for p in old};edges={x:max(z for X,z in oldtop if X==x) for x in range(1984,2026)}
 foot=set();h={}
 for z in range(PROFILE[0][0],PROFILE[-1][0]+1):
  lo,hi=profile(z)
  for x in range(lo,hi+1):
   if z<=edges[x]:continue # boundary is the actual native south edge, not an older copied shape
   need((x,z) not in allcols,'new terrace intersects old native occupied column')
   need(m.get((x//16,z//16),(0,)*16)[z%16]&(1<<(x%16)),'new terrace outside Zapdos mask')
   foot.add((x,z))
 # A real outer corner buttress closes the diagonal void beside
 # the first old court notch. Never add over an old native column.
 need((2001,942) not in allcols and m.get((2001//16,942//16),(0,)*16)[942%16]&(1<<(2001%16)),'unsafe corner source')
 foot.add((2001,942))
 gates={(x,z) for x,z in foot if 2002<=x<=2010 and z-edges[x]<=4}
 outer={p for p in foot if any((p[0]+dx,p[1]+dz) not in foot and (p[0]+dx,p[1]+dz) not in oldtop for dx,dz in D8)}
 closed={p for p in foot if p not in gates and any((p[0]+dx,p[1]+dz) in oldtop for dx,dz in D8)}
 outer=(outer|closed)-gates;inner=foot-outer
 for x,z in foot:
  d=z-edges[x];y=round(80+1.4*exp(-((x-1990)/9)**2)+.55*sin((z-955)/5)+.4*cos((x-2005)/5))
  if d<=4 and 2002<=x<=2010:
   oldy=oldtop[x,edges[x]]; y=oldy+max(-d+1,min(d-1,80-oldy))
  if 1989<=x<=2013 and 956<=z<=975:y=80
  if 2001<=x<=2010 and 950<=z<=955:y=80
  h[x,z]=y
 # Smooth eastern approach beside the high court terrace; the old
 # east ledge keeps its exact contact while every adjacent new step
 # is at most three blocks lower.
 h[2010,944]=76;h[2010,945]=77;h[2010,946]=78
 # Terrain perimeter is an irregular broad rooted earth berm, not
 # a flat square wall. Its crest is inaccessible by ordinary walking
 # from interior and earlier land; two actual entry notches remain.
 for x,z in outer:
  near=[h[p] for p in inner if max(abs(p[0]-x),abs(p[1]-z))<=1]
  near += [oldtop.get((x+dx,z+dz),-255) for dx,dz in D8]
  h[x,z]=max([round(82.4+1.2*sin((x-2001)/7)+.7*cos((z-966)/9))]+[v+2 for v in near])
 add={};tags={}
 for x,z in sorted(foot):
  H=h[x,z]
  court=1997<=x<=2013 and 958<=z<=974
  hall=1989<=x<=1995 and 959<=z<=970
  path=2002<=x<=2008 and 950<=z<958
  for y in range(max(62,H-13),H+1):
   if (x,z) in outer:
    k='moss_block' if y==H else 'tuff' if y>=H-4 else 'basalt'
    if y==H-2 and sin(x/7+z/9)>.4:k='andesite'
   elif y<H-4:k='basalt'
   elif y<H:k='tuff'
   elif hall:k='spruce_planks' if 1990<=x<=1994 else 'polished_andesite'
   elif court:
    if 2003<=x<=2007 and 964<=z<=968:k='andesite'
    elif x in (1997,2013) or z in (958,974):k='tuff_bricks'
    elif x in (2001,2009) or z in (961,971):k='polished_tuff'
    else:k='polished_andesite' if (x+z)%7!=0 else 'tuff'
   elif path:k='polished_andesite'
   else:k='moss_block' if sin((x-2000)/8+z/10)>.05 else 'tuff'
   add[x,y,z]=k;tags[x,y,z]='rooted natural floodplain berm' if (x,z) in outer else 'dressed old training court floor' if court or hall or path else 'mossy terrain shoulder'
 def put(p,k,t):
  need(p not in old and p[::2] in inner,'training architecture outside actual inner terrace '+str(p))
  add[p]=k;tags[p]=t
 # Genuine open-air abandoned barracks/side rain hall: four stone
 # footings, two long longitudinal beams, gabled timber roof with
 # ridge, off-center broken rear wall and open east practice frontage.
 for x,z in ((1989,959),(1995,959),(1989,964),(1995,964),(1989,969),(1995,969)):
  for y in range(81,85):
   put((x,y,z),'tuff_bricks' if y<=82 else 'dark_oak_planks','stone pier and timber column')
 for z in range(959,970):
  for x in (1989,1995):put((x,85,z),'stripped_spruce_log','long roof tie beam')
 for z in range(958,971):
  for x in range(1988,1997):
   if (x,z) not in inner:continue
   y=86+(3-abs(x-1992))//2
   put((x,y,z),'dark_oak_planks' if z in (958,970) or x in (1988,1996) else 'spruce_planks','pitched rain shelter roof')
   if y==87:put((x,86,z),'spruce_planks','continuous ridge tie')
   if z in (959,964,969) and x in (1989,1990,1994,1995):
    put((x,y-1,z),'stripped_spruce_log','visible stepped rafter')
 for z in range(960,969):
  if z not in (963,966):
   for y in (81,82):put((1989,y,z),'tuff_bricks','broken west rain screen')
 # Actual paired benches and stone practice bases beside the open ring,
 # arranged in a purposeful line instead of arbitrary standing posts.
 for z in (960,963,966,969):
  for x in (1990,1991):put((x,81,z),'spruce_planks','sheltered storage bench')
 for x in range(1998,2013):
  if x not in (2003,2004,2005,2006,2007):
   put((x,81,975),'tuff_bricks','low broken rear retaining wall')
 # Broad entrance arch: dressed stone piers braced by a continuous
 # timber lintel and copper weather edge, open central path underneath.
 for x in (2001,2010):
  for z in (951,952):
   for y in range(81,85):
    put((x,y,z),'polished_tuff' if y in (81,84) else 'tuff_bricks','paired training entrance stone pier')
 for x in range(2001,2011):
  put((x,85,951),'dark_oak_planks','rooted entrance lintel')
  if x in (2001,2010):put((x,85,952),'copper_block','weathered entrance cap')
 # Ensure exact terrain roots for every architecture block, not merely
 # standable graph. Each roof section stays physically supported.
 roots={p for p in add if any(tuple(a+b for a,b in zip(p,d)) in old for d in D6)}
 seen=set(roots);q=deque(roots)
 while q:
  p=q.popleft()
  for d in D6:
   t=tuple(a+b for a,b in zip(p,d))
   if t in add and t not in seen:seen.add(t);q.append(t)
 need(seen==add.keys() and roots,'ungrounded terrain or shelter '+str(sorted(add.keys()-seen)[:20]))
 return add,h,outer,len(roots),dict(Counter(tags.values()))
def check(old,add,h,outer):
 new=old|add;o=collision(old);n=collision(new);g0=stance_graph(o);g=stance_graph(n);foot=set(h)
 for origin in (ROAD,WEST,EAST):
  _,before=walk(o,g0,origin);_,after=walk(n,g,origin)
  need(all(after.get(p)==v for p,v in before.items()),'old route changed from '+str(origin)+' '+str([(p,v,after.get(p)) for p,v in before.items() if after.get(p)!=v][:8]))
  need(all(p[::2] in foot for p in after.keys()-before.keys()),'new terrace connects old disconnected terrain')
 _,d=walk(n,g,ROAD);_,b=walk(o,g0,ROAD)
 need(BED in d and STAND in d and 90<=d[BED]<=170,'L5 practice site not in measured midpoint range')
 for x in range(BED[0]-1,BED[0]+2):
  for z in range(BED[2]-1,BED[2]+2):
   need(new.get((x,BED[1]-1,z))=='andesite' and all((x,BED[1]+i,z) not in new for i in range(3)) and (x,BED[1],z) in d,'Machop clear practice bed changed')
 eye=(STAND[0]+.5,STAND[1]+1.62,STAND[2]+.5);target=(BED[0]+.5,BED[1]+.4,BED[2]+.5)
 need(6<=dist(eye,target)<=10 and first_hit(new,eye,target) is None,'practice court sightline blocked')
 _,db=walk(n,g,BED);need(STAND in db,'court observer disconnected')
 p,j=walk(n,g,STAND,exclude={BED});a=reconstruct(p,WEST)
 p,j=walk(n,g,STAND,exclude={BED}|set(a[1:]));need(EAST in j,'distinct east retreat missing');bp=reconstruct(p,EAST)
 need(set(a[1:]).isdisjoint(bp[1:]),'regional retreats merge')
 need(all((x,h[x,z]+1,z) not in d for x,z in outer),'reachable outer berm')
 hazards=[];checked=0
 for x,y,z in d:
  if (x,z) not in foot:continue
  for dx,dz in D8:
   X,Z=x+dx,z+dz;checked+=1
   if any((X,y+i,Z) in n for i in (0,1)):continue
   if not any((X,H-1,Z) in n for H in range(y-3,y+1)):hazards.append(((x,y,z),(X,Z)))
 need(not hazards,'accessible unsupported drop '+str(hazards[:12]))
 return {'oldReachableStances':len(b),'newReachableColumns':len({p[::2] for p in d if p[::2] in foot}),'roadToBed':d[BED],'roadToObserver':d[STAND],
         'bedToObserver':db[STAND],'westRetreat':len(a)-1,'eastRetreat':len(bp)-1,'bed':BED,'observer':STAND,'oldWestTie':WEST,'oldEastTie':EAST,
         'species':'F046 Machop L5 review only','rayDistance':round(dist(eye,target),3),'outerBermColumns':len(outer),'outerRimReachable':False,
         'newReachableEdgeChecks':checked,'unsupportedDropOverThree':len(hazards),'oldDistancesAllThreeOriginsExact':True}
def export(parent,mask,catalog,out,codec):
 need(dig(mask.read_bytes())==MASK and dig(catalog.read_bytes())==CAT,'wrong exact mask/catalog')
 reg={r['id']:r for r in json.loads(catalog.read_text())['registry']};need(reg['F046']['species']=='Machop' and 'Zapdos' in reg['F046']['realms'],'wrong signed Machop species')
 old=read(parent);m=parse_masks(json.loads(decompress(mask.read_bytes())))['zapdos'];add,h,outer,roots,families=shape(old,m);review=check(old,add,h,outer)
 with ZipFile(parent) as base:
  raw=base.read(REGION);prior=records(raw);bins={}
  for (x,y,z),k in add.items():bins.setdefault((x//16)%32+32*((z//16)%32),{})[x%16,y,z%16]='minecraft:'+k
  cand=dict(prior)
  for i,delta in sorted(bins.items()):
   p=decode(i,prior[i]) if i in prior else {};need(not p.keys()&delta.keys(),'prior native block replaced')
   data=chunk_nbt(*coords(i),p|delta,persistent_spruce=True,wetland_plants=True,cook_plants=True)
   need(parse_chunk(data,*coords(i),**OPTS)==p|delta,'native packet replay drift')
   cand[i]=encode(data)
  native=rebuild(raw,cand);need(records(native)==cand,'native record changed')
  rec=json.loads(base.read('geometry-receipt.json'));row=rec['regions'][REGION];net=len(cand)-len(prior)
  row['dry_blocks']+=len(add);row['chunks']+=net;row['sha256']=dig(native);rec['dry_blocks']+=len(add);rec['terrain_chunks']+=net
  review.update({'source':PARENT,'region':REGION,'newNativeColumns':len(h),'addedNativeBlocks':len(add),'rootContacts':roots,'authoredFamilies':families,'changedPackets':sorted(bins),'newPackets':net,'installed':False,'nativeClient':False,'visualApproval':False})
  rec['composition']['fulgarFinalTrainingTerrace']=review
  with ZipFile(out,'x') as z:
   for n in sorted(rec['regions']):zip_item(z,n,native if n==REGION else base.read(n))
   zip_item(z,'geometry-receipt.json',json.dumps(rec,sort_keys=True).encode()+b'\n');zip_item(z,'README.txt',b'OFF Fulgar final Machop L5 training terrace.\n')
  packets={i:cand[i] for i in bins};blob=rebuild(raw,packets);num=sum(len(decode(i,p)) for i,p in packets.items())
  rr={'schema':'origins.world-zero.offline-anvil-receipt.v1','terrain_chunks':len(bins),'dry_blocks':num,'regions':{REGION:{'chunks':len(bins),'dry_blocks':num,'sha256':dig(blob)}}}
  with ZipFile(codec,'x') as z:
   zip_item(z,REGION,blob);zip_item(z,'geometry-receipt.json',json.dumps(rr,sort_keys=True).encode()+b'\n');zip_item(z,'README.txt',b'OFF changed native packet fixture.\n')
 return {'candidate':dig(out.read_bytes()),'codec':dig(codec.read_bytes()),**review}
if __name__=='__main__':
 p=ArgumentParser(description=__doc__)
 for n in ('parent','mask','catalog','out','codec'):p.add_argument(n,type=Path)
 print(json.dumps(export(**vars(p.parse_args())),sort_keys=True,indent=2))
