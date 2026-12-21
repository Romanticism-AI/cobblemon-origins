"""Moltres mid-L4 warm ledge site, direct exact physical starter-combined world. OFF."""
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
PARENT='02c5871b97f3ed2107f1b5fc9e4115e2f94f210614da975a702d91e8277920b7'
CANDIDATE='9764d7ed7df2bd201c7c012c21eed23cf6515a9ffcb76f291f035f1922533bcc'
CODEC='25877502d559acfe6e8e48f28e9b6c845a07d8c18b9b3e6128ccd2cd1891d6d2'
SOURCE='899679890e991ec85bad44f6e86c5a41417a6bf95cbfec12fde0a8df8efa19cb'
MASK='6b1c4fc1ea08f957619ded766040073577c012febd0fca04af5c1bf21ea71658'
CAT='4c547803542a6755e661988d5627c7a778b4af85e32e0339c338b653432484b2'
REGION='region/r.-4.3.mca';OPTS=dict(persistent_spruce=True,wetland_plants=True,cook_plants=True,extra_dry={'moss_block'})
ROAD=(-2049,88,1605);NORTH=(-2030,78,1600);SOUTH=(-2031,77,1615)
BED=(-2004,77,1609);STAND=(-2009,78,1605)
CINDERLINE=(-1755,96,1249);HAUL=(-1646,89,1886)
D6=((1,0,0),(-1,0,0),(0,1,0),(0,-1,0),(0,0,1),(0,0,-1))
PROFILE=((1591,-2022,77),(1594,-2013,79),(1598,-2000,82),(1603,-1993,85),
         (1609,-1989,87),(1614,-1991,85),(1619,-2001,82),(1624,-2016,79),(1627,-2030,77))
def need(ok,msg):
 if not ok:raise ValueError(msg)
def dig(b):return sha256(b).hexdigest()
def coords(i):return -128+i%32,96+i//32
def decode(i,p):return parse_chunk(payload(p),*coords(i),**OPTS)
def read(parent,full=False):
 need(dig(parent.read_bytes())==PARENT,'wrong exact physical starter parent')
 w={}
 with ZipFile(parent) as a:
  for n in a.namelist():
   if not n.startswith('region/'):continue
   rx,rz=map(int,n[9:-4].split('.'))
   if not (-5<=rx<=-3 and ((2<=rz<=3) if full else rz==3)):continue
   raw=a.read(n)
   if n==REGION:need(dig(raw)==SOURCE,'wrong exact warm lee native region')
   for i,p in records(raw).items():
    cx,cz=rx*32+i%32,rz*32+i//32
    if not full and not (-136<=cx<=-122 and 96<=cz<=108):continue
    for (x,y,z),m in parse_chunk(payload(p),cx,cz,**OPTS).items():
     X,Z=cx*16+x,cz*16+z
     if ((-2300<=X<=-1330 and 1100<=Z<=2050) if full else (-2170<=X<=-1940 and 1540<=Z<=1730)):
      w[X,y,Z]=m.removeprefix('minecraft:')
 return w
def profile(z):
 for (a,r,h),(b,R,H) in zip(PROFILE,PROFILE[1:]):
  if a<=z<=b:
   f=(z-a)/(b-a);return round(r+(R-r)*f),h+(H-h)*f
 raise ValueError(z)
def shape(old,m):
 oldtop={}
 for x,y,z in old:oldtop[x,z]=max(y,oldtop.get((x,z),-255))
 add={};tops={};tags={}
 for z in range(PROFILE[0][0],PROFILE[-1][0]+1):
  far,ridge=profile(z);prev=[x for x,Z in oldtop if Z==z and -2090<=x<=-2000]
  need(prev,'missing exact eastern native slope')
  edge=max(prev);lo=edge+1;h0=oldtop[edge,z]
  for x in range(lo,far+1):
   need(x>=-2048 and (x,z) not in oldtop,'new lee crosses old occupied column')
   need(m.get((x//16,z//16),(0,)*16)[z%16]&(1<<(x%16)),'new lee outside Moltres mask')
   d=x-edge
   # Low eastward ash shelf under a dark, curved cooled-lava rib.
   # Natural longitudinal mineral bands follow the rib rather than
   # a regular checker or orange blanket. A sheltered dry floor opens
   # inward on the west and south sides of this warm stone ledge.
   basin=76+.7*cos((z-1608)/5)+.45*sin((x+2012)/5)
   rib=max(0,ridge-basin)*exp(-((x-(far-4))/8.4)**2)
   if d>=8:rib-=2.8*exp(-((z-1598)/3.6)**2)*exp(-((x-(far-5))/12)**2)
   if d>=8:rib-=2.2*exp(-((z-1621)/3.8)**2)*exp(-((x-(far-5))/10)**2)
   h=round(basin+rib)
   if d<=3:
    if 1598<=z<=1602 or 1613<=z<=1617:h=h0-min(d-1,2)
    else:h=min(h,h0-2)
   if -2009<=x<=-2006 and 1605<=z<=1611:h=77
   if -2006<=x<=-2002 and 1607<=z<=1611:h=min(h,78)
   if -2005<=x<=-2003 and z in (1607,1611):h=77
   if x==-2002 and 1608<=z<=1610:h=78
   if x in (-2001,-2000,-1999) and 1607<=z<=1611:h=min(h,79+(x+2001))
   if -2005<=x<=-2003 and 1608<=z<=1610:h=76
   if (x,z)==STAND[::2]:h=77
   tops[x,z]=h
   heatline=z-(1608+1.7*sin((x+2013)/6))
   for y in range(max(58,h-11),h+1):
    if y<h-4:k='basalt'
    elif y<h:k='smooth_basalt' if rib>3 else 'tuff'
    elif rib>=6:k='blackstone' if sin((x+2000)/5)+cos(z/6)>.15 else 'basalt'
    elif abs(heatline)<1.3 and x>=-2013:k='tuff'
    elif abs(heatline)<3.0 and x>=-2013:k='andesite'
    elif sin((x+2024)/7+z/15)>.62:k='smooth_basalt'
    else:k='tuff' if rib<2 else 'smooth_basalt'
    if y==h and -2005<=x<=-2003 and 1608<=z<=1610:k='smooth_basalt'
    add[x,y,z]=k;tags[x,y,z]='contoured warm ash and basalt ledge'
 def put(p,k,t):
  need(p not in old and p[::2] in tops,'native outcrop outside authored shelf')
  add[p]=k;tags[p]=t
 # The projecting V2 shelf was climbable above the bed, risking
 # a six-block fall. Replace it with a setback natural thermal ridge.
 # Its low toe is a real clear standing buffer around the habitat,
 # while one-block terraced rock heights farther east retain shade.
 for x,z,h in ((-2001,1607,80),(-2000,1607,81),(-1999,1607,82),
               (-2001,1608,80),(-2000,1608,81),(-1999,1608,82),
               (-2001,1609,80),(-2000,1609,81),(-1999,1609,82),
               (-2001,1610,80),(-2000,1610,81),(-1999,1610,82),
               (-2001,1611,80),(-2000,1611,81),(-1999,1611,82)):
  y0=tops[x,z]
  for y in range(y0+1,h+1):put((x,y,z),'blackstone' if y==h else 'basalt','setback natural thermal rib')
 # A narrow horizontal oxidized seam lies on an actual exposed
 # vertical lip, not on the open walking floor. Dark rock above and
 # below emphasizes a warm crevice without light or resource claims.
 for x,z,y in ((-2001,1607,79),(-2001,1608,79),(-2001,1609,79),(-2001,1610,79),(-2001,1611,79),(-2000,1607,80),(-2000,1611,80)):
  if (x,y,z) in add:put((x,y,z),'terracotta' if z%2 else 'andesite','vertical weathered mineral seam')
 roots={p for p in add if any(tuple(a+b for a,b in zip(p,d)) in old for d in D6)}
 seen=set(roots);q=deque(roots)
 while q:
  p=q.popleft()
  for d in D6:
   t=tuple(a+b for a,b in zip(p,d))
   if t in add and t not in seen:seen.add(t);q.append(t)
 need(seen==add.keys() and roots,'unrooted warm lee '+str(sorted(add.keys()-seen)[:15]))
 return add,tops,len(roots),dict(Counter(tags.values()))
def check(old,add,tops):
 new=old|add;g0=stance_graph(old);g=stance_graph(new)
 for origin in (ROAD,NORTH,SOUTH):
  _,b=walk(old,g0,origin);_,d=walk(new,g,origin)
  need(all(d.get(p)==v for p,v in b.items()),'old native stance distance changed from '+str(origin)+' '+str([(p,v,d.get(p)) for p,v in b.items() if d.get(p)!=v][:8]))
 _,d=walk(new,g,ROAD)
 need(BED in d and STAND in d and 20<=d[BED]<=110,'new L4 habitat not on actual midpoint route')
 for x in range(BED[0]-1,BED[0]+2):
  for z in range(BED[2]-1,BED[2]+2):
   need(new.get((x,BED[1]-1,z))=='smooth_basalt' and all((x,BED[1]+i,z) not in new for i in range(3)) and (x,BED[1],z) in d,'warm bed not clear')
 # Independently test every reachable cardinal/diagonal edge into
 # the 3×3 habitat. No reachable adjacent stance may be >3 above the
 # actual bed, and no elevated standing platform sits over the bed.
 bedcells={(x,z) for x in range(BED[0]-1,BED[0]+2) for z in range(BED[2]-1,BED[2]+2)}
 neighbors={(x+dx,z+dz) for x,z in bedcells for dx,dz in ((1,0),(-1,0),(0,1),(0,-1),(1,1),(1,-1),(-1,1),(-1,-1))}-bedcells
 near=[(x,y,z) for x,y,z in d if (x,z) in neighbors]
 need(near and all(y-BED[1]<=3 for _,y,_ in near) and all(y==BED[1] for x,y,z in d if (x,z) in bedcells),'reachable roof or damaging drop into bed')
 eye=(STAND[0]+.5,STAND[1]+1.62,STAND[2]+.5);target=(BED[0]+.5,BED[1]+.4,BED[2]+.5)
 need(6<=dist(eye,target)<=10 and first_hit(new,eye,target) is None,'warm bed ray occluded')
 _,db=walk(new,g,BED);need(STAND in db,'bed observer disconnected')
 p,n=walk(new,g,STAND,exclude={BED});a=reconstruct(p,NORTH)
 p,s=walk(new,g,STAND,exclude={BED}|set(a[1:]));need(SOUTH in s,'no distinct south retreat');b=reconstruct(p,SOUTH)
 need(set(a[1:]).isdisjoint(b[1:]),'regional retreats cross')
 _,oldroad=walk(old,g0,ROAD)
 return {'oldReachableStancesFromMidpoint':len(oldroad),'newReachableColumns':sum(1 for x,z in tops if (x,tops[x,z]+1,z) in d),'midpointToBed':d[BED],'midpointToObserver':d[STAND],
         'bedToObserver':db[STAND],'northRetreat':len(a)-1,'southRetreat':len(b)-1,'bed':BED,'observer':STAND,'oldNorthTie':NORTH,'oldSouthTie':SOUTH,
         'species':'F065 Charmander L4 review only','rayDistance':round(dist(eye,target),3),'oldDistancesFromAllThreeOriginsExact':True,'bedNeighborReachableStances':len(near),'maxBedNeighborDrop':max(y-BED[1] for _,y,_ in near),'elevatedReachablePlatformOverBed':False}
def export(parent,mask,catalog,out,codec):
 need(dig(mask.read_bytes())==MASK and dig(catalog.read_bytes())==CAT,'wrong exact mask/catalog')
 reg={r['id']:r for r in json.loads(catalog.read_text())['registry']};need(reg['F065']['species']=='Charmander' and 'Moltres' in reg['F065']['realms'],'wrong signed species realm')
 old=read(parent);m=parse_masks(json.loads(decompress(mask.read_bytes())))['moltres'];add,tops,roots,families=shape(old,m);review=check(old,add,tops)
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
  rec['composition']['quarryDriftsFinalWarmLeeV3']=review
  with ZipFile(out,'x') as z:
   for n in sorted(rec['regions']):zip_item(z,n,native if n==REGION else base.read(n))
   zip_item(z,'geometry-receipt.json',json.dumps(rec,sort_keys=True).encode()+b'\n');zip_item(z,'README.txt',b'OFF Quarry Drifts final L4 warm lee.\n')
  packets={i:cand[i] for i in bins};blob=rebuild(raw,packets);num=sum(len(decode(i,p)) for i,p in packets.items())
  rr={'schema':'origins.world-zero.offline-anvil-receipt.v1','terrain_chunks':len(bins),'dry_blocks':num,'regions':{REGION:{'chunks':len(bins),'dry_blocks':num,'sha256':dig(blob)}}}
  with ZipFile(codec,'x') as z:
   zip_item(z,REGION,blob);zip_item(z,'geometry-receipt.json',json.dumps(rr,sort_keys=True).encode()+b'\n');zip_item(z,'README.txt',b'OFF changed packet fixture.\n')
 need(dig(out.read_bytes())==CANDIDATE and dig(codec.read_bytes())==CODEC,'exact warm lee candidate changed')
 return {'candidate':CANDIDATE,'codec':CODEC,**review}
if __name__=='__main__':
 p=ArgumentParser(description=__doc__)
 for n in ('parent','mask','catalog','out','codec'):p.add_argument(n,type=Path)
 print(json.dumps(export(**vars(p.parse_args())),sort_keys=True,indent=2))
