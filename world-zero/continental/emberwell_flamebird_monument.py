"""Emberwell carved flamebird and ash brazier, exact Stormlee V4 successor. OFF."""
from argparse import ArgumentParser
from collections import Counter,deque
from gzip import decompress
from hashlib import sha256
from pathlib import Path
from zipfile import ZipFile
import json,sys
ROOT=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(ROOT/p) for p in ('','continental','qa','platform','moltres','wildlife')]
from galespine_lee_spall import records,payload,first_hit
from stormlee_rainweir import rebuild,encode,zip_item
from sparse_world import parse_masks
from offline_anvil import chunk_nbt,parse_chunk
from emberwell_cistern_throat import exact_walk
from moltres.emberwell_firecrest import VIEWS,OBSERVERS
PARENT='57983821226b464980baa80af97886327d7f9cf308b37cc00ebd014dc989351e'
SOURCE='dc897bef0973da669a406ec7e4f9c13581b2d98881e7a4d09fde6345d62053f7'
MASK='6b1c4fc1ea08f957619ded766040073577c012febd0fca04af5c1bf21ea71658'
REGION='region/r.-2.1.mca';OPTS=dict(persistent_spruce=True,wetland_plants=True,cook_plants=True,extra_dry={'moss_block'})
HOME=(-896,104,673);EYE=(-895.5,105.62,673.5)
SERVICES=((-896,101,640),(-896,98,614),(-896,104,690),(-905,104,682),(-879,104,673),(-883,104,665))
D6=((1,0,0),(-1,0,0),(0,1,0),(0,-1,0),(0,0,1),(0,0,-1))
def need(v,m):
 if not v:raise ValueError(m)
def dig(v):return sha256(v).hexdigest()
def mat(s):return 'minecraft:'+s
def coords(i):return -64+i%32,32+i//32
def decode(i,p):return parse_chunk(payload(p),*coords(i),**OPTS)
def load(r):
 w={}
 for i,p in r.items():
  cx,cz=coords(i)
  for (x,y,z),v in decode(i,p).items():w[cx*16+x,y,cz*16+z]=v
 return w
def inside(x,y,poly):
 k=False
 for (a,b),(c,d) in zip(poly,poly[1:]+poly[:1]):
  if (b>y)!=(d>y) and x<(c-a)*(y-b)/(d-b)+a:k=not k
 return k
# Hand-laid flame feather outlines, flowing curved/rounded tongues
# unlike the sharp mechanical Zapdos primary blades. Different depth/
# widths and individual heat-tinted ridges in their own volumes.
WEST=(
 ([(-899,121),(-904,123),(-908,126),(-910,129),(-913,128),(-913,125),(-916,124),(-915,121),(-908,120),(-901,118)],(-913,128),705),
 ([(-900,119),(-906,121),(-912,123),(-916,123),(-919,125),(-920,122),(-918,119),(-913,118),(-907,117),(-900,117)],(-919,124),703),
 ([(-899,118),(-905,119),(-910,117),(-915,119),(-917,116),(-913,114),(-906,115),(-900,116)],(-916,116),701),
)
EAST=(
 ([(-893,121),(-888,123),(-885,126),(-884,130),(-881,131),(-880,127),(-877,126),(-878,122),(-885,120),(-891,118)],(-881,130),706),
 ([(-892,119),(-886,121),(-880,124),(-876,124),(-873,126),(-872,123),(-874,120),(-879,119),(-886,117),(-892,117)],(-873,125),704),
 ([(-893,118),(-887,119),(-882,117),(-878,118),(-876,116),(-880,114),(-886,115),(-892,116)],(-877,116),702),
)
def design(old,mask):
 out=dict(old);tags={}
 def put(p,k,t):
  x,y,z=p
  need(-924<=x<=-868 and 99<=y<=133 and 694<=z<=719,'outside flamebird rear crest '+str(p))
  need(mask.get((x//16,z//16),(0,)*16)[z%16]&(1<<(x%16)),'outside signed Moltres reserve')
  if p in old:return
  out[p]=mat(k);tags[p]=t
 # A real stepped closed ash brazier on the old rear ridge: dark
 # basalt feet, octagonal dressed collar and copper-rich heat bands.
 # Existing front Firecrest and original cistern/well remain untouched.
 for z in range(700,716):
  for x in range(-906,-885):
   d=abs(x+896)+max(0,abs(z-707)-2)
   if d>10:continue
   H=111 if d>=8 else 113 if d>=5 else 115 if d>=3 else 116
   for y in range(99,H+1):
    k='basalt' if y<107 else 'blackstone' if y in (107,H-1) else 'polished_tuff' if y==H else 'tuff_bricks'
    if y==H and d in (5,8):k='copper_block'
    put((x,y,z),k,'faceted ash brazier pedestal')
 # Distinct decorative brazier crown, embedded glowing-color ceramic
 # bands only; no lava, fire blocks, lights, heat behavior or resources.
 for z in range(703,712):
  for x in range(-902,-889):
   d=abs(x+896)+max(0,abs(z-707)-1)
   if 4<=d<=6:
    put((x,114,z),'terracotta','ceramic brazier collar')
    if d==4:put((x,115,z),'copper_block','copper heat-channel ring')
 # Two slanted feet and narrow talons around the rear upper collar;
 # feet connect the true sculpted volume to existing rock.
 for sign in (-1,1):
  x=-896+2*sign
  for y in range(116,120):
   for z in (706,707):put((x,y,z),'terracotta' if y==116 else 'copper_block','flamebird bent leg')
  for sx in (-1,0,1):
   put((x+sx,116,705),'blackstone','curved dark talon')
 # Deep slender body with flared shoulder root and rounded breast.
 layers={117:(2,2),118:(3,3),119:(4,3),120:(4,4),121:(4,4),122:(3,3),123:(2,3),124:(2,2)}
 for y,(rx,rz) in layers.items():
  for x in range(-896-rx,-895+rx):
   for z in range(707-rz,708+rz):
    if ((x+896)/rx)**2+((z-707)/rz)**2>1.18:continue
    k='yellow_terracotta' if z<=706 else 'copper_block'
    if abs(x+896)>=3 or y<=118:k='terracotta'
    if z<=705 and y>=120 and abs(x+896)<=1:k='yellow_terracotta'
    put((x,y,z),k,'sculpted flamebird breast')
 # Flame-feather volumes branch from shoulder layers at different
 # depths. Curved tongues use warm ochre/copper/red contour, not
 # uniformly yellow triangles or Zapdos dark lightning tips.
 for sign,data in ((-1,WEST),(1,EAST)):
  for i,(poly,tip,z0) in reversed(tuple(enumerate(data))):
   for x in range(min(p[0] for p in poly),max(p[0] for p in poly)+1):
    for y in range(114,132):
     if not inside(x+.5,y+.5,poly):continue
     d=abs(x+896);front=z0+max(0,(d-10)//7)
     low=not inside(x+.5,y-.65,poly);hi=not inside(x+.5,y+1.5,poly)
     distal=abs(x-tip[0])+abs(y-tip[1])<=3
     depth=4 if d<10 else 3 if d<17 else 2
     for z in range(front,front+depth):
      k='terracotta' if low or z>front+1 else 'copper_block' if hi or distal else 'yellow_terracotta'
      if distal and z==front:k='yellow_terracotta'
      put((x,y,z),k,('west' if sign<0 else 'east')+' curved flame primary '+str(i+1))
     if not (hi or low or distal) and 8<=d<=14:
      put((x,y,front-1),'yellow_terracotta',('west' if sign<0 else 'east')+' raised warm vane '+str(i+1))
 # Robust shoulder overlap, visible copper/terracotta instead of
 # bare central shafts. Connect both wing volumes into the deep body.
 for x in range(-902,-889):
  for y in (119,120):
   for z in (705,706,707):
    put((x,y,z),'terracotta' if y==119 else 'copper_block','continuous deep flame shoulder')
 # Narrow curving neck, head elegantly turned west. One lateral
 # black eye, short tapered bronze beak; a rising swept flame crest.
 for y,lo,hi,za,zb in ((123,-898,-895,704,708),(124,-899,-896,704,707),
                       (125,-900,-896,704,706),(126,-900,-897,704,706)):
  for x in range(lo,hi+1):
   for z in range(za,zb+1):put((x,y,z),'yellow_terracotta' if z==za else 'copper_block','curved neck and side head')
 put((-899,125,703),'blackstone','single lateral eye')
 for p in ((-901,125,704),(-902,125,704),(-903,125,704),(-901,124,704)):
  put(p,'copper_block' if p[0]>-903 else 'yellow_terracotta','short tapered bill')
 for x,y,z in ((-897,127,705),(-896,128,705),(-895,129,706),(-894,130,706),(-894,131,706),
             (-896,127,706),(-895,128,707),(-894,129,707),(-893,130,707),(-892,131,708)):
  put((x,y,z),'yellow_terracotta' if y>=129 else 'terracotta','swept flame crest')
 # Long flowing tail, curved away from original relief into a
 # distinct descending red/gold plume. Front side left tip ends high
 # behind old relief so no original Firecrest ray is disturbed.
 tail=((-899,119,709),(-900,118,710),(-902,117,711),(-904,116,712),(-906,116,712),
       (-908,115,711),(-910,115,710),(-911,116,709),(-912,117,708),(-913,118,707))
 for i,(x,y,z) in enumerate(tail):
  for Y in (y,y+1):
   for Z in (z,z+1):
    put((x,Y,Z),'terracotta' if Z==z+1 else 'copper_block' if Y==y else 'yellow_terracotta','curved descending flame tail')
 # Connect only short sculpted diagonal feather joints by actual
 # face chains. Never permit isolated voxels or long artificial spars.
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
   if p[1]<114:continue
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
  need(near is not None,'unrooted sculpted fire feature '+str(sorted(pending)[:30]))
  p,t=near;u=list(p)
  for i in (2,1,0):
   while u[i]!=t[i]:
    u[i]+=1 if u[i]<t[i] else -1;v=tuple(u)
    if v!=t and v not in out:
     put(v,'terracotta','short face-connected flame joint');bridges+=1;seen.add(v);add=out.keys()-old.keys()
  q=deque([p]);seen.add(p);flood(q);pending=set(add-seen)
 need(bridges<=90,'excessive flame geometry filler')
 before=exact_walk(old);after=exact_walk(out)
 need(before==after,'old Emberwell dry stance graph changed '+str([(p,v,after.get(p)) for p,v in before.items() if after.get(p)!=v][:12])+' new '+str(sorted(after.keys()-before.keys())[:18]))
 for x in range(-898,-893):
  for z in range(671,676):
   need(old[x,103,z]==out[x,103,z] and all((x,y,z) not in out for y in range(104,108)),'birth pad changed')
 for f in OBSERVERS:
  eye=(f[0]+.5,f[1]+1.62,f[2]+.5)
  for t in VIEWS.values():need(first_hit(old,eye,tuple(v+.5 for v in t))==first_hit(out,eye,tuple(v+.5 for v in t))==t,'old Firecrest ray changed '+str(t))
 # Candidate new sculpt witness rays recorded honestly.
 FOCI={'head':(-899,125,703),'beak':(-903,125,704),'leftFlame':(-913,126,705),'rightFlame':(-880,127,706),'crest':(-894,131,706)}
 obs={}
 for name,f in {'spawn':HOME,'northApproach':(-896,104,665),'sideService':(-883,104,665)}.items():
  if f not in before:continue
  eye=(f[0]+.5,f[1]+1.62,f[2]+.5)
  obs[name]={k:{'at':p,'visible':p in out and first_hit(out,eye,tuple(v+.5 for v in p))==p} for k,p in FOCI.items()}
 return out,set(add),{'newNativeBlocks':len(add),'rootContacts':len(roots),'oldStances':len(before),'newStances':0,'oldMaterialsPreserved':True,'oldServiceDistances':{str(p):before[p] for p in SERVICES},'originalFirecrestRays':6,'protectedSpawn':True,'authoredFamilies':dict(Counter(tags[p] for p in add)),'observations':obs}
def export(parent,mask,out,codec):
 need(dig(parent.read_bytes())==PARENT and dig(mask.read_bytes())==MASK,'wrong exact V4/mask')
 with ZipFile(parent) as base:
  raw=base.read(REGION);need(dig(raw)==SOURCE,'wrong exact Emberwell native region')
  prior=records(raw);old=load(prior);m=parse_masks(json.loads(decompress(mask.read_bytes())))['moltres'];new,edits,review=design(old,m)
  bins={((x//16)%32)+32*((z//16)%32) for x,y,z in edits};cand=dict(prior)
  for i in sorted(bins):
   cx,cz=coords(i);changed={(x%16,y,z%16):v for (x,y,z),v in new.items() if x//16==cx and z//16==cz}
   n=chunk_nbt(cx,cz,changed,persistent_spruce=True,wetland_plants=True,cook_plants=True)
   need(parse_chunk(n,cx,cz,**OPTS)==changed,'native codec drift');cand[i]=encode(n)
  native=rebuild(raw,cand);need(load(records(native))==new,'native replay drift')
  rec=json.loads(base.read('geometry-receipt.json'));r=rec['regions'][REGION];net=len(new)-len(old);cn=len(cand)-len(prior)
  r['dry_blocks']+=net;r['sha256']=dig(native);r['chunks']+=cn;rec['dry_blocks']+=net;rec['terrain_chunks']+=cn
  review.update({'source':PARENT,'region':REGION,'changedPackets':sorted(bins),'newPackets':cn,'nativeClient':False,'visualApproval':False,'installed':False})
  rec['composition']['emberwellFlamebirdMonument']=review
  with ZipFile(out,'x') as z:
   for n in sorted(rec['regions']):zip_item(z,n,native if n==REGION else base.read(n))
   zip_item(z,'geometry-receipt.json',json.dumps(rec,sort_keys=True).encode()+b'\n');zip_item(z,'README.txt',b'OFF Emberwell carved flamebird.\n')
  packets={i:cand[i] for i in bins};blob=rebuild(raw,packets);count=sum(len(decode(i,p)) for i,p in packets.items())
  rr={'schema':'origins.world-zero.offline-anvil-receipt.v1','terrain_chunks':len(bins),'dry_blocks':count,'regions':{REGION:{'chunks':len(bins),'dry_blocks':count,'sha256':dig(blob)}}}
  with ZipFile(codec,'x') as z:
   zip_item(z,REGION,blob);zip_item(z,'geometry-receipt.json',json.dumps(rr,sort_keys=True).encode()+b'\n');zip_item(z,'README.txt',b'OFF changed native packet fixture.\n')
 return {'candidate':dig(out.read_bytes()),'codec':dig(codec.read_bytes()),**review}
if __name__=='__main__':
 p=ArgumentParser(description=__doc__)
 for n in ('parent','mask','out','codec'):p.add_argument(n,type=Path)
 print(json.dumps(export(**vars(p.parse_args())),sort_keys=True,indent=2))
