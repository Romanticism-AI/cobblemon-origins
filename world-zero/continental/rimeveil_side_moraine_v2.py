"""Rimeveil side moraine fills a native depth gap without plugging the cave."""
from argparse import ArgumentParser
from pathlib import Path
from zipfile import ZipFile
from collections import deque
from hashlib import sha256
import math,gzip,json,sys
ROOT=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(ROOT),str(ROOT/'continental'),str(ROOT/'qa'),str(ROOT/'platform')]
from windfold_tread_review import load
from windfold_stormfern_survey import walking,clear,standable
from poke_silhouette_tools import grid_trace
from sparse_world import parse_masks
from zapdos_ecological_surface import encode,rebuild_region,zip_item
from galespine_lee_spall import records,payload
from offline_anvil import parse_chunk,chunk_nbt
PARENT='12b69618360203bbffae7d835817f480b6c86189d862a052bcf09bfd39602aee'
MASK='6b1c4fc1ea08f957619ded766040073577c012febd0fca04af5c1bf21ea71658'
SOURCE='1bb38e1d119c454d5f47fee1aa963a25949227f949b75059cf3f47525b4ef4e2'
REGION='region/r.-2.-5.mca'
BOX=(-1050,-2535,-841,-2340)
PACKETS=[227,228,229,260,261]
D4=((-1,0),(1,0),(0,-1),(0,1))
def digest(data):return sha256(data).hexdigest()
def require(cond,msg):
    if not cond:raise ValueError(msg)
def bank(a,own):
 H={}
 for x,y,z in a:H[x,z]=max(y,H.get((x,z),-255))
 O={p[::2] for p in a};N={};top={}
 P=((-2445,-964,-949,(142,142,143,144,146)),(-2442,-965,-946,(143,146,151,149,143)),
   (-2439,-966,-944,(144,152,156,151,145)),(-2436,-967,-941,(143,151,155,153,145)),
   (-2433,-967,-938,(144,148,151,150,145)),(-2431,-967,-935,(146,148,148,149,145)))
 for i in range(1,len(P)):
  A,B=P[i-1],P[i]
  for z in range(A[0],B[0]+(i==len(P)-1)):
   t=(z-A[0])/(B[0]-A[0]);lo=round(A[1]+(B[1]-A[1])*t);hi=round(A[2]+(B[2]-A[2])*t)
   ys=[a+(b-a)*t for a,b in zip(A[3],B[3])]
   for x in range(lo,hi+1):
    p=x,z
    if p in O or not own(x,z):continue
    t=4*(x-lo)/(hi-lo);k=min(3,int(t));y=round(ys[k]+(t-k)*(ys[k+1]-ys[k])+1.18*math.sin(.25*x+.16*z))
    near=[H[x+i,z+j] for i,j in D4 if (x+i,z+j) in H]
    if p==(-961,-2445):y=144
    elif near:y=min(y,min(near)-2)
    top[p]=y
    d=(y-147)-.13*(x+955)+.15*(z+2437)
    for Y in range(min(126,y-16),y+1):
     mat='snow_block' if Y==y and y>=149 and abs(d)>.7 else 'andesite' if Y>=y-3 else 'stone'
     if Y==y and abs(d)<.75 and z<-2434:mat='calcite'
     if Y==y and (x+960+.22*(z+2440))<-.9 and y<=146:mat='tuff'
     N[x,Y,z]='minecraft:'+mat
 return N,top

def leg(w,p,q):
 x,y,z=p;u,v,J=q
 return abs(x-u)+abs(z-J)==1 and abs(y-v)<=1 and standable(w,p) and standable(w,q) and (y>=v or clear(w,(x,y+2,z))) and (y<=v or clear(w,(u,y+1,J)))

def browse(w,start):
 q=deque([start]);d={start:0}
 while q:
  x,y,z=p=q.popleft()
  if not (-1024<=x<-895 and -2520<=z<-2410):continue
  for i,j in D4:
   for dy in (0,1,-1):
    t=x+i,y+dy,z+j
    if t not in d and -1024<=t[0]<-895 and -2520<=t[2]<-2410 and leg(w,p,t):d[t]=d[p]+1;q.append(t)
 return d

def sculpt(a,m):
    def owned(x,z):
        return bool(m.get((x//16,z//16),(0,)*16)[z%16]&(1<<(x%16)))
    new,h=bank(a,owned);b=a|new
    require(len(h)==270 and len(new)==6598 and not(new.keys()&a.keys()),'Unknown native footprint')
    H={}
    for x,y,z in a:H[x,z]=max(y,H.get((x,z),-900))
    links=[]
    for (x,z),y in h.items():
        for i,j in D4:
            if (x+i,z+j) not in H:continue
            for Y in range(y,y+3):
                p=x,y+1,z;q=x+i,Y,z+j
                if leg(b,p,q):links.append((p,q))
    require(links==[((-961,145,-2445),(-961,145,-2446))],'Side moraine new dry connection count mismatch')
    v0=browse(a,(-980,150,-2468));v1=browse(b,(-980,150,-2468))
    require(len(v0)==3514 and len(v1)==3777 and all(v1.get(p)==k for p,k in v0.items()),'Previous reachable stance distances changed')
    rooted={p for p in new if any((p[0]+i,p[1],p[2]+j) in a for i,j in D4)}
    q=deque(rooted)
    while q:
        x,y,z=q.popleft()
        for i,j,k in ((1,0,0),(-1,0,0),(0,1,0),(0,-1,0),(0,0,1),(0,0,-1)):
            p=x+i,y+j,z+k
            if p in new and p not in rooted:rooted.add(p);q.append(p)
    require(len(rooted)==len(new),'False detached backing')
    w=(-966,148,-2455);e=(-969,149,-2462);s=(-959,146,-2450)
    trace=walking(b,w,e)
    def sight(p,v):
        return next((q for q in grid_trace((p[0]+.5,p[1]+1.62,p[2]+.5),(s[0]+.5,s[1]+.80,s[2]+.5)) if q in v),None)
    require(trace==walking(a,w,e) and all(sight(p,a)==sight(p,b) for p in trace),'Watch or retreat trace differs')
    return new,{'parent':PARENT,'oldRegionSHA256':SOURCE,'proposal':'Rimeveil lateral opening terrain continuation',
           'newColumns':270,'newDryBlocks':6598,'oldLocalDistancesExact':len(v0),'newLocalReachableStances':len(v1)-len(v0),
           'actualNativeOldNewDryEdge':links,'exactRetreatPreserved':True,'oldNativeGroundContactColumns':55,
           'visualApproval':False,'runtimeEnabled':False}
def build(parent,mask,out=None,codec=None):
    require(digest(parent.read_bytes())==PARENT,'Wrong exact Rimeveil parent archive')
    raw_mask=mask.read_bytes()
    require(digest(raw_mask)==MASK,'Wrong continental ownership map')
    m=parse_masks(json.loads(gzip.decompress(raw_mask)))['articuno']
    opts={'persistent_spruce':True,'wetland_plants':True,'extra_dry':{'moss_block'}}
    with ZipFile(parent) as z:
        raw=z.read(REGION)
        require(digest(raw)==SOURCE,'Exact inherited region bytes changed')
        w=load((z,),BOX)[1][z]
        new,p=sculpt(w,m)
        base=records(raw);revised=dict(base);groups={}
        for (x,y,j),kind in new.items():
            require((x//512,j//512)==(-2,-5),'Nonlocal native region')
            groups.setdefault(x//16%32+32*(j//16%32),{})[(x%16,y,j%16)]=kind
        require(sorted(groups)==PACKETS,'Changed packet set drift')
        package_dry=0
        for i,adds in sorted(groups.items()):
            cx,cz=-2*32+i%32,-5*32+i//32
            blocks=parse_chunk(payload(base[i]),cx,cz,**opts) if i in base else {}
            require(not(blocks.keys()&adds.keys()),'Preexisting voxel altered')
            expected=blocks|adds
            nbt=chunk_nbt(cx,cz,expected,persistent_spruce=True,wetland_plants=True)
            require(parse_chunk(nbt,cx,cz,**opts)==expected,'Native packet readback mismatch')
            revised[i]=encode(nbt);package_dry+=len(expected)
        raw2=rebuild_region(raw,revised)
        require(records(raw2)==revised,'Native region write failed')
        diff=len(revised)-len(base)
        hdr=json.loads(z.read('geometry-receipt.json'))
        row=hdr['regions'][REGION]
        require(row['sha256']==digest(raw),'Reviewed source statement does not match region')
        row['sha256']=digest(raw2);row['dry_blocks']+=len(new);row['chunks']+=diff
        hdr['dry_blocks']+=len(new);hdr['terrain_chunks']+=diff
        p.update({'changedPackets':sorted(groups),'newPackets':diff,'nativeRegionSHA256':digest(raw2)})
        hdr['composition']['rimeveilSideMoraineV2']=p
        if out:
            with ZipFile(out,'x') as dst:
                for name in sorted(hdr['regions']):
                    data=raw2 if name==REGION else z.read(name)
                    require(digest(data)==hdr['regions'][name]['sha256'],'Unrelated region changed')
                    zip_item(dst,name,data)
                zip_item(dst,'geometry-receipt.json',json.dumps(hdr,sort_keys=True).encode()+b'\n')
                zip_item(dst,'README.txt',b'Optional Rimeveil Side Moraine dry habitat review. No installation or runtime.')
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
