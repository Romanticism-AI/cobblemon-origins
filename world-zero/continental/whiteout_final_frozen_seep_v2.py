"""Articuno late Vanillite L8 frozen seep on actual high ridge. OFF."""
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
PARENT='02ae1411fbd560395d763241790973cac28e28560cdf3b2e9bd986392c18b979'
CANDIDATE='9b3f74f904ce5b8b214d896c21bc734259c7708675cc3c64fc84d76878723abc'
CODEC='14d7063763f1a149bceff8142a51d1f13b6125fa2a5f33574d17c1cdb965a92e'
SOURCE='bbb5831dd0efe95e9532d71b2adce0e23c2b85b9b7d9669d0ca3b9bed3d0b8af'
MASK='6b1c4fc1ea08f957619ded766040073577c012febd0fca04af5c1bf21ea71658'
CAT='4c547803542a6755e661988d5627c7a778b4af85e32e0339c338b653432484b2'
REGION='region/r.-3.-5.mca';OPTS=dict(persistent_spruce=True,wetland_plants=True,cook_plants=True,extra_dry={'moss_block'})
ROAD=(-1444,142,-2319);NORTH=(-1469,154,-2305);SOUTH=(-1470,153,-2301)
BED=(-1480,151,-2299);STAND=(-1475,152,-2303)
NEEDLEWIND=(-1458,136,-1985);CALCITE=(-1052,150,-2461)
D6=((1,0,0),(-1,0,0),(0,1,0),(0,-1,0),(0,0,1),(0,0,-1))
D8=((1,0),(-1,0),(0,1),(0,-1),(1,1),(1,-1),(-1,1),(-1,-1))
PROFILE=((-2306,-1476),(-2304,-1483),(-2301,-1486),(-2298,-1486),(-2294,-1485),(-2290,-1483),(-2286,-1479))
def need(ok,msg):
 if not ok:raise ValueError(msg)
def dig(b):return sha256(b).hexdigest()
def coords(i):return -96+i%32,-160+i//32
def decode(i,p):return parse_chunk(payload(p),*coords(i),**OPTS)
def read(parent):
 need(dig(parent.read_bytes())==PARENT,'wrong exact late-map parent')
 w={}
 with ZipFile(parent) as a:
  raw=a.read(REGION);need(dig(raw)==SOURCE,'wrong exact glacial ridge region')
  for i,p in records(raw).items():
   cx,cz=coords(i)
   if not -96<=cx<=-83 or not -151<=cz<=-139:continue
   for (x,y,z),m in parse_chunk(payload(p),cx,cz,**OPTS).items():
    X,Z=cx*16+x,cz*16+z
    if -1520<=X<=-1320 and -2410<=Z<=-2220:w[X,y,Z]=m.removeprefix('minecraft:')
 return w
def far(z):
 for (a,l),(b,L) in zip(PROFILE,PROFILE[1:]):
  if a<=z<=b:return round(l+(L-l)*(z-a)/(b-a))
 raise ValueError(z)
def shape(old,m):
 oldtop={}
 for x,y,z in old:oldtop[x,z]=max(y,oldtop.get((x,z),-255))
 g=stance_graph(old);_,before=walk(old,g,ROAD)
 foot=set();edges={};tops={}
 for z in range(PROFILE[0][0],PROFILE[-1][0]+1):
  edge=min(x for x,y,Z in before if Z==z)
  while (edge-1,z) in oldtop:edge-=1
  edges[z]=edge
  for x in range(far(z),edge):
   need((x,z) not in oldtop,'new seep overlaps original column')
   need(m.get((x//16,z//16),(0,)*16)[z%16]&(1<<(x%16)),'new seep outside exact Articuno mask')
   foot.add((x,z))
 # Two contiguous ridge contacts, the other native-facing contacts
 # remain curved cliff. No old disconnected mass is connected.
 gates={(x,z) for x,z in foot if -2305<=z<=-2301 and edges[z]-x<=3}
 outer={p for p in foot if any((p[0]+dx,p[1]+dz) not in foot and (p[0]+dx,p[1]+dz) not in oldtop for dx,dz in D8)}
 closed={p for p in foot if p not in gates and any((p[0]+dx,p[1]+dz) in oldtop for dx,dz in D8)}
 outer=(outer|closed)-gates;inner=foot-outer
 for x,z in foot:
  d=edges[z]-x
  y=round(150.8+.5*cos((z+2299)/4)+.6*sin((x+1476)/5))
  if d<=3 and -2305<=z<=-2301:y=oldtop[edges[z],z]-min(2,d-1)
  if -1481<=x<=-1479 and -2300<=z<=-2298:y=150
  if (x,z)==STAND[::2]:y=151
  if -1478<=x<=-1476 and -2302<=z<=-2299:y=151
  tops[x,z]=y
 # Physically protruding asymmetric frozen tongues, not merely a
 # blue-painted plane. The toe alongside the actual 3x3 bed stays
 # low; the higher ice rib rises farther west and joins mantle.
 tongues={(-1483,-2303):153,(-1483,-2302):155,(-1483,-2301):156,(-1483,-2300):157,
          (-1483,-2299):156,(-1483,-2298):155,(-1483,-2297):153,
          (-1482,-2302):152,(-1482,-2301):153,(-1482,-2300):152,(-1482,-2299):152,
          (-1482,-2298):152,(-1482,-2297):152}
 for p,h in tongues.items():
  if p in inner:tops[p]=h
 # Rounded glacial mantle, higher west icefall crescent, lower
 # southern lip; each at least two blocks above nearby approaches.
 for x,z in outer:
  near=[tops[p] for p in inner if max(abs(p[0]-x),abs(p[1]-z))<=1]
  near += [oldtop.get((x+dx,z+dz),-255) for dx,dz in D8]
  crescent=154.2+2.7*exp(-((z+2299)/5.5)**2)*exp(-((x+1485)/5.5)**2)
  tops[x,z]=max([round(crescent)]+[v+2 for v in near])
 add={};tags={}
 for x,z in sorted(foot):
  h=tops[x,z];channel=(z+2299)-.55*sin((x+1480)/3)
  for y in range(max(135,h-13),h+1):
   if (x,z) in outer:
    if x< -1481 and abs(channel)<3.5 and y>=h-6:k='blue_ice' if abs(channel)<1.5 else 'packed_ice'
    elif y==h:k='snow_block' if sin(x/4+z/7)>.22 else 'calcite'
    elif y==h-2 and abs(channel)<4.5:k='calcite'
    else:k='stone' if y<h-5 or sin((x+1480)/4+(z+2298)/6)<-.25 else 'tuff'
   elif y<h-4:k='stone'
   elif y<h:k='tuff' if y!=h-2 else 'calcite'
   elif -1481<=x<=-1479 and -2300<=z<=-2298:k='packed_ice'
   elif (x,z) in tongues and y>=h-4:k='blue_ice' if x==-1483 else 'packed_ice'
   elif x<=-1481 and abs(channel)<.85:k='blue_ice'
   elif x<=-1479 and abs(channel)<1.5:k='packed_ice'
   elif sin((x+1480)/3+z/7)>.48:k='snow_block'
   else:k='tuff'
   if (x,z) in tongues and y>=tops[x,z]-4:k='blue_ice' if x==-1483 and z in (-2301,-2300,-2299) else 'packed_ice'
   add[x,y,z]=k;tags[x,y,z]='frozen outer cascade mantle' if (x,z) in outer else 'protruding frozen ice tongue' if (x,z) in tongues else 'dry glacial seep bench'
 def put(p,k,t):
  need(p not in old and p[::2] in foot,'native icefall detail outside authored shelf')
  add[p]=k;tags[p]=t
 # Hand-sculpted continuous blue/packed ice descending strata on
 # actual west rock; no real or fake water, floating props or emitter.
 for x,z,lo,hi in ((-1484,-2302,153,156),(-1484,-2301,152,157),(-1484,-2300,151,157),
                    (-1484,-2299,151,157),(-1484,-2298,152,156),(-1483,-2301,153,155),
                    (-1483,-2300,152,156),(-1483,-2299,152,156),(-1483,-2298,153,155)):
  if (x,z) in foot:
   for y in range(lo,hi+1):
    if y<=tops[x,z]:put((x,y,z),'blue_ice' if z in (-2300,-2299) else 'packed_ice','hand-shaped continuous icefall strata')
 for x,z in ((-1482,-2302),(-1482,-2301),(-1482,-2297),(-1481,-2297),(-1480,-2297)):
  if (x,z) in inner:put((x,tops[x,z],z),'calcite','melt-seep gravel lip')
 roots={p for p in add if any(tuple(a+b for a,b in zip(p,d)) in old for d in D6)}
 seen=set(roots);q=deque(roots)
 while q:
  p=q.popleft()
  for d in D6:
   t=tuple(a+b for a,b in zip(p,d))
   if t in add and t not in seen:seen.add(t);q.append(t)
 need(seen==add.keys() and roots,'unrooted glacial seep '+str(sorted(add.keys()-seen)[:15]))
 return add,tops,outer,len(roots),dict(Counter(tags.values()))
def check(old,add,tops,outer):
 new=old|add;g0=stance_graph(old);g=stance_graph(new);foot=set(tops)
 for origin in (ROAD,NORTH,SOUTH):
  _,before=walk(old,g0,origin);_,after=walk(new,g,origin)
  need(all(after.get(p)==v for p,v in before.items()),'old route changed from '+str(origin)+' '+str([(p,v,after.get(p)) for p,v in before.items() if after.get(p)!=v][:8]))
  need(all(p[::2] in foot for p in after.keys()-before.keys()),'new seep joins old disconnected native terrain')
 _,d=walk(new,g,ROAD);_,b=walk(old,g0,ROAD)
 need(BED in d and STAND in d and 50<=d[BED]<=150,'new L8 seep not in real midpoint bracket')
 for x in range(BED[0]-1,BED[0]+2):
  for z in range(BED[2]-1,BED[2]+2):
   need(new.get((x,BED[1]-1,z))=='packed_ice' and all((x,BED[1]+i,z) not in new for i in range(3)) and (x,BED[1],z) in d,'Vanillite dry packed ice bed not clear')
 eye=(STAND[0]+.5,STAND[1]+1.62,STAND[2]+.5);target=(BED[0]+.5,BED[1]+.4,BED[2]+.5)
 need(5<=dist(eye,target)<=9 and first_hit(new,eye,target) is None,'frozen seep eye ray blocked')
 _,db=walk(new,g,BED);need(STAND in db,'observer disconnected')
 p,n=walk(new,g,STAND,exclude={BED});a=reconstruct(p,NORTH)
 p,s=walk(new,g,STAND,exclude={BED}|set(a[1:]));need(SOUTH in s,'distinct south retreat missing');bp=reconstruct(p,SOUTH)
 need(set(a[1:]).isdisjoint(bp[1:]),'regional retreats join')
 need(all((x,tops[x,z]+1,z) not in d for x,z in outer),'reachable outer icy mantle')
 hazards=[];checked=0
 for x,y,z in d:
  if (x,z) not in foot:continue
  for dx,dz in D8:
   X,Z=x+dx,z+dz;checked+=1
   if any((X,y+i,Z) in new for i in (0,1)):continue
   if not any((X,H-1,Z) in new for H in range(y-3,y+1)):hazards.append(((x,y,z),(X,Z)))
 need(not hazards,'accessible outer ice drop '+str(hazards[:12]))
 return {'oldReachableStances':len(b),'newReachableColumns':len({p[::2] for p in d if p[::2] in foot}),'roadToBed':d[BED],'roadToObserver':d[STAND],'bedToObserver':db[STAND],
         'northRetreat':len(a)-1,'southRetreat':len(bp)-1,'bed':BED,'observer':STAND,'oldNorthTie':NORTH,'oldSouthTie':SOUTH,'species':'F030 Vanillite L8 review only',
         'rayDistance':round(dist(eye,target),3),'outerIceMantleColumns':len(outer),'outerRimReachable':False,'newReachableEdgeChecks':checked,'unsupportedDropOverThree':len(hazards),'oldDistancesAllThreeOriginsExact':True}
def export(parent,mask,catalog,out,codec):
 need(dig(mask.read_bytes())==MASK and dig(catalog.read_bytes())==CAT,'wrong exact mask/catalog')
 reg={r['id']:r for r in json.loads(catalog.read_text())['registry']};need(reg['F030']['species']=='Vanillite' and 'Articuno' in reg['F030']['realms'],'wrong signed Vanillite species')
 old=read(parent);m=parse_masks(json.loads(decompress(mask.read_bytes())))['articuno'];add,tops,outer,roots,families=shape(old,m);review=check(old,add,tops,outer)
 with ZipFile(parent) as base:
  raw=base.read(REGION);prior=records(raw);bins={}
  for (x,y,z),k in add.items():bins.setdefault((x//16)%32+32*((z//16)%32),{})[x%16,y,z%16]='minecraft:'+k
  cand=dict(prior)
  for i,delta in sorted(bins.items()):
   p=decode(i,prior[i]) if i in prior else {};need(not p.keys()&delta.keys(),'prior native block replaced')
   n=chunk_nbt(*coords(i),p|delta,persistent_spruce=True,wetland_plants=True,cook_plants=True)
   need(parse_chunk(n,*coords(i),**OPTS)==p|delta,'native packet replay drift')
   cand[i]=encode(n)
  native=rebuild(raw,cand);need(records(native)==cand,'native record changed')
  rec=json.loads(base.read('geometry-receipt.json'));row=rec['regions'][REGION];net=len(cand)-len(prior)
  row['dry_blocks']+=len(add);row['chunks']+=net;row['sha256']=dig(native);rec['dry_blocks']+=len(add);rec['terrain_chunks']+=net
  review.update({'source':PARENT,'region':REGION,'newNativeColumns':len(tops),'addedNativeBlocks':len(add),'rootContacts':roots,'authoredFamilies':families,'changedPackets':sorted(bins),'newPackets':net,'installed':False,'nativeClient':False,'visualApproval':False})
  rec['composition']['whiteoutFinalFrozenSeepV2']=review
  with ZipFile(out,'x') as z:
   for n in sorted(rec['regions']):zip_item(z,n,native if n==REGION else base.read(n))
   zip_item(z,'geometry-receipt.json',json.dumps(rec,sort_keys=True).encode()+b'\n');zip_item(z,'README.txt',b'OFF Whiteout final Vanillite L8 frozen seep.\n')
  packets={i:cand[i] for i in bins};blob=rebuild(raw,packets);num=sum(len(decode(i,p)) for i,p in packets.items())
  rr={'schema':'origins.world-zero.offline-anvil-receipt.v1','terrain_chunks':len(bins),'dry_blocks':num,'regions':{REGION:{'chunks':len(bins),'dry_blocks':num,'sha256':dig(blob)}}}
  with ZipFile(codec,'x') as z:
   zip_item(z,REGION,blob);zip_item(z,'geometry-receipt.json',json.dumps(rr,sort_keys=True).encode()+b'\n');zip_item(z,'README.txt',b'OFF changed native fixture.\n')
 need(dig(out.read_bytes())==CANDIDATE and dig(codec.read_bytes())==CODEC,'exact frozen seep candidate changed')
 return {'candidate':CANDIDATE,'codec':CODEC,**review}
if __name__=='__main__':
 p=ArgumentParser(description=__doc__)
 for n in ('parent','mask','catalog','out','codec'):p.add_argument(n,type=Path)
 print(json.dumps(export(**vars(p.parse_args())),sort_keys=True,indent=2))
