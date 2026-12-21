"""Stillwing exterior Articuno sculpture rooted on an actual glacial shelf. OFF."""
from argparse import ArgumentParser
from collections import Counter,deque
from hashlib import sha256
from pathlib import Path
from zipfile import ZipFile
import json,sys
ROOT=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(ROOT/p) for p in ('','continental','qa','platform','moltres','articuno')]
from stillwing_rimevault import read,xy,decode,OPTS
from stillwing_thaw_ledger import graph,BIRD,OBS
from stillwing_court import PAD,LOOK,CROWN,PORTAL,OLD,LIP
from stormlee_rainweir import rebuild,encode,zip_item
from galespine_lee_spall import records,payload,first_hit
from offline_anvil import chunk_nbt,parse_chunk
PARENT='f410ab4f2ab4b726e3e6a689b60481e3784541ac33e6ff3b9f28fdd5dbad6d8a'
CANDIDATE='97e30cb05e2407b2fa658300e1dac951315cef37d29e9110fa9e3c0866899bbc'
CODEC='4d2bdf51a41da05f45188cbe027255b713b96b791e1c26c9119915970dfd9223'
SOURCE='3eb6d0b893e9ef471bb2fe505443f0c9c82207d1cfe90e433303e8002259fa7f'
REGION='region/r.-3.-1.mca'
LIMITS=(-1536,-512,-1025,-1)
D6=((1,0,0),(-1,0,0),(0,1,0),(0,-1,0),(0,0,1),(0,0,-1))
EAST=(-1161,116,-502)
# Actual inaccessible glacial shelf lies north of upper old hiking
# ledge. Its top remains beyond one-step reach, with no new path.
FOOTINGS=((-1155,129),(-1154,130),(-1153,131),(-1152,131),(-1151,131),(-1150,130),(-1149,129),(-1148,129))

def need(ok,msg):
 if not ok:raise ValueError(msg)
def dig(b):return sha256(b).hexdigest()
def mat(s):return 'minecraft:'+s

def design(old):
 stands=graph(old);headroom={(x,y+i,z) for x,y,z in stands for i in range(4)}
 tops={}
 for x,y,z in old:tops[x,z]=max(y,tops.get((x,z),-255))
 add={};tags={}
 def put(x,y,z,k,tag):
  p=x,y,z
  need(-1160<=x<=-1137 and -512<=z<=-495 and 110<=y<=143,'sculpture outside exact nearby shelf')
  need(p not in old and p not in headroom,'sculpture intersects old geometry/standing clearance '+str(p))
  add[p]=mat(k);tags[p]=tag
 # Broad rooted carved footing rises only from the existing inaccessible
 # lower shelf; an irregular old rock base supports the dressed cap.
 for x,h in FOOTINGS:
  for z in (-512,-511,-510):
   base=tops.get((x,z),112)
   for y in range(base+1,h+1):
    if y==h:k='calcite'
    elif y>=h-2:k='polished_tuff'
    elif y in (123,126):k='tuff_bricks'
    elif y<=119:k='stone'
    else:k='tuff'
    put(x,y,z,k,'carved frost-stone perch')
 # Two separate pale talons grip the carved pedestal, not a flat glyph.
 for x in (-1153,-1151):
  for z in (-511,-510):
   put(x,132,z,'polished_diorite','Articuno talon')
 # Tapered body in horizontal sections; chest white, upper back ice-blue.
 for y,x0,x1,z0,z1 in ((133,-1153,-1149,-511,-509),(134,-1154,-1148,-512,-508),
                        (135,-1154,-1148,-512,-508),(136,-1153,-1149,-511,-509)):
  for x in range(x0,x1+1):
   for z in range(z0,z1+1):
    k='calcite' if x<=-1152 else 'packed_ice' if y<=135 else 'blue_ice'
    put(x,y,z,k,'sculpted breast and body')
 # Neck bows toward the old east aisle, with an actual beak projection,
 # visible black eye on south face and swept triple crest.
 for y,x0,x1,z0,z1 in ((135,-1155,-1153,-511,-509),(136,-1156,-1153,-511,-509),
                       (137,-1156,-1154,-511,-509),(138,-1155,-1154,-510,-509)):
  for x in range(x0,x1+1):
   for z in range(z0,z1+1):
    put(x,y,z,'packed_ice' if y>=137 else 'calcite','curved neck and head')
 for x,y,z,k in ((-1155,137,-508,'blackstone'),(-1156,136,-509,'polished_diorite'),
                  (-1157,136,-509,'polished_diorite'),(-1158,135,-509,'blue_ice'),(-1157,135,-509,'polished_diorite'),
                  (-1154,139,-510,'blue_ice'),(-1153,139,-510,'blue_ice'),(-1153,140,-510,'packed_ice'),
                  (-1153,138,-509,'packed_ice'),(-1152,138,-509,'blue_ice'),(-1152,139,-509,'blue_ice'),(-1152,140,-509,'packed_ice'),(-1151,139,-509,'blue_ice')):
  put(x,y,z,k,'eye beak and swept crest')
 # South wing fans outward over the old court but far above its signed
 # four-block clearance. Individual depth and feather tips, not a plane.
 WING=((-508,-1152,-1148,135,137),(-507,-1153,-1148,136,138),
       (-506,-1152,-1148,137,139),(-505,-1152,-1149,138,140),
       (-504,-1151,-1148,138,140),(-503,-1151,-1149,139,141),
       (-502,-1150,-1149,139,140),(-501,-1150,-1150,139,139))
 for z,x0,x1,y0,y1 in WING:
  for x in range(x0,x1+1):
   for y in range(y0,y1+1):
    k='calcite' if x==x0 and y==y1 else 'packed_ice' if y>y0 else 'blue_ice'
    put(x,y,z,k,'raised south feather fan')
 # Trailing primary feathers hook eastward from the broad wing.
 for z,x0,x1,y in ((-507,-1148,-1145,135),(-506,-1148,-1144,136),
                   (-505,-1149,-1145,137),(-504,-1148,-1145,137),
                   (-503,-1149,-1147,138),(-502,-1149,-1148,138)):
  for x in range(x0,x1+1):
   put(x,y,z,'blue_ice' if x==x1 else 'packed_ice','separate trailing primaries')
 # The north wing is partly folded skyward against the shelf, creating
 # true asymmetry of a perched bird instead of a wide planar emblem.
 for x,y,z in ((-1151,136,-512),(-1150,136,-512),(-1149,136,-512),(-1148,136,-512),
               (-1151,137,-512),(-1150,137,-512),(-1149,137,-512),(-1148,137,-512),
               (-1150,138,-512),(-1149,138,-512),(-1148,138,-512),(-1149,139,-512),(-1148,139,-512)):
  put(x,y,z,'packed_ice' if y>137 else 'blue_ice','folded north wing')
 # Iconic long Articuno tail from the back of the sculpted torso,
 # tapering east and curling upward, distinct from either wing.
 TAIL=((-1148,134,-510),(-1147,134,-510),(-1147,133,-510),(-1146,133,-510),
       (-1145,133,-510),(-1145,132,-510),(-1144,132,-510),(-1143,132,-510),
       (-1143,131,-510),(-1142,131,-510),(-1141,131,-510),(-1140,131,-510),
       (-1140,131,-509),(-1140,132,-509),(-1139,132,-509),(-1139,133,-509),
       (-1138,133,-509),(-1138,134,-509))
 for i,(x,y,z) in enumerate(TAIL):
  put(x,y,z,'blue_ice' if i%3!=0 else 'packed_ice','long curled tail')
 # Face-contact root audit for every new native block.
 roots={p for p in add if any(tuple(a+b for a,b in zip(p,d)) in old for d in D6)}
 seen=set(roots);q=deque(roots)
 while q:
  p=q.popleft()
  for d in D6:
   t=tuple(a+b for a,b in zip(p,d))
   if t in add and t not in seen:seen.add(t);q.append(t)
 need(seen==add.keys() and roots,'ungrounded sculpture cells '+str(sorted(add.keys()-seen)[:20]))
 world=old|add;after=graph(world)
 need(stands==after,'old native route changed '+str([(p,v,after.get(p)) for p,v in stands.items() if after.get(p)!=v][:12])+' new '+str(sorted(after.keys()-stands.keys())[:12]))
 for x in range(-1178,-1173):
  for z in range(-504,-499):
   need(old[x,115,z]==world[x,115,z] and all((x,y,z) not in world for y in range(116,120)),'protected arrival pad changed')
 def ray(w,f,t):
  return first_hit(w,(f[0]+.5,f[1]+1.62,f[2]+.5),tuple(v+.5 for v in t))
 expected=[(PAD,t) for t in BIRD]+[(f,t) for f,ts in OBS for t in ts]
 need(all(ray(old,f,t)==ray(world,f,t)==t for f,t in expected),'original Articuno altar or lookout ray changed')
 eyes={}
 for name,feet in {'canonicalSpawn':PAD,'eastAisle':EAST,'eastRoad':(-1148,116,-502),'upperRidge':(-1143,117,-504)}.items():
  need(feet in stands,'candidate viewer not actual old standing '+str(feet))
  targets={'beak':(-1158,135,-509),'eye':(-1155,137,-508),'crest':(-1153,140,-510),'wingTip':(-1150,139,-501),'tailTip':(-1138,134,-509)}
  eyes[name]={'feet':feet,'visible':{n:ray(world,feet,t)==t for n,t in targets.items()}}
 return add,{'rootContacts':len(roots),'oldStances':len(stands),'newNativeBlocks':len(add),'authoredFamilies':dict(Counter(tags.values())),'signedOriginalRays':len(expected),'eyeWitnesses':eyes,'allOldVoxelsExact':True,'servicesAndPadExact':True}

def export(parent,out,codec):
 need(dig(parent.read_bytes())==PARENT,'wrong exact final f410 parent')
 with ZipFile(parent) as base:
  raw=base.read(REGION);need(dig(raw)==SOURCE,'wrong exact final Stillwing region')
  prior=records(raw);old=read(prior,LIMITS);add,review=design(old);bins={}
  for (x,y,z),m in add.items():bins.setdefault((x//16)%32+32*((z//16)%32),{})[x%16,y,z%16]=m
  cand=dict(prior)
  for i,delta in sorted(bins.items()):
   p=decode(i,prior[i]) if i in prior else {}
   need(not p.keys()&delta.keys(),'old native block replaced')
   n=chunk_nbt(*xy(i),p|delta,persistent_spruce=True,wetland_plants=True)
   need(parse_chunk(n,*xy(i),**OPTS)==p|delta,'native codec drift')
   cand[i]=encode(n)
  native=rebuild(raw,cand);need(read(records(native),LIMITS)==old|add,'native exact geometry readback drift')
  receipt=json.loads(base.read('geometry-receipt.json'));row=receipt['regions'][REGION]
  count=len(cand)-len(prior);row['dry_blocks']+=len(add);row['chunks']+=count;row['sha256']=dig(native)
  receipt['dry_blocks']+=len(add);receipt['terrain_chunks']+=count
  review.update({'source':PARENT,'region':REGION,'changedPackets':sorted(bins),'newPackets':count,'nativeClient':False,'visualApproval':False,'installed':False})
  receipt['composition']['stillwingExteriorPerch']=review
  with ZipFile(out,'x') as z:
   for n in sorted(receipt['regions']):zip_item(z,n,native if n==REGION else base.read(n))
   zip_item(z,'geometry-receipt.json',json.dumps(receipt,sort_keys=True).encode()+b'\n');zip_item(z,'README.txt',b'OFF Stillwing exterior sculpture review.\n')
  packets={i:cand[i] for i in bins};blob=rebuild(raw,packets);num=sum(len(decode(i,p)) for i,p in packets.items())
  rec={'schema':'origins.world-zero.offline-anvil-receipt.v1','terrain_chunks':len(bins),'dry_blocks':num,'regions':{REGION:{'chunks':len(bins),'dry_blocks':num,'sha256':dig(blob)}}}
  with ZipFile(codec,'x') as z:
   zip_item(z,REGION,blob);zip_item(z,'geometry-receipt.json',json.dumps(rec,sort_keys=True).encode()+b'\n');zip_item(z,'README.txt',b'OFF changed-packet fixture.\n')
 need(dig(out.read_bytes())==CANDIDATE and dig(codec.read_bytes())==CODEC,'exact review archive changed')
 return {'candidate':CANDIDATE,'codec':CODEC,**review}
if __name__=='__main__':
 p=ArgumentParser(description=__doc__)
 for n in ('parent','out','codec'):p.add_argument(n,type=Path)
 print(json.dumps(export(**vars(p.parse_args())),sort_keys=True,indent=2))
