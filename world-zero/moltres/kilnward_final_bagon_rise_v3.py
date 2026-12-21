"""Late Bagon L9 high rocky rise on an actual guarded north shoulder. OFF."""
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
PARENT='9764d7ed7df2bd201c7c012c21eed23cf6515a9ffcb76f291f035f1922533bcc'
CANDIDATE='02ae1411fbd560395d763241790973cac28e28560cdf3b2e9bd986392c18b979'
CODEC='b8e2efbe05763a8f9f0de65f77224a669fcb331f29d8e43c3ffc33ec0135cbc9'
SOURCE='a88fd53b456230b9c223313e48c43ab847fa54bccb78835aa324275c2e1cacb8'
MASK='6b1c4fc1ea08f957619ded766040073577c012febd0fca04af5c1bf21ea71658'
CAT='4c547803542a6755e661988d5627c7a778b4af85e32e0339c338b653432484b2'
REGION='region/r.-1.4.mca';OPTS=dict(persistent_spruce=True,wetland_plants=True,cook_plants=True,extra_dry={'moss_block'})
ROAD=(-300,151,2158);WEST=(-270,169,2143);EAST=(-266,169,2147)
BED=(-263,172,2137);STAND=(-269,170,2140)
EMBERCRUST=(-651,137,2237);ASHEN=(132,162,2128)
D6=((1,0,0),(-1,0,0),(0,1,0),(0,-1,0),(0,0,1),(0,0,-1))
D8=((1,0),(-1,0),(0,1),(0,-1),(1,1),(1,-1),(-1,1),(-1,-1))
# Actual native high shoulder has a narrowing void between two old
# masses. This contour is authored to its north edge; it deliberately
# leaves a gap before the unrelated old northern plateau.
PROFILE=((-275,2138),(-273,2135),(-270,2132),(-267,2130),(-264,2130),
         (-261,2130),(-258,2132),(-256,2135),(-255,2142))
def need(ok,msg):
 if not ok:raise ValueError(msg)
def dig(b):return sha256(b).hexdigest()
def coords(i):return -32+i%32,128+i//32
def decode(i,p):return parse_chunk(payload(p),*coords(i),**OPTS)
def read(parent):
 need(dig(parent.read_bytes())==PARENT,'wrong exact warm V3 predecessor')
 w={}
 with ZipFile(parent) as a:
  raw=a.read(REGION);need(dig(raw)==SOURCE,'wrong exact high ridge region')
  for i,p in records(raw).items():
   cx,cz=coords(i)
   if not -28<=cx<=-10 or not 128<=cz<=144:continue
   for (x,y,z),m in parse_chunk(payload(p),cx,cz,**OPTS).items():
    X,Z=cx*16+x,cz*16+z
    if -450<=X<=-140 and 2048<=Z<=2310:w[X,y,Z]=m.removeprefix('minecraft:')
 return w
def far(x):
 for (a,l),(b,L) in zip(PROFILE,PROFILE[1:]):
  if a<=x<=b:return round(l+(L-l)*(x-a)/(b-a))
 raise ValueError(x)
def shape(old,m):
 oldtop={}
 for x,y,z in old:oldtop[x,z]=max(y,oldtop.get((x,z),-255))
 g=stance_graph(old);_,before=walk(old,g,ROAD)
 foot=set();edges={}
 for x in range(PROFILE[0][0],PROFILE[-1][0]+1):
  witness=min((z,y) for (X,y,z) in before if X==x);near=witness[0]
  # x=-263 has an original inaccessible rock immediately north
  # of its old ledge: start after that actual occupied column instead.
  while (x,near-1) in oldtop:near-=1
  edges[x]=near
  for z in range(far(x),near):
   need((x,z) not in oldtop,'new rise touches earlier native occupied column')
   need(m.get((x//16,z//16),(0,)*16)[z%16]&(1<<(x%16)),'new rise outside exact Moltres mask')
   foot.add((x,z))
 # Outer rock guard is two broad interlocking cliff ribs, not isolated
 # posts. Any cell with an exposed neighboring void joins the outer
 # crescent; contiguous inner buffer remains separated from old contacts.
 outer={p for p in foot if any((p[0]+dx,p[1]+dz) not in foot and (p[0]+dx,p[1]+dz) not in oldtop for dx,dz in D8)}
 # Two actual reciprocal entries are deliberately adjacent on the
 # original high route, not alternate shortcuts over its longer bent
 # eastern terrain. Every other native-facing contact is a cliff rib.
 gates={(x,z) for x,z in foot if -271<=x<=-265 and edges[x]-z<=3}
 closed={p for p in foot if p not in gates and any((p[0]+dx,p[1]+dz) in oldtop for dx,dz in D8)}
 outer=(outer|closed)-gates
 inner=foot-outer
 h={}
 for x,z in foot:
  d=edges[x]-z
  height=round(168+min(3,d*.22)+.55*sin((x+265)/4)+.45*cos((z-2141)/5))
  if d<=2:height=oldtop[x,edges[x]]+min(1,d-1)
  if -264<=x<=-262 and 2136<=z<=2138:height=171
  if (x,z)==STAND[::2]:height=169
  if -268<=x<=-265 and 2138<=z<=2141:height=170
  h[x,z]=height
 # Preserve the isolated original protrusion (-263,169,2150);
 # a three-block natural contact rib keeps it off new circulation.
 h[-263,2149]=171;h[-262,2150]=171
 # No walkable rim; variable continuous outer rock face sits at least
 # three blocks above any adjacent old or new interior approach.
 for x,z in outer:
  nearby=[h[p] for p in inner if max(abs(p[0]-x),abs(p[1]-z))<=1]
  nearby += [oldtop.get((x+dx,z+dz),-255) for dx,dz in D8]
  h[x,z]=max([round(171.7+1.15*sin((x+267)/5)+.55*cos((z-2137)/6))]+[v+2 for v in nearby])
 add={};tags={}
 for x,z in sorted(foot):
  H=h[x,z]
  for y in range(max(139,H-14),H+1):
   if (x,z) in outer:
    k='blackstone' if y==H and sin((x+266)/5+z/11)>.2 else 'basalt' if y>=H-4 else 'tuff'
    if y==H-2 and sin(x/6+z/7)>.35:k='smooth_basalt'
   elif y<H-5:k='basalt'
   elif y==H:k='andesite' if -264<=x<=-262 and 2136<=z<=2138 else 'tuff' if sin(x/6+z/8)<.3 else 'smooth_basalt'
   elif y==H-2 and sin(x/9+z/6)>.2:k='terracotta'
   else:k='tuff' if y>=H-3 else 'smooth_basalt'
   add[x,y,z]=k;tags[x,y,z]='outer contiguous volcanic wind rim' if (x,z) in outer else 'climbing plateau and warm strata'
 def put(p,k,t):
  need(p not in old and p[::2] in foot,'authored terrace detail outside native rise')
  add[p]=k;tags[p]=t
 # Actual low ancient retaining-course remnant along the outer slope,
 # not generic pillars; a curved two-tier dressed foundation at the
 # back of the rise leaves the bed and both inner trails open.
 for x,z in ((-266,2134),(-265,2134),(-264,2133),(-263,2133),(-262,2133),(-261,2134),(-260,2135)):
  if (x,z) in inner:
   y0=h[x,z]
   put((x,y0,z),'polished_tuff','weathered old retaining course')
   if x in (-265,-264,-263,-262):put((x,y0+1,z),'tuff_bricks','weathered old retaining course')
 # A single narrow weathered dark/red stratum follows the inside
 # north crescent, no disconnected saturated orange squares.
 for x in range(-271,-258):
  z=min((Z for X,Z in outer if X==x),default=9999)
  if (x,z) in outer:put((x,h[x,z]-2,z),'terracotta' if -266<=x<=-262 else 'smooth_basalt','continuous cooled volcanic stratum')
 roots={p for p in add if any(tuple(a+b for a,b in zip(p,d)) in old for d in D6)}
 seen=set(roots);q=deque(roots)
 while q:
  p=q.popleft()
  for d in D6:
   t=tuple(a+b for a,b in zip(p,d))
   if t in add and t not in seen:seen.add(t);q.append(t)
 need(seen==add.keys() and roots,'unrooted rise '+str(sorted(add.keys()-seen)[:15]))
 return add,h,outer,len(roots),dict(Counter(tags.values()))
def check(old,add,h,outer):
 new=old|add;g0=stance_graph(old);g=stance_graph(new);foot=set(h)
 for origin in (ROAD,WEST,EAST):
  _,before=walk(old,g0,origin);_,after=walk(new,g,origin)
  need(all(after.get(p)==v for p,v in before.items()),'old stance distances changed from '+str(origin)+' '+str([(p,v,after.get(p)) for p,v in before.items() if after.get(p)!=v][:8]))
  need(all(p[::2] in foot for p in after.keys()-before.keys()),'new rise connects previously unreachable old native terrain')
 _,d=walk(new,g,ROAD);_,b=walk(old,g0,ROAD)
 need(BED in d and STAND in d and 40<=d[BED]<=150,'late site not on actual road')
 for x in range(BED[0]-1,BED[0]+2):
  for z in range(BED[2]-1,BED[2]+2):
   need(new.get((x,BED[1]-1,z))=='andesite' and all((x,BED[1]+i,z) not in new for i in range(3)) and (x,BED[1],z) in d,'Bagon bed not clear')
 eye=(STAND[0]+.5,STAND[1]+1.62,STAND[2]+.5);target=(BED[0]+.5,BED[1]+.4,BED[2]+.5)
 need(5<=dist(eye,target)<=10 and first_hit(new,eye,target) is None,'Bagon bed ray occluded')
 _,db=walk(new,g,BED);need(STAND in db,'bed observer disconnected')
 p,n=walk(new,g,STAND,exclude={BED});a=reconstruct(p,WEST)
 p,s=walk(new,g,STAND,exclude={BED}|set(a[1:]));need(EAST in s,'distinct east retreat missing');bpath=reconstruct(p,EAST)
 need(set(a[1:]).isdisjoint(bpath[1:]),'regional retreats merge')
 need(all((x,h[x,z]+1,z) not in d for x,z in outer),'reachable outer cliff rim')
 # No ordinary accessible new stance has a cardinal or diagonal free
 # edge with unsupported drop >3; a solid wall occupying feet/head
 # blocks the approach. This is dry geometry, not class movement QA.
 hazards=[];checked=0
 for x,y,z in d:
  if (x,z) not in foot:continue
  for dx,dz in D8:
   X,Z=x+dx,z+dz;checked+=1
   if any((X,y+i,Z) in new for i in (0,1)):continue
   if not any((X,h0-1,Z) in new for h0 in range(y-3,y+1)):
    hazards.append(((x,y,z),(X,Z)))
 need(not hazards,'accessible unsupported drop '+str(hazards[:12]))
 return {'oldReachableStances':len(b),'newReachableColumns':len({p[::2] for p in d if p[::2] in foot}),'roadToBed':d[BED],'roadToObserver':d[STAND],'bedToObserver':db[STAND],
         'westRetreat':len(a)-1,'eastRetreat':len(bpath)-1,'bed':BED,'observer':STAND,'oldWestTie':WEST,'oldEastTie':EAST,'species':'F064 Bagon L9 review only',
         'rayDistance':round(dist(eye,target),3),'outerRockColumns':len(outer),'outerRimReachable':False,'newReachableEdgeChecks':checked,'unsupportedDropOverThree':len(hazards),'oldDistancesAllThreeOriginsExact':True}
def export(parent,mask,catalog,out,codec):
 need(dig(mask.read_bytes())==MASK and dig(catalog.read_bytes())==CAT,'wrong exact mask/catalog')
 reg={r['id']:r for r in json.loads(catalog.read_text())['registry']};need(reg['F064']['species']=='Bagon' and 'Moltres' in reg['F064']['realms'],'wrong signed Bagon species')
 old=read(parent);m=parse_masks(json.loads(decompress(mask.read_bytes())))['moltres'];add,h,outer,roots,families=shape(old,m);review=check(old,add,h,outer)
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
  review.update({'source':PARENT,'region':REGION,'newNativeColumns':len(h),'addedNativeBlocks':len(add),'rootContacts':roots,'authoredFamilies':families,'changedPackets':sorted(bins),'newPackets':net,'installed':False,'nativeClient':False,'visualApproval':False})
  rec['composition']['kilnwardFinalBagonRiseV3']=review
  with ZipFile(out,'x') as z:
   for n in sorted(rec['regions']):zip_item(z,n,native if n==REGION else base.read(n))
   zip_item(z,'geometry-receipt.json',json.dumps(rec,sort_keys=True).encode()+b'\n');zip_item(z,'README.txt',b'OFF Kilnward final Bagon L9 rocky rise.\n')
  packets={i:cand[i] for i in bins};blob=rebuild(raw,packets);num=sum(len(decode(i,p)) for i,p in packets.items())
  rr={'schema':'origins.world-zero.offline-anvil-receipt.v1','terrain_chunks':len(bins),'dry_blocks':num,'regions':{REGION:{'chunks':len(bins),'dry_blocks':num,'sha256':dig(blob)}}}
  with ZipFile(codec,'x') as z:
   zip_item(z,REGION,blob);zip_item(z,'geometry-receipt.json',json.dumps(rr,sort_keys=True).encode()+b'\n');zip_item(z,'README.txt',b'OFF changed packet native fixture.\n')
 need(dig(out.read_bytes())==CANDIDATE and dig(codec.read_bytes())==CODEC,'exact late rise candidate changed')
 return {'candidate':CANDIDATE,'codec':CODEC,**review}
if __name__=='__main__':
 p=ArgumentParser(description=__doc__)
 for n in ('parent','mask','catalog','out','codec'):p.add_argument(n,type=Path)
 print(json.dumps(export(**vars(p.parse_args())),sort_keys=True,indent=2))
