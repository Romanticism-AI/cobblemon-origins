"""Stillwing grand perched Rimebird, exact Emberwell Flamebird V2 successor. OFF."""
from argparse import ArgumentParser
from collections import Counter,deque
from gzip import decompress
from hashlib import sha256
from pathlib import Path
from zipfile import ZipFile
import json,sys
ROOT=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(ROOT/p) for p in ('','continental','qa','platform','moltres','wildlife','articuno')]
from stillwing_rimevault import read,xy,decode,OPTS
from stillwing_thaw_ledger import graph,BIRD,OBS
from stillwing_court import PAD,LOOK,CROWN,PORTAL,OLD,LIP
from galespine_lee_spall import records,payload,first_hit
from stormlee_rainweir import rebuild,encode,zip_item
from sparse_world import parse_masks
from offline_anvil import chunk_nbt,parse_chunk
PARENT='b4b96dfab951287ed2c6e4c68cd1a9d0e243102967c6bafe33b51ac81813e35b'
SOURCE='3eb6d0b893e9ef471bb2fe505443f0c9c82207d1cfe90e433303e8002259fa7f'
MASK='6b1c4fc1ea08f957619ded766040073577c012febd0fca04af5c1bf21ea71658'
REGION='region/r.-3.-1.mca';LIMITS=(-1536,-512,-1025,-1)
D6=((1,0,0),(-1,0,0),(0,1,0),(0,-1,0),(0,0,1),(0,0,-1))
def need(v,m):
 if not v:raise ValueError(m)
def dig(v):return sha256(v).hexdigest()
def mat(s):return 'minecraft:'+s
def inside(x,y,poly):
 k=False
 for (a,b),(c,d) in zip(poly,poly[1:]+poly[:1]):
  if (b>y)!=(d>y) and x<(c-a)*(y-b)/(d-b)+a:k=not k
 return k
# Real asymmetric feather sections. Northern (first) wing rises in
# an open extended fan, southern wing is partly lowered/folded.
# Coordinates are horizontal Z/elevation; front depth varies in X.
NORTH=(
 ([(-489,134),(-495,138),(-499,142),(-502,146),(-504,145),(-504,141),(-501,138),(-496,135),(-490,132)],(-502,145),-1150),
 ([(-489,133),(-496,136),(-502,140),(-506,141),(-508,139),(-505,136),(-501,133),(-495,132),(-490,131)],(-507,139),-1151),
 ([(-489,132),(-496,133),(-501,135),(-506,134),(-508,132),(-504,130),(-498,130),(-491,130)],(-507,132),-1149),
)
SOUTH=(
 ([(-485,134),(-479,137),(-475,139),(-471,139),(-470,137),(-473,134),(-479,132),(-484,132)],(-471,138),-1150),
 ([(-485,133),(-478,134),(-473,135),(-469,134),(-468,132),(-472,130),(-478,130),(-485,131)],(-469,133),-1152),
 ([(-486,132),(-479,131),(-474,130),(-472,128),(-475,127),(-480,128),(-486,130)],(-473,128),-1151),
)
def design(old,mask):
 stands=graph(old);headroom={(x,y+i,z) for x,y,z in stands for i in range(4)}
 top={}
 for x,y,z in old:top[x,z]=max(y,top.get((x,z),-255))
 out=dict(old);tags={}
 def put(p,k,t,native=False):
  if not native:p=p[0]+1,p[1],p[2]+7
  x,y,z=p
  need(-1161<=x<=-1126 and -511<=z<=-458 and 109<=y<=148,'out of exact glacial perch '+str(p))
  need(mask.get((x//16,z//16),(0,)*16)[z%16]&(1<<(x%16)),'outside signed Articuno reserve')
  if p in old:return
  need(p not in headroom,'new sculpt intersects old protected four-layer stance '+str(p))
  out[p]=mat(k);tags[p]=t
 # Carve a narrow irregular frost altar from the actual disconnected
 # southern glacial shoulder. No new foot access; old east procession
 # and upper side service terraces remain exactly as authored.
 for z in range(-490,-483):
  for x in range(-1155,-1143):
   d=abs(x+1150)+max(0,abs(z+487)-1)
   if d>6:continue
   need((x+1,top.get((x+1,z+7),-999)+1,z+7) not in stands,'old foot blocks sculpture')
   H=123 if d>=5 else 125 if d>=3 else 127
   for y in range(max(110,top.get((x+1,z+7),112)+1),H+1):
    k='stone' if y<H-5 else 'tuff' if y<H-3 else 'polished_tuff' if y<H-1 else 'calcite'
    if d>=4 and y==H-2:k='packed_ice'
    if d>=4 and y==H-3:k='blue_ice'
    put((x,y,z),k,'hewn icy ledge altar and glacial stratum')
 # Natural narrow embedded crystal vein tied into old cliff cap,
 # not a detached luminous pillar or another decorative wall relief.
 for x,z,H in ((-1154,-489,128),(-1155,-488,126),(-1146,-485,128),(-1145,-485,126)):
  base=top.get((x+1,z+7),114)
  for y in range(base+1,H+1):
   put((x,y,z),'packed_ice' if y<H else 'blue_ice','cold ledge ice crystal shoulder')
 # Two bent talons lock into the carved cap and connect to the deep
 # body. Pale stone feet with darker individual hooked toes.
 for sign in (-1,1):
  z=-487+sign
  for x in (-1150,-1149):
   for y in range(127,130):put((x,y,z),'polished_diorite','bent frosted talon')
  for i in (-1,0,1):
   put((-1151,127,z+i),'calcite' if i==0 else 'andesite','individual hooked toe')
 # Deep rounded breast and blue shoulder. Horizontal ellipse sections
 # create a volume visible from actual exterior route, not a face glyph.
 BODY={129:(2,2),130:(3,3),131:(4,3),132:(4,4),133:(4,3),134:(3,3),135:(2,2)}
 for y,(rx,rz) in BODY.items():
  for x in range(-1149-rx,-1148+rx):
   for z in range(-487-rz,-486+rz):
    if ((x+1149)/rx)**2+((z+487)/rz)**2>1.16:continue
    k='packed_ice' if x<=-1150 else 'blue_ice'
    if abs(z+487)>=3 or x>=-1147:k='cyan_terracotta'
    if x<=-1152 and abs(z+487)<=1:k='calcite'
    if x==-1151 and y>=132 and abs(z+487)<=1:k='packed_ice'
    put((x,y,z),k,'deep pale breast and blue back')
 # Real 3D individually stepped feather fans: pale leading front,
 # ice-blue dark trailing edge, separate depth rather than flat icon.
 for label,blades in (('north',NORTH),('south',SOUTH)):
  for i,(poly,tip,x0) in reversed(tuple(enumerate(blades))):
   for z in range(min(p[0] for p in poly),max(p[0] for p in poly)+1):
    for y in range(127,147):
     if not inside(z+.5,y+.5,poly):continue
     d=abs(z+487);front=x0+max(0,(d-9)//6)
     low=not inside(z+.5,y-.65,poly);high=not inside(z+.5,y+1.5,poly)
     distal=abs(z-tip[0])+abs(y-tip[1])<=2
     depth=4 if d<9 else 3 if d<16 else 2
     for x in range(front,front+depth):
      k='cyan_terracotta' if low and x>=front+1 else 'blue_ice' if low or x>=front+1 else 'packed_ice'
      if high or distal:k='calcite' if x==front and d<=15 else 'packed_ice'
      if not(low or high or distal) and d>=12 and x==front:k='blue_ice'
      put((x,y,z),k,label+' individually carved ice feather '+str(i+1))
     if not(low or high or distal) and 7<=d<=13:
      put((front-1,y,z),'packed_ice',label+' raised icy vane '+str(i+1))
 for z in range(-494,-480):
  for y in (132,133):
   for x in (-1150,-1149,-1148):
    put((x,y,z),'cyan_terracotta' if y==132 else 'blue_ice','continuous dark-blue shoulder joint')
 # Gentle swept neck toward the west/north side, one lateral eye,
 # short pale pointed beak. Crown is three distinctly swept ice quills.
 for y,x0,x1,z0,z1 in ((133,-1152,-1149,-490,-486),(134,-1153,-1150,-491,-487),
                       (135,-1154,-1151,-491,-488),(136,-1154,-1151,-491,-488),
                       (137,-1153,-1151,-490,-488)):
  for x in range(x0,x1+1):
   for z in range(z0,z1+1):put((x,y,z),'packed_ice' if x>=-1152 else 'calcite','curved elegant neck and head')
 put((-1155,136,-490),'blackstone','single lateral eye')
 for x,y,z in ((-1155,135,-491),(-1156,135,-492),(-1157,135,-492),(-1155,134,-491)):
  put((x,y,z),'polished_diorite','short icy beak')
 for i,blade in enumerate((((-1152,137,-489),(-1151,138,-490),(-1150,140,-490),(-1149,141,-490)),
                           ((-1152,138,-489),(-1151,139,-489),(-1150,141,-489),(-1149,142,-489)),
                           ((-1151,137,-488),(-1150,138,-487),(-1149,139,-487),(-1148,140,-487)))):
  for j,(x,y,z) in enumerate(blade):
   put((x,y,z),'blue_ice' if j<=1 else 'packed_ice','swept crown quill '+str(i+1))
 # Characteristic long ribbon tail curves down and east then curls
 # back above exterior glacial aisle, entirely above clearance.
 tail=((-1146,131,-486),(-1145,130,-485),(-1144,129,-484),
       (-1143,128,-483),(-1142,127,-482),(-1140,127,-481),
       (-1138,127,-480),(-1136,127,-480),(-1134,128,-479),
       (-1133,129,-478),(-1132,130,-478),(-1131,131,-479))
 for i,(x,y,z) in enumerate(tail):
  for X in (x,x+1 if i in (5,6,7,8) else x):
   for Y in (y,y+1):
    for Z in (z,z+1):
     put((X,Y,Z),'blue_ice' if Y==y else 'packed_ice','long flowing curled blue tail')
 # Add only short face joints needed to keep curved diagonals
 # and slender crest/feather blades physically grounded.
 add=out.keys()-old.keys();roots={p for p in add if any(tuple(a+b for a,b in zip(p,d)) in old for d in D6)}
 seen=set(roots);q=deque(roots)
 def flood(q):
  while q:
   p=q.popleft()
   for d in D6:
    t=tuple(a+b for a,b in zip(p,d))
    if t in add and t not in seen:seen.add(t);q.append(t)
 flood(q);pending=set(add-seen);bridges=0
 while pending:
  near=None
  for p in sorted(pending):
   if p[1]<127:continue
   for n in (2,3):
    for dx in range(-n,n+1):
     for dy in range(-n,n+1):
      for dz in range(-n,n+1):
       if abs(dx)+abs(dy)+abs(dz)!=n:continue
       t=p[0]+dx,p[1]+dy,p[2]+dz
       if t in seen:near=(p,t);break
      if near:break
     if near:break
    if near:break
   if near:break
  need(near is not None,'ungrounded ice sculpture '+str(sorted(pending)[:30]))
  p,t=near;u=list(p)
  for i in (0,1,2):
   while u[i]!=t[i]:
    u[i]+=1 if u[i]<t[i] else -1;v=tuple(u)
    if v!=t and v not in out:put(v,'packed_ice','short physical feather joint',native=True);bridges+=1;seen.add(v);add=out.keys()-old.keys()
  q=deque([p]);seen.add(p);flood(q);pending=set(add-seen)
 need(bridges<=80,'excessive sculpt joint filler')
 # Material hierarchy of the actual old east wind gate. Preserve
 # signed three Articuno datum cells and all collision; no generated
 # tower or flat bird glyph. Vertical ashlar piers and cold arch ribbon
 # replace exposed generic tuff and pale stone surfaces only.
 sacred=set(BIRD)|{t for f,ts in OBS for t in ts}
 for p,k in old.items():
  x,y,z=p
  if p in sacred or not(-1164<=x<=-1161 and -510<=z<=-493 and 118<=y<=128):continue
  if (x-1,y,z) in old:continue
  if k not in {mat('tuff'),mat('andesite'),mat('calcite'),mat('polished_tuff'),mat('stone')}:continue
  if y<=121 and z in (-509,-507,-497,-495):v='tuff_bricks'
  elif y==122 or y==126:v='polished_tuff'
  elif y>=124 and z not in (-503,-502,-501):v='blue_ice' if y==125 else 'calcite'
  else:continue
  if old[p]!=mat(v):
   out[p]=mat(v);tags[p]='dressed old rime gate ashlar and ice ribbon'
 after=graph(out)
 need(stands==after,'old native walk changed '+str([(p,v,after.get(p)) for p,v in stands.items() if after.get(p)!=v][:12])+' new '+str(sorted(after.keys()-stands.keys())[:18]))
 for x in range(-1178,-1173):
  for z in range(-504,-499):
   need(old[x,115,z]==out[x,115,z] and all((x,y,z) not in out for y in range(116,120)),'old birth pad changed')
 def ray(w,f,t):return first_hit(w,(f[0]+.5,f[1]+1.62,f[2]+.5),tuple(v+.5 for v in t))
 expected=[(PAD,t) for t in BIRD]+[(f,t) for f,ts in OBS for t in ts]
 need(all(ray(old,f,t)==ray(out,f,t)==t for f,t in expected),'original altar/lookout ray changed')
 foci={k:(x+1,y,z+7) for k,(x,y,z) in {'eye':(-1155,136,-490),'beak':(-1157,135,-492),'crest':(-1149,142,-489),'northWing':(-1150,142,-501),'southWing':(-1150,137,-474),'tail':(-1131,132,-479)}.items()}
 observations={}
 for name,feet in {'spawn':PAD,'southTurn':(-1177,116,-499),'westApproach':(-1189,116,-508),'eastExterior':(-1135,111,-482)}.items():
  if feet not in stands:continue
  observations[name]={'feet':feet,'visible':{k:ray(out,feet,t)==t for k,t in foci.items()}}
 edits={p for p in old.keys()|out.keys() if old.get(p)!=out.get(p)}
 replacements={p for p in edits if p in old}
 need(all(-1164<=x<=-1161 and -510<=z<=-493 and 118<=y<=128 for x,y,z in replacements),'changed old block outside designed portal facade')
 return out,edits,{'newNativeBlocks':len(add),'materialReplacements':len(replacements),'rootContacts':len(roots),'oldStances':len(stands),'newStances':0,'oldOccupiedExact':True,'signedOldMaterialExact':True,'protectedPad':True,'originalAltarAndLookoutRays':len(expected),'oldServiceDistances':{str(f):stands[f] for f in (PAD,LOOK,CROWN,PORTAL,OLD,LIP)},'authoredFamilies':dict(Counter(tags[p] for p in add)),'observations':observations}
def export(parent,mask,out,codec):
 need(dig(parent.read_bytes())==PARENT and dig(mask.read_bytes())==MASK,'wrong exact Flamebird V2/mask')
 with ZipFile(parent) as base:
  raw=base.read(REGION);need(dig(raw)==SOURCE,'wrong exact Stillwing region')
  prior=records(raw);old=read(prior,LIMITS);m=parse_masks(json.loads(decompress(mask.read_bytes())))['articuno'];new,edits,review=design(old,m)
  bins={((x//16)%32)+32*((z//16)%32) for x,y,z in edits};cand=dict(prior)
  for i in sorted(bins):
   cx,cz=xy(i);changed={(x%16,y,z%16):v for (x,y,z),v in new.items() if x//16==cx and z//16==cz}
   n=chunk_nbt(cx,cz,changed,persistent_spruce=True,wetland_plants=True)
   need(parse_chunk(n,cx,cz,**OPTS)==changed,'native codec drift');cand[i]=encode(n)
  native=rebuild(raw,cand);need(read(records(native),LIMITS)==new,'native replay drift')
  rec=json.loads(base.read('geometry-receipt.json'));r=rec['regions'][REGION];net=len(new)-len(old);cn=len(cand)-len(prior)
  r['dry_blocks']+=net;r['sha256']=dig(native);r['chunks']+=cn;rec['dry_blocks']+=net;rec['terrain_chunks']+=cn
  review.update({'source':PARENT,'region':REGION,'changedPackets':sorted(bins),'newPackets':cn,'nativeClient':False,'visualApproval':False,'installed':False})
  rec['composition']['stillwingRimebirdMonumentV2']=review
  with ZipFile(out,'x') as z:
   for n in sorted(rec['regions']):zip_item(z,n,native if n==REGION else base.read(n))
   zip_item(z,'geometry-receipt.json',json.dumps(rec,sort_keys=True).encode()+b'\n');zip_item(z,'README.txt',b'OFF Stillwing grand perched Rimebird.\n')
  packets={i:cand[i] for i in bins};blob=rebuild(raw,packets);count=sum(len(decode(i,p)) for i,p in packets.items())
  rr={'schema':'origins.world-zero.offline-anvil-receipt.v1','terrain_chunks':len(bins),'dry_blocks':count,'regions':{REGION:{'chunks':len(bins),'dry_blocks':count,'sha256':dig(blob)}}}
  with ZipFile(codec,'x') as z:
   zip_item(z,REGION,blob);zip_item(z,'geometry-receipt.json',json.dumps(rr,sort_keys=True).encode()+b'\n');zip_item(z,'README.txt',b'OFF changed native packet fixture.\n')
 return {'candidate':dig(out.read_bytes()),'codec':dig(codec.read_bytes()),**review}
if __name__=='__main__':
 p=ArgumentParser(description=__doc__)
 for n in ('parent','mask','out','codec'):p.add_argument(n,type=Path)
 print(json.dumps(export(**vars(p.parse_args())),sort_keys=True,indent=2))
