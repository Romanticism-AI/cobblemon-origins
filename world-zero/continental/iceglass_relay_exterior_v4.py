"""Iceglass Relay exterior masonry and anchored glacial approach. Review only."""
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
from poke_silhouette_tools import grid_trace
from sparse_world import parse_masks
from zapdos_windfold_grove import tree
from zapdos_ecological_surface import encode,rebuild_region,zip_item
from galespine_lee_spall import records,payload
from offline_anvil import parse_chunk,chunk_nbt
PARENT='a8911937a8705db989511df42354720718a5a126b6f62b94db13716e94e80a1b'
MASK='6b1c4fc1ea08f957619ded766040073577c012febd0fca04af5c1bf21ea71658'
SOURCE='8d3e495efcf75941212aa1a4a3b0b6cdaf4d97fc3a7fe7cd6d50cacf108f79ff'
REGION='region/r.-3.-4.mca'
EXPECTED='ab7930ccafb43beb8a97ea5236de6d4124c3c8eb624d327bc426fc4242dfb57a'
CODEC='8657f8716881267782a8d554e9da27942199342edca444171e73f34cd84af069'
RESULT_REGION='81bd588e0e73ece89676d51583045db8c8a8e06ebd961ab6c4e9234f8b0f2327'
EXPECTED_PACKETS={197,198,199,227,228,229,230,231,232,258,259,260,261,262,263,264,293,294,295,296}
BOX=(-1511,-1952,-1378,-1840)
def digest(data):return sha256(data).hexdigest()
def require(cond,msg):
    if not cond:raise ValueError(msg)


D4=((-1,0),(1,0),(0,-1),(0,1))
D6=((-1,0,0),(1,0,0),(0,-1,0),(0,1,0),(0,0,-1),(0,0,1))
TAIL=(-1456,131,-1926);FRONT=(-1450,123,-1915);RETURN=(-1446,122,-1919);PRISM=(-1450,123,-1902)
NEEDLEWIND={67,68,99,100,101,132,133,165}
# The older roof sits below the ridge. Raise a glacial interior to its
# east and wrap the existing portal with a real cut rather than floating
# shoulder beams. These are cross sections, not rectangles by chunk.
SECTIONS=((-1942,-1449,-1408,(123,128,130,128,123)),
 (-1936,-1449,-1395,(124,128,136,134,128)),
 (-1929,-1448,-1387,(125,128,139,140,131)),
 (-1922,-1448,-1383,(123,126,136,138,131)),
 (-1916,-1448,-1384,(122,125,131,135,128)),
 (-1908,-1446,-1392,(121,123,126,132,124)),
 (-1904,-1446,-1401,(120,122,124,127,121)))
WEST=((-1928,-1474,-1452,(122,126,125)),(-1920,-1487,-1453,(126,128,122)),(-1911,-1490,-1455,(129,129,124)),(-1905,-1489,-1458,(127,127,121)))
def design(w,M):
 H={};out={};tags={};ground={}
 for x,y,z in w:H[x,z]=max(H.get((x,z),-255),y)
 protected={(x,y+i,z) for x,y,z in browse(w,TAIL) for i in range(4)}
 def put(x,y,z,m,tag):
  p=x,y,z
  if p in w or p in protected:return
  require(bool(M.get((x//16,z//16),(0,)*16)[z%16]&(1<<(x%16))),'Added block outside true ownership')
  require((x//16%32+32*(z//16%32)) not in NEEDLEWIND,'Needlewind packet overlap')
  out[p]='minecraft:'+m;tags[p]=tag
 for profile in (SECTIONS,WEST):
  for A,B in zip(profile,profile[1:]):
   for z in range(A[0],B[0]+(B==profile[-1])):
    t=(z-A[0])/(B[0]-A[0])
    X,Y=round(A[1]+(B[1]-A[1])*t),round(A[2]+(B[2]-A[2])*t)
    target=[a+(b-a)*t for a,b in zip(A[3],B[3])]
    for x in range(X,Y+1):
     if (x,z) in H:continue
     gap=(x-X)/(Y-X)*(len(target)-1);k=min(int(gap),len(target)-2)
     interp=target[k]+(gap-k)*(target[k+1]-target[k])
     fold=x+1426+.39*(z+1925)-1.05*sin(z*.21)
     trough=x+1433-.29*(z+1918)
     rough=(sin(x*.186-z*.17)+.45*cos(z*.141+x*.24))
     height=round(interp+1.08*rough+3.5*exp(-(fold/7.3)**2-((z+1923)/13)**2)-4.3*exp(-(trough/5.1)**2-((z+1924)/14)**2))
     nearby=[H[x+a,z+b] for a,b in D4 if (x+a,z+b) in H]
     if nearby:height=min(height,min(nearby)-2)
     if profile is WEST and x>-1467:height=min(height,122)
     if profile is SECTIONS and x<-1440:height=min(height,124)
     ground[x,z]=height
     for y in range(109,height+1):
      seam=y-(128+.073*(x+1432)+.13*(z+1922))
      cap='snow_block' if height>=137 and abs(fold)>1.8 else 'calcite' if abs(seam)<1.12 and y>=height-3 else 'tuff' if height<=126 and abs(fold)>3 else 'andesite'
      put(x,y,z,cap if y>height-5 else 'stone','deep grounded moraine')
 # The central shoreline's stair-sill is a deliberate safety return:
 # one single edge to the retained old path, then broad gravel steps
 # rise into the moraine. Does not connect directly to either puzzle port.
 for z in (-1931,-1930,-1929):
  for x in range(-1443,-1436):
   floor=min(124,119+(x+1443))
   if z!=-1930 and x==-1443:continue
   if (x,z) in H:continue
   for y in range(109,ground[x,z]+1):
    if y>floor:
     out.pop((x,y,z),None);tags.pop((x,y,z),None)
   for y in range(min(floor,ground[x,z]),floor+1):
    put(x,y,z,'tuff' if y==floor else 'andesite','outer moraine dry recovery steps')
   ground[x,z]=floor
 # Continuous facility masonry skirts the east turnout; recessed white
 # ribs stabilize the weathered working aperture without lying about a
 # new interactable way. The real lower passage stays entirely open.
 for z,x0,x1,top in ((-1927,-1443,-1437,127),(-1926,-1444,-1435,129),(-1925,-1445,-1434,131),
                    (-1924,-1444,-1434,133),(-1923,-1444,-1434,134),(-1922,-1444,-1433,134),
                    (-1921,-1445,-1433,133),(-1920,-1445,-1434,132),(-1919,-1445,-1436,130),
                    (-1918,-1444,-1437,128),(-1917,-1444,-1437,126)):
  for x in range(x0,x1+1):
   floor=ground.get((x,z),H.get((x,z),119))
   s=min(2,max(0,(x1-x)//4))
   for y in range(min(119,floor),top-s+1):
    if y<=max(122,floor):kind='deepslate_bricks'
    elif y in (top-s,top-s-1) or x in (x1,x1-3):kind='polished_tuff'
    elif y==125:kind='cyan_terracotta'
    else:kind='deepslate_bricks'
    put(x,y,z,kind,'east glazed masonry wing')
 # Copper-framed cut prism. This is an exterior collector embedded in
 # the wall, not a fourth puzzle control. It catches light opposite the
 # real Frostside entry and is visible from the ridge glide.
 window={-1443:(126,127),-1442:(125,126,127,128),-1441:(125,126,127,128,129),
         -1440:(125,126,127,128,129),-1439:(126,127,128),-1438:(127,)}
 for x,ys in window.items():
  for y in ys:
   kind='blue_ice' if x==-1441 and y in (127,128) or x==-1440 and y==127 else 'packed_ice'
   put(x,y,-1926,kind,'one exterior optical pane')
  put(x,max(ys)+1,-1926,'calcite','optical pane trim')
  put(x,min(ys)-1,-1926,'cyan_terracotta','optical pane trim')
 for x,z,y in ((-1444,-1926,127),(-1437,-1926,127),(-1441,-1926,130),(-1440,-1926,130)):
  put(x,y,z,'copper_block','pane tie clamps')
 # Stepped west-facing collector glass is set into the return side of
 # the same masonry, not made as a fourth dungeon target or a fake door.
 # Individual faces are placed around a single buttress; the top edge
 # curls into its sloped coping rather than reading like another pillar.
 for z,x,base,top in ((-1926,-1444,126,127),(-1925,-1445,126,129),(-1924,-1444,127,130),
                       (-1923,-1444,127,131),(-1922,-1444,128,131),(-1921,-1445,129,131),(-1920,-1445,129,130)):
  for y in range(base,top+1):
   if y==base:kind='deepslate_bricks'
   elif z in (-1925,-1921) and y>=base+1:kind='calcite'
   elif y==top or z in (-1926,-1920):kind='polished_tuff'
   elif z in (-1924,-1923,-1922) and y==129:kind='blue_ice'
   elif z in (-1924,-1923,-1922) and y==128:kind='packed_ice'
   else:kind='cyan_terracotta'
   put(x,y,z,kind,'west glass collector face')
 for z,x,y in ((-1925,-1445,128),(-1921,-1445,130)):
  put(x,y,z,'copper_block','west face retained clips')
 # The west retaining shoulder is shorter, pale, and rock backed to
 # follow the native slope on the way down to the unchanged vestibule.
 for z,x,crest in ((-1921,-1455,126),(-1920,-1455,125),(-1919,-1456,125),(-1918,-1456,124),(-1917,-1457,124),(-1916,-1458,123)):
  for X in (x,x-1,x-2):
   for Y in range(114,crest+1):
    put(X,Y,z,'calcite' if Y==crest else 'polished_tuff' if Y>=crest-1 else 'deepslate_bricks','west weathered footing')
 roots={p for p in out if any((p[0]+a,p[1]+b,p[2]+c) in w for a,b,c in D6)}
 q=deque(roots);seen=set(roots)
 while q:
  x,y,z=q.popleft()
  for a,b,c in D6:
   p=x+a,y+b,z+c
   if p in out and p not in seen:seen.add(p);q.append(p)
 require(all(p in seen or tags[p]=='deep grounded moraine' for p in out),'Iceglass fascia has loose parts')
 out={p:m for p,m in out.items() if p in seen};tags={p:t for p,t in tags.items() if p in seen}
 return out,tags,roots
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





def verify(w,n,tags,roots):
 a=w|n;old=browse(w,TAIL);new=browse(a,TAIL)
 diff=[(p,old[p],new.get(p)) for p in old if new.get(p)!=old[p]]
 require(not diff,str(diff[:25]))
 signed=(TAIL,FRONT,RETURN,PRISM)
 checked={}
 for i,p in enumerate(signed):
  for j,q in enumerate(signed):
   if j<=i:continue
   first=walking(w,p,q);then=walking(a,p,q)
   require(len(first)==len(then),'Signed outdoor path changed')
   checked[f'{i}-{j}']=len(first)-1
 require(checked['0-3']==30,'Main Iceglass approach length changed')
 require(not(set(n)&w.keys()),'Existing voxel changed')
 foot=(-1443,120,-1930); old_edge=(-1444,121,-1930); bank=(-1437,125,-1930)
 require(leg(a,old_edge,foot) and foot not in old and bank in new,'Expected shoulder recovery absent')
 checked['bank-to-old-safe']=len(walking(a,bank,old_edge))-1
 exact_hits=[]
 cues=(((-1448,123,-1902),(-1447,124,-1902)),((-1456,123,-1890),(-1457,124,-1890)),
  ((-1444,123,-1890),(-1443,124,-1890)),((-1430,125,-1870),(-1431,126,-1869)))
 for p,q in cues:
  for off in (-.13,0,.13):
   e=(p[0]+.5+off,p[1]+1.62,p[2]+.5);t=tuple(i+.5 for i in q)
   oldray=next((l for l in grid_trace(e,t) if l in w),None)
   hit=next((l for l in grid_trace(e,t) if l in a),None)
   require(oldray==hit==q,'Relay witness sight changed')
   exact_hits.append(hit)
 require(len(exact_hits)==12,'Incomplete pre-existing optical cue proof')
 return {'oldLocalDistancesExact':len(old),'newReachable':len(new)-len(old),'nativeAddedVoxels':len(n),'rootVoxels':len(roots),
  'parts':dict(Counter(tags.values())),'signedExactDryLegs':checked,'preservedOriginalOpticalRays':len(exact_hits),'visualApproval':False,'runtimeEnabled':False}
def build(parent,mask,out=None,codec=None):
    require(digest(parent.read_bytes())==PARENT,'Wrong exact Needlewind successor')
    raw_mask=mask.read_bytes()
    require(digest(raw_mask)==MASK,'Wrong continental ownership map')
    m=parse_masks(json.loads(gzip.decompress(raw_mask)))['articuno']
    opts={'persistent_spruce':True,'wetland_plants':True,'extra_dry':{'moss_block'}}
    with ZipFile(parent) as z:
        raw=z.read(REGION)
        require(digest(raw)==SOURCE,'Exact old Iceglass region changed')
        w=load((z,),BOX)[1][z]
        n,tags,roots=design(w,m);p=verify(w,n,tags,roots)
        require((p['oldLocalDistancesExact'],p['newReachable'],p['nativeAddedVoxels'],p['rootVoxels'])==(2613,750,30752,1652),'Iceglass local geometry counts changed')
        require(p['signedExactDryLegs']=={'0-1':17,'0-2':17,'0-3':30,'1-2':8,'1-3':13,'2-3':21,'bank-to-old-safe':7},'Iceglass signed local dry legs changed')
        base=records(raw);revised=dict(base);groups={}
        for (x,Y,z0),material in n.items():
            require((x//512,z0//512)==(-3,-4),'Other region would be affected')
            groups.setdefault(x//16%32+32*(z0//16%32),{})[x%16,Y,z0%16]=material
        package_dry=0
        for i,adds in sorted(groups.items()):
            cx,cz=-3*32+i%32,-4*32+i//32
            old=parse_chunk(payload(base[i]),cx,cz,**opts) if i in base else {}
            require(not(old.keys()&adds.keys()),'Existing native packet voxel altered')
            full=old|adds
            nbt=chunk_nbt(cx,cz,full,persistent_spruce=True,wetland_plants=True)
            require(parse_chunk(nbt,cx,cz,**opts)==full,'Native packet roundtrip mismatch')
            revised[i]=encode(nbt);package_dry+=len(full)
        raw2=rebuild_region(raw,revised)
        require(records(raw2)==revised,'Native region write invalid')
        require(digest(raw2)==RESULT_REGION and set(groups)==EXPECTED_PACKETS,'Iceglass native region or packet identity changed')
        diff=len(revised)-len(base)
        hdr=json.loads(z.read('geometry-receipt.json'));row=hdr['regions'][REGION]
        require(row['sha256']==digest(raw),'Wrong predecessor receipt scope')
        row['sha256']=digest(raw2);row['dry_blocks']+=p['nativeAddedVoxels'];row['chunks']+=diff
        hdr['dry_blocks']+=p['nativeAddedVoxels'];hdr['terrain_chunks']+=diff
        require(not (NEEDLEWIND & groups.keys()),'Needlewind packet collision')
        p.update({'changedPacketIDs':sorted(groups),'changedPackets':len(groups),'newPackets':diff,'nativeRegionSHA256':digest(raw2)})
        hdr['composition']['iceglassRelayExteriorV4']=p
        if out:
            with ZipFile(out,'x') as dst:
                for name in sorted(hdr['regions']):
                    data=raw2 if name==REGION else z.read(name)
                    require(digest(data)==hdr['regions'][name]['sha256'],'Unrelated native region altered')
                    zip_item(dst,name,data)
                zip_item(dst,'geometry-receipt.json',json.dumps(hdr,sort_keys=True).encode()+b'\n')
                zip_item(dst,'README.txt',b'Needlewind-pin Iceglass Relay exterior architecture review. No installation or runtime.')
        if codec:
            with ZipFile(codec,'x') as dst:
                part=rebuild_region(raw,{i:revised[i] for i in groups})
                r={'schema':'origins.world-zero.offline-anvil-receipt.v1','terrain_chunks':len(groups),'dry_blocks':package_dry,
                   'regions':{REGION:{'sha256':digest(part),'chunks':len(groups),'dry_blocks':package_dry}}}
                zip_item(dst,REGION,part)
                zip_item(dst,'geometry-receipt.json',json.dumps(r,sort_keys=True).encode()+b'\n')
                zip_item(dst,'README.txt',b'Mojang changed-packet codec verification only. Never mount.')
    result={**p,'archive':digest(out.read_bytes()) if out else None,'codec':digest(codec.read_bytes()) if codec else None}
    require(not out or result['archive']==EXPECTED,'Iceglass reviewed archive bytes differ')
    require(not codec or result['codec']==CODEC,'Iceglass codec bytes differ')
    return result
if __name__=='__main__':
    p=ArgumentParser(description=__doc__)
    for k in ('parent','mask'):p.add_argument(k,type=Path)
    p.add_argument('--out',type=Path)
    p.add_argument('--codec',type=Path)
    print(json.dumps(build(**vars(p.parse_args())),indent=2))
