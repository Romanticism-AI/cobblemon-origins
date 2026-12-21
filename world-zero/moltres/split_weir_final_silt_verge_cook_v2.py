"""Restore the missing L1 Split Weir Silt Verge on actual final Emberwell east edge. OFF."""
from argparse import ArgumentParser
from collections import Counter,deque
from gzip import decompress
from hashlib import sha256
from math import sin,cos,hypot,dist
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
PARENT='9156a68b7133113ccc68bb548d53e836d6101477a2b811a6d490c987aca3c10b'
CANDIDATE='eacc6d94645c2933a56fef3f3b5e7d17bf8eb099a72238f7676aeb9a8084ff2c'
CODEC='f011ee84af45799424f5a426d4ce25dc7293258ff8197c05cbb57657b61f44e6'
SOURCE='ac85e0471171bf8313cf4eec806697b8131b10c877f32661d9f225fac0bbc159'
MASK='6b1c4fc1ea08f957619ded766040073577c012febd0fca04af5c1bf21ea71658'
CAT='4c547803542a6755e661988d5627c7a778b4af85e32e0339c338b653432484b2'
REGION='region/r.-2.1.mca';OPTS=dict(persistent_spruce=True,wetland_plants=True,cook_plants=True,extra_dry={'moss_block'})
HOME=(-896,104,673)
NORTH=(-879,104,670);SOUTH=(-880,104,676)
BED=(-837,91,687);STAND=(-843,93,685)
D6=((1,0,0),(-1,0,0),(0,1,0),(0,-1,0),(0,0,1),(0,0,-1))
PROFILE=((666,-877,-866),(668,-877,-856),(670,-878,-845),(673,-878,-836),
         (677,-878,-831),(681,-876,-828),(686,-870,-829),(691,-864,-833),(696,-851,-838))
def need(ok,msg):
 if not ok:raise ValueError(msg)
def dig(b):return sha256(b).hexdigest()
def coords(i):return -64+i%32,32+i//32
def decode(i,p):return parse_chunk(payload(p),*coords(i),**OPTS)
def read(parent):
 need(dig(parent.read_bytes())==PARENT,'wrong exact final parent')
 w={}
 with ZipFile(parent) as a:
  for n in ('region/r.-2.1.mca','region/r.-3.1.mca'):
   raw=a.read(n)
   if n==REGION:need(dig(raw)==SOURCE,'wrong exact final Emberwell region')
   rx,rz=map(int,n[9:-4].split('.'))
   for i,p in records(raw).items():
    cx,cz=rx*32+i%32,rz*32+i//32
    if not -72<=cx<=-47 or not 34<=cz<=54:continue
    for (x,y,z),m in parse_chunk(payload(p),cx,cz,**OPTS).items():
     X,Z=cx*16+x,cz*16+z
     if -1150<=X<=-750 and 545<=Z<=875:w[X,y,Z]=m.removeprefix('minecraft:')
 return w
def profile(z):
 for (a,l,r),(b,L,R) in zip(PROFILE,PROFILE[1:]):
  if a<=z<=b:
   f=(z-a)/(b-a);return round(l+(L-l)*f),round(r+(R-r)*f)
 raise ValueError(z)
def shape(old,m):
 oldtop={}
 for x,y,z in old:oldtop[x,z]=max(y,oldtop.get((x,z),-255))
 add={};tops={};tags={}
 for z in range(PROFILE[0][0],PROFILE[-1][0]+1):
  lo,hi=profile(z)
  if z in (675,676):lo=min(lo,-879)
  # The existing court's actual east edge varies by z. The new apron
  # begins strictly after that edge; the southern toe never joins the
  # separate old disconnected landmass farther west.
  if z<=681:
   prev=[x for x,Z in oldtop if Z==z and -940<=x<=-850]
   if prev:lo=max(lo,max(prev)+1)
  for x in range(lo,hi+1):
   need((x,z) not in oldtop,'new silt fan overlaps old native column '+str((x,z)))
   need(m.get((x//16,z//16),(0,)*16)[z%16]&(1<<(x%16)),'new fan outside Moltres mask')
   # Cistern outflow follows the long eastward ash wash, not a flat
   # round arena. Dark raised north and south shoulders flank the
   # lower clay course; exact 3x3 hunt bed occupies the alluvial toe.
   axis=673+.31*(x+878);offset=abs(z-axis)
   low=103-.29*(x+878)
   h=round(low+min(4,max(0,offset-3)*.30)+.45*sin((x+876)/5))
   if x<=-876 and z in range(669,678):h=103
   if -839<=x<=-835 and 685<=z<=689:h=90
   if x==-843 and z==685:h=92
   if x==-842 and z in (685,686):h=91
   if x in (-841,-840) and z in (686,687):h=90
   tops[x,z]=h
   for y in range(max(70,h-12),h+1):
    if y<h-4:k='basalt'
    elif y<h:
     k='tuff' if offset<5 else 'smooth_basalt'
     if y==h-2 and offset<=4 and x>=-855:k='terracotta'
    else:
     # Irregular narrow sediment thread curls through a broad rough
     # ash fan. Material bands follow the runoff, not random noise.
     sediment=z-(673+.31*(x+878)+1.4*sin((x+865)/6))
     if x>=-854 and abs(sediment)<1.4:k='clay'
     elif x>=-859 and abs(sediment)<2.1:k='terracotta'
     elif offset>7 and sin((x+866)/9)+.3*cos(z/4)>.1:k='blackstone'
     elif offset>4:k='smooth_basalt'
     elif sin((x+878)/5+z/9)>.25:k='andesite'
     else:k='tuff'
    if y==h and -838<=x<=-836 and 686<=z<=688:k='clay'
    elif y==h and -840<=x<=-834 and 684<=z<=690 and (x,z) not in {(-838,685),(-837,685)}:k='tuff' if abs(z-687)>1 else 'terracotta'
    add[x,y,z]=k;tags[x,y,z]='ash runoff slope and clay fan'
 def put(p,k,t):
  need(p not in old and p[::2] in tops,'weir architecture outside authored surface')
  add[p]=k;tags[p]=t
 # Actual low weir cheeks, separated by an open three-block dry throat.
 # Offset west and east buttresses follow the wash, one small copper
 # weather marker on stone, no artificial square enclosure.
 for x,z,h in ((-850,678,4),(-849,678,4),(-848,679,3),(-847,679,2),
               (-850,686,3),(-849,687,4),(-848,687,4),(-847,688,2)):
  y0=tops[x,z]
  for y in range(y0+1,y0+h+1):
   put((x,y,z),'polished_tuff' if y==y0+h else 'tuff_bricks','split weir dressed cheeks')
 y=tops[-849,678]+4
 put((-849,y,678),'copper_block','cistern weather index')
 # Join the two physically rooted piers with a low timber sluice
 # beam at y99 above the open dry central throat. Stone spring
 # courses and inward stepped wingwalls express its old function.
 for z in range(678,688):
  put((-849,99,z),'stripped_spruce_log' if 680<=z<=685 else 'tuff_bricks','rooted old sluice crossbeam')
 for x,z in ((-850,679),(-850,680),(-849,679),(-848,680),(-850,685),(-849,686),(-848,686),(-848,685)):
  y0=tops[x,z]
  for y in range(y0+1,y0+3):put((x,y,z),'tuff_bricks' if y==y0+2 else 'smooth_basalt','grounded wingwall shoulder')
 for x,z in ((-852,680),(-851,680),(-850,680),(-847,680),(-846,680),(-852,684),(-851,684),(-850,684),(-847,684),(-846,684)):
  put((x,tops[x,z],z),'tuff_bricks','stone channel rim')
 for x in range(-854,-844):
  for z in (681,682,683):
   if (x,z) in tops:put((x,tops[x,z],z),'clay' if z==682 else 'tuff','open dry sluice trace')
 for x,z in ((-851,677),(-850,677),(-849,677),(-847,688),(-846,688),(-846,689)):
  y0=tops[x,z];put((x,y0+1,z),'blackstone' if x%2 else 'smooth_basalt','clustered fallen weir stone')
 # Hand-placed stone lip marks the untreated alluvial toe outside the
 # actual habitat; no mining, drops or inventory authority is encoded.
 for x,z in ((-852,681),(-851,681),(-850,682),(-849,682)):
  put((x,tops[x,z],z),'polished_tuff','old channel lip')
 roots={p for p in add if any(tuple(a+b for a,b in zip(p,d)) in old for d in D6)}
 seen=set(roots);q=deque(roots)
 while q:
  p=q.popleft()
  for d in D6:
   t=tuple(a+b for a,b in zip(p,d))
   if t in add and t not in seen:seen.add(t);q.append(t)
 need(seen==add.keys() and roots,'unrooted silt fan '+str(sorted(add.keys()-seen)[:15]))
 return add,tops,len(roots),dict(Counter(tags.values()))
def check(old,add,tops):
 new=old|add
 # Brown mushroom/fern are non-solid and podzol/moss are full
 # supporting cubes in the exact physical Cook parent.
 def collision(w):return {p:('tuff' if k in ('podzol','moss_block') else k) for p,k in w.items() if k not in ('brown_mushroom','fern','short_grass')}
 old_collision=collision(old);new_collision=collision(new);g0=stance_graph(old_collision);g=stance_graph(new_collision)
 _,before=walk(old_collision,g0,HOME);_,after=walk(new_collision,g,HOME)
 need(all(after.get(p)==v for p,v in before.items()),'old native home distance changed '+str([(p,v,after.get(p)) for p,v in before.items() if after.get(p)!=v][:8]))
 need(NORTH in before and SOUTH in before,'actual old court tie not grounded')
 need(BED in after and STAND in after and 60<=after[BED]<=140,'new L1 habitat not in early home route')
 for x in range(BED[0]-1,BED[0]+2):
  for z in range(BED[2]-1,BED[2]+2):
   need(new.get((x,BED[1]-1,z))=='clay' and all((x,BED[1]+i,z) not in new for i in range(3)) and (x,BED[1],z) in after,'clay habitat bed not clear')
 eye=(STAND[0]+.5,STAND[1]+1.62,STAND[2]+.5);target=(BED[0]+.5,BED[1]+.4,BED[2]+.5)
 need(6<=dist(eye,target)<=9 and first_hit(new,eye,target) is None,'native Rattata observation ray blocked')
 # Independently withdraw from bed to observer, then two old court ties.
 _,dist_bed=walk(new_collision,g,BED)
 need(STAND in dist_bed and 4<=dist_bed[STAND]<=16,'bed-to-observer route changed')
 parent,d=walk(new_collision,g,STAND,exclude={BED})
 n=reconstruct(parent,NORTH)
 parent2,d2=walk(new_collision,g,STAND,exclude=set(n[1:])|{BED})
 need(SOUTH in d2,'no distinct reciprocal southern retreat')
 s=reconstruct(parent2,SOUTH)
 need(set(n[1:]).isdisjoint(s[1:]),'retreats cross')
 return {'oldReachableStances':len(before),'newReachableColumns':sum(1 for x,z in tops if (x,tops[x,z]+1,z) in after),'homeToBed':after[BED],'homeToObserver':after[STAND],
         'bedToObserver':dist_bed[STAND],'northRetreat':len(n)-1,'southRetreat':len(s)-1,'bed':BED,'observer':STAND,'oldNorthTie':NORTH,'oldSouthTie':SOUTH,
         'species':'F006 Rattata L1 review only','rayDistance':round(dist(eye,target),3),'oldHomePathDistancesExact':True}
def export(parent,mask,catalog,out,codec):
 need(dig(mask.read_bytes())==MASK and dig(catalog.read_bytes())==CAT,'wrong exact mask/catalog')
 reg={r['id']:r for r in json.loads(catalog.read_text())['registry']};need(reg['F006']['species']=='Rattata' and 'Moltres' in reg['F006']['realms'],'wrong signed species realm')
 old=read(parent);m=parse_masks(json.loads(decompress(mask.read_bytes())))['moltres'];add,tops,roots,families=shape(old,m);review=check(old,add,tops)
 with ZipFile(parent) as base:
  raw=base.read(REGION);prior=records(raw);bins={}
  for (x,y,z),k in add.items():bins.setdefault((x//16)%32+32*((z//16)%32),{})[x%16,y,z%16]='minecraft:'+k
  need(not ({163,224}&bins.keys()),'direct L1 author touches physical Cook packet')
  cand=dict(prior)
  for i,delta in sorted(bins.items()):
   p=decode(i,prior[i]) if i in prior else {}
   need(not p.keys()&delta.keys(),'prior native block replaced')
   n=chunk_nbt(*coords(i),p|delta,persistent_spruce=True,wetland_plants=True,cook_plants=True)
   need(parse_chunk(n,*coords(i),**OPTS)==p|delta,'native packet replay drift')
   cand[i]=encode(n)
  native=rebuild(raw,cand);need(records(native)==cand,'native packet record changed')
  rec=json.loads(base.read('geometry-receipt.json'));row=rec['regions'][REGION];net=len(cand)-len(prior)
  row['dry_blocks']+=len(add);row['chunks']+=net;row['sha256']=dig(native);rec['dry_blocks']+=len(add);rec['terrain_chunks']+=net
  review.update({'source':PARENT,'region':REGION,'newNativeColumns':len(tops),'addedNativeBlocks':len(add),'rootContacts':roots,'authoredFamilies':families,'changedPackets':sorted(bins),'newPackets':net,'installed':False,'nativeClient':False,'visualApproval':False})
  rec['composition']['splitWeirFinalSiltVergeCookV2']=review
  with ZipFile(out,'x') as z:
   for n in sorted(rec['regions']):zip_item(z,n,native if n==REGION else base.read(n))
   zip_item(z,'geometry-receipt.json',json.dumps(rec,sort_keys=True).encode()+b'\n');zip_item(z,'README.txt',b'OFF Split Weir final L1 silt verge.\n')
  packets={i:cand[i] for i in bins};blob=rebuild(raw,packets);num=sum(len(decode(i,p)) for i,p in packets.items())
  rr={'schema':'origins.world-zero.offline-anvil-receipt.v1','terrain_chunks':len(bins),'dry_blocks':num,'regions':{REGION:{'chunks':len(bins),'dry_blocks':num,'sha256':dig(blob)}}}
  with ZipFile(codec,'x') as z:
   zip_item(z,REGION,blob);zip_item(z,'geometry-receipt.json',json.dumps(rr,sort_keys=True).encode()+b'\n');zip_item(z,'README.txt',b'OFF changed-packet fixture.\n')
 need(dig(out.read_bytes())==CANDIDATE and dig(codec.read_bytes())==CODEC,'exact candidate changed')
 return {'candidate':CANDIDATE,'codec':CODEC,**review}
if __name__=='__main__':
 p=ArgumentParser(description=__doc__)
 for n in ('parent','mask','catalog','out','codec'):p.add_argument(n,type=Path)
 print(json.dumps(export(**vars(p.parse_args())),sort_keys=True,indent=2))
