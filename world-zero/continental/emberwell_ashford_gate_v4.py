"""Emberwell Ashford Gate, supported approach and masonry stress ribs. Review only."""
from argparse import ArgumentParser
from pathlib import Path
from zipfile import ZipFile
from collections import deque,Counter
from hashlib import sha256
from math import sin,cos,exp,hypot
import gzip,json,sys
ROOT=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(ROOT),str(ROOT/'continental'),str(ROOT/'qa'),str(ROOT/'platform')]
from windfold_tread_review import load
from windfold_stormfern_survey import walking,clear,standable
from sparse_world import parse_masks
from zapdos_windfold_grove import tree
from zapdos_ecological_surface import encode,rebuild_region,zip_item
from galespine_lee_spall import records,payload
from offline_anvil import parse_chunk,chunk_nbt
PARENT='d91bfa61150d6d390eda8f228207c7bc9e2f52163c6bc4ae28cb57081019e8af'
MASK='6b1c4fc1ea08f957619ded766040073577c012febd0fca04af5c1bf21ea71658'
SOURCE='f1d8d013a0f95612394db40b9cd7c6ca535a02636f01851f8e486c312209da80'
REGION='region/r.-2.1.mca'
BOX=(-958,590,-836,724)
def digest(data):return sha256(data).hexdigest()
def require(cond,msg):
    if not cond:raise ValueError(msg)

D4=((-1,0),(1,0),(0,-1),(0,1))
D6=((-1,0,0),(1,0,0),(0,-1,0),(0,1,0),(0,0,-1),(0,0,1))
PAD=(-896,104,673);GATE=(-896,101,640);TURN=(-896,104,665)
WELL=(-896,104,690);LOOK=(-883,104,665)
ARCH={0:111,1:111,2:110,3:109,4:108,5:107}
# Exterior support curls as the roadway narrows going away from court.
WEST=((631,-921,-902,97),(639,-921,-903,99),(646,-919,-903,100),(652,-918,-904,101),(660,-914,-907,101))
EAST=((629,-890,-875,96),(637,-889,-873,98),(644,-889,-873,99),(651,-888,-877,100),(659,-885,-880,101))
def design(w,M):
 H={};out={};tags={};paint={}
 protected={(x,y+i,z) for x,y,z in browse(w,PAD) for i in range(3)}
 for x,y,z in w:H[x,z]=max(y,H.get((x,z),-255))
 def put(x,y,z,m,group):
  p=x,y,z
  if p in w or p in protected:return
  require(bool(M.get((x//16,z//16),(0,)*16)[z%16]&(1<<(x%16))),'Added block outside ownership')
  out[p]='minecraft:'+m;tags[p]=group
 def between(profile,side):
  loc={}
  for A,B in zip(profile,profile[1:]):
   for z in range(A[0],B[0]+(B==profile[-1])):
    t=(z-A[0])/(B[0]-A[0]);L,U,top=[round(a+(b-a)*t) for a,b in zip(A[1:],B[1:])]
    for x in range(L,U+1):
     if (x,z) in H:continue
     near=U-x if side<0 else x-L;outer=x-L if side<0 else U-x;along=abs(z-645)
     cap=top-max(0,(near-3)//3)-max(0,(2-outer))-max(0,(along-9)//4)
     cap+=1 if 4<near<9 and 635<z<645 else 0
     adjacent=[H[x+i,z+j] for i,j in D4 if (x+i,z+j) in H]
     if adjacent:cap=min(cap,min(adjacent)-2)
     for y in range(86,cap+1):
      m=('andesite' if y==cap and near>4 else 'tuff' if y>=cap-1 and (near+z//4)%6>3 else 'basalt')
      put(x,y,z,m,'rooted ash shoulders')
     loc[x,z]=cap
  return loc
 ground=between(WEST,-1)|between(EAST,1)
 # The north road goes through a volcanic saddle rather than towards
 # empty air immediately beyond the arch. Two differently shaped lavas
 # are rooted against the lowered road, tapering onto a cool ash fan.
 for z in range(604,643):
  d=z-620
  for x in range(-937,-855):
   if (x,z) in H:continue
   cx=-896+round((620-z)*.16)
   gap=abs(x-cx)
   west=12.1*exp(-((x+913-.22*d)/9.4)**2-(d/13.8)**2)
   east=15.0*exp(-((x+878+.32*d)/12.2)**2-((d+5)/16.2)**2)
   toe=3.3*exp(-((x+888-.31*d)/8.8)**2-((d+7)/17.0)**2)
   near=max(0.0,1.-((abs(x+896)-7)/32)**2)
   reach=1.-(d/25.)**2
   if gap<5.9 or gap>7 and west+east+toe<.75 or reach<.15:continue
   prev=ground.get((x,z),87)
   y=max(prev,round(94+west+east+toe+1.2*sin((x+z)*.13)-max(0,1.3-1.3*near)))
   # The new rock rises away from the road on a taper. A V2 wall-like
   # east face made the outside eye lose the valley it was meant to reveal.
   toegrade=round(97+.74*max(0,gap-8.5)+1.6*sin((z-608)*.161))
   if gap<26:y=min(y,toegrade)
   if gap<8.5:y=min(y,96)
   cleft=x+874+.45*(z-617)
   if x>-890 and 605<z<631:
    y-=round(4.2*exp(-(cleft/3.6)**2-((z-617)/10.5)**2))
   y=max(prev,y)
   adjacent=[H[x+i,z+j] for i,j in D4 if (x+i,z+j) in H]
   if adjacent:y=min(y,min(adjacent)-2)
   for Y in range(85,y+1):
    stress=Y-(99.5+.12*(x+895)-.17*d)
    cap=('blackstone' if stress>1.9 else 'basalt') if west+east>8 and gap>13 else 'andesite' if gap<12 else 'tuff'
    if Y<y and west+east>6 and -1.18<stress<.55:cap='tuff'
    elif Y==y and 8<=gap<18 and (x+z//3)%11 in (2,3,4):cap='andesite'
    put(x,Y,z,cap if Y>=y-5 else 'basalt','rooted ash shoulders')
 # The existing passage stays exactly 7 blocks clear. Two ribs tie the
 # old fragmented arch into the walls without hiding the true exit.
 for z,raise_,mat in ((648,0,'polished_tuff'),(649,0,'tuff_bricks'),(650,1,'tuff_bricks'),
                       (641,0,'polished_tuff'),(640,0,'tuff_bricks')):
  for x in range(-903,-888):
   d=abs(x+896)
   if d<=5:
    lo=ARCH[d]+raise_
    for y in range(lo,min(114,lo+2)+1):
     put(x,y,z,('polished_tuff' if d in (0,3,5) else 'smooth_basalt') if y==lo else ('blackstone' if y==lo+2 else 'basalt'),'structural voussoir')
   elif d<=7:
    for y in range(101,111 if d==7 else 113):
     if y<105 and x in (-902,-890):continue
     put(x,y,z,'blackstone' if y<104 else ('polished_tuff' if (d==6 and y in (106,109)) else 'basalt'),'arch retaining ring')
 # Buttresses have three staggered runs and are each visibly based in
 # the bank. Outside old road floor, no unsupported walls or chains.
 for side,rows in (
   (-1,((650,-904,-905,110),(651,-905,-907,108),(652,-905,-907,107),(653,-906,-908,105),(654,-906,-909,103),(655,-908,-910,102),
        (642,-903,-906,111),(643,-904,-907,109),(644,-905,-908,107),(645,-905,-909,105),(646,-906,-910,102))),
   (1,((650,-888,-887,109),(651,-888,-885,107),(652,-886,-884,105),(653,-886,-883,102),
       (642,-888,-886,110),(643,-887,-885,109),(644,-885,-883,107),(645,-885,-882,104)))):
  for z,A,B,crest in rows:
   if side>0 and z in (643,644,652,653):crest-=1 if z in (643,652) else 2
   for x in range(min(A,B),max(A,B)+1):
    floor=min(97,ground.get((x,z),97))
    for y in range(floor,crest+1):
     if y==crest:mat='polished_tuff' if side<0 or z<645 else 'smooth_basalt'
     elif y<=101:mat='blackstone'
     elif y in (104,107) and (x==min(A,B) if side<0 else x==max(A,B)):mat='polished_tuff'
     elif y<=104 or x in (-907,-886):mat='basalt'
     elif z in (642,649,650) and y>=105:mat='smooth_basalt'
     else:mat='tuff_bricks'
     put(x,y,z,mat,'retaining buttress')
 # Two intentionally uneven bronze staples in the nearer ring, forged
 # maintenance hardware rather than skyline ornaments.
 for x,y in ((-902,108),(-902,109),(-890,108),(-890,109),(-896,113)):
  put(x,y,651,'copper_block','forge staples')
 for x,y in ((-899,111),(-893,111),(-896,112)):
  put(x,y,639,'copper_block','exterior pinned arch crown')
 # Existing surfaced road only, beyond the protected 5×5 court pad.
 # Replace monolithic orange slab with fired slip over a load-bearing
 # dark pavement. Edge courses and the three thresholds define the real
 # route; no paving edit changes elevation, occupancy or block state.
 for z in range(641,669):
  align=-896
  for x in range(-900,-891):
   if (x,z) not in H:continue
   y=H[x,z];p=x,y,z
   if w.get(p)!='minecraft:terracotta':continue
   distance=abs(x-align);width=1 if z>=668 else 2 if z>=666 else 3
   if distance>width:continue
   if distance==width:mat='smooth_basalt'
   elif z in (646,647,655,656,664):mat='polished_tuff'
   else:mat='tuff_bricks'
   if mat!='terracotta':paint[p]='minecraft:'+mat
 # Prevent unconnected ash islands and reject decorative floating blocks.
 roots={p for p in out if any((p[0]+a,p[1]+b,p[2]+c) in w for a,b,c in D6)}
 q=deque(roots);seen=set(roots)
 while q:
  x,y,z=q.popleft()
  for a,b,c in D6:
   p=x+a,y+b,z+c
   if p in out and p not in seen:seen.add(p);q.append(p)
 require(all(p in seen or tags[p]=='rooted ash shoulders' for p in out),'Architecture has a floating component')
 out={p:m for p,m in out.items() if p in seen};tags={p:t for p,t in tags.items() if p in seen}
 return out,tags,roots,paint
def leg(w,p,q):
 x,y,z=p;u,v,J=q
 return abs(x-u)+abs(z-J)==1 and abs(y-v)<=1 and standable(w,p) and standable(w,q) and (y>=v or clear(w,(x,y+2,z))) and (y<=v or clear(w,(u,y+1,J)))
def browse(w,start):
 q=deque([start]);d={start:0}
 while q:
  x,y,z=p=q.popleft()
  for i,j in D4:
   for dY in (0,1,-1):
    t=x+i,y+dY,z+j
    if t not in d and leg(w,p,t):d[t]=d[p]+1;q.append(t)
 return d




def verify(w,n,tags,roots,paint):
 require(not set(n)&paint.keys() and all(w[p]=='minecraft:terracotta' and 641<=p[2]<=668 for p in paint),'Paving paint escaped old road scope')
 a=w|n|paint
 old=browse(w,PAD);new=browse(a,PAD)
 diff=[(p,old[p],new.get(p)) for p in old if new.get(p)!=old[p]]
 require(not diff,str(diff[:25]))
 arch=dry=0
 path=walking(a,PAD,GATE)
 require(path==walking(w,PAD,GATE) and len(path)==34,'Old signed gate leg changed')
 for z in range(640,654):
  feet=next(y for x,y,zz in path if zz==z)
  for x in range(-898,-893):
   require(all((x,feet+i,z) not in n for i in range(4)),'Ashford passage four-block headroom invaded')
 require(all(z<=660 for x,y,z in n),'Arrival court changed')
 return {'oldLocalDistancesExact':len(old),'newReachable':len(new)-len(old),'nativeAddedVoxels':len(n),
  'rootVoxels':len(roots),'parts':dict(Counter(tags.values())),'resurfacedRoadVoxels':len(paint),'pavingMaterials':dict(Counter(paint.values())),'gateDrySteps':33,'visibleAshfordGateFeet':GATE,'arrivalTuple':PAD,
  'visualApproval':False,'runtimeEnabled':False}
def build(parent,mask,out=None,codec=None):
    require(digest(parent.read_bytes())==PARENT,'Wrong exact Cindervein Combined archive')
    raw_mask=mask.read_bytes()
    require(digest(raw_mask)==MASK,'Wrong continental ownership map')
    m=parse_masks(json.loads(gzip.decompress(raw_mask)))['moltres']
    opts={'persistent_spruce':True,'wetland_plants':True,'extra_dry':{'moss_block'}}
    with ZipFile(parent) as z:
        raw=z.read(REGION)
        require(digest(raw)==SOURCE,'Exact old Emberwell region changed')
        w=load((z,),BOX)[1][z]
        n,tags,roots,paint=design(w,m);p=verify(w,n,tags,roots,paint)
        base=records(raw);revised=dict(base);groups={}
        for (x,Y,z0),material in n.items():
            require((x//512,z0//512)==(-2,1),'Other region would be affected')
            groups.setdefault(x//16%32+32*(z0//16%32),{})[x%16,Y,z0%16]=material
        oldfinish={}
        for x,Y,z0 in paint:oldfinish.setdefault(x//16%32+32*(z0//16%32),{})[x%16,Y,z0%16]=paint[x,Y,z0]
        for i in oldfinish:groups.setdefault(i,{})
        package_dry=0
        for i,adds in sorted(groups.items()):
            cx,cz=-2*32+i%32,32+i//32
            old=parse_chunk(payload(base[i]),cx,cz,**opts) if i in base else {}
            require(not(old.keys()&adds.keys()),'Existing native packet voxel altered')
            repairs=oldfinish.get(i,{})
            require(all(old.get(k)=='minecraft:terracotta' for k in repairs),'Native paving floor byte warning')
            full=old|adds|repairs
            nbt=chunk_nbt(cx,cz,full,persistent_spruce=True,wetland_plants=True)
            require(parse_chunk(nbt,cx,cz,**opts)==full,'Native packet roundtrip mismatch')
            revised[i]=encode(nbt);package_dry+=len(full)
        raw2=rebuild_region(raw,revised)
        require(records(raw2)==revised,'Native region write invalid')
        diff=len(revised)-len(base)
        hdr=json.loads(z.read('geometry-receipt.json'));row=hdr['regions'][REGION]
        require(row['sha256']==digest(raw),'Wrong predecessor receipt scope')
        row['sha256']=digest(raw2);row['dry_blocks']+=p['nativeAddedVoxels'];row['chunks']+=diff
        hdr['dry_blocks']+=p['nativeAddedVoxels'];hdr['terrain_chunks']+=diff
        p.update({'changedPackets':len(groups),'newPackets':diff,'nativeRegionSHA256':digest(raw2)})
        hdr['composition']['emberwellAshfordGateV4']=p
        if out:
            with ZipFile(out,'x') as dst:
                for name in sorted(hdr['regions']):
                    data=raw2 if name==REGION else z.read(name)
                    require(digest(data)==hdr['regions'][name]['sha256'],'Unrelated native region altered')
                    zip_item(dst,name,data)
                zip_item(dst,'geometry-receipt.json',json.dumps(hdr,sort_keys=True).encode()+b'\n')
                zip_item(dst,'README.txt',b'Emberwell Ashford Gate dry architecture review. No installation or runtime.')
        if codec:
            with ZipFile(codec,'x') as dst:
                part=rebuild_region(raw,{i:revised[i] for i in groups})
                r={'schema':'origins.world-zero.offline-anvil-receipt.v1','terrain_chunks':len(groups),'dry_blocks':package_dry,
                   'regions':{REGION:{'sha256':digest(part),'chunks':len(groups),'dry_blocks':package_dry}}}
                zip_item(dst,REGION,part)
                zip_item(dst,'geometry-receipt.json',json.dumps(r,sort_keys=True).encode()+b'\n')
                zip_item(dst,'README.txt',b'Mojang changed-packet codec verification only. Never mount.')
    return {**p,'archive':digest(out.read_bytes()) if out else None,'codec':digest(codec.read_bytes()) if codec else None}
if __name__=='__main__':
    p=ArgumentParser(description=__doc__)
    for k in ('parent','mask'):p.add_argument(k,type=Path)
    p.add_argument('--out',type=Path)
    p.add_argument('--codec',type=Path)
    print(json.dumps(build(**vars(p.parse_args())),indent=2))
