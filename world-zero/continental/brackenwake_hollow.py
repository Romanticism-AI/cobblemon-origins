"""Brackenwake Hollow inactive Zapdos mid-band geometry."""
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
PARENT='d91bfa61150d6d390eda8f228207c7bc9e2f52163c6bc4ae28cb57081019e8af'
MASK='6b1c4fc1ea08f957619ded766040073577c012febd0fca04af5c1bf21ea71658'
SOURCE='dad87e5cde075606eb6dbd1dcc760a42d7ec5bddcfa576bbc0c7d65c0e44e356'
REGION='region/r.4.1.mca'
BOX=(2266,721,2400,856)
ROAD_ACTUAL=(2305,95,783)
def digest(data):return sha256(data).hexdigest()
def require(cond,msg):
    if not cond:raise ValueError(msg)
def fw(p):
    x,y,z=p
    return (2305+z-954,y+22,792-(x-2173))
def inv(p):
    x,y,z=p
    return (2173-(z-792),y-22,954+x-2305)
E=(2173,77,954);ROAD=(2173,88,918);R=(2171,75,966);F=(2165,75,971);W=(2161,74,977);S=(2154,73,983);J=(2143,77,991)
D4=((-1,0),(1,0),(0,-1),(0,1))
LOW=[(2173,77,955),(2173,76,960),R,F,W,S,(2149,75,989),J]
HIGH=[F,(2155,78,968),(2146,83,972),(2137,84,974),(2133,82,984),J]
def center(rows):
 out={}
 for row in rows:
  for (x,y,z),(X,Y,Z) in zip(row,row[1:]):
   n=abs(X-x)+abs(Z-z)
   for j in range(n+1):
    yy=round(y+(Y-y)*j/n)
    assert out.get((x,z),yy)==yy,((x,z),yy,out.get((x,z)))
    out[x,z]=yy
    if x!=X and (z==Z or j%2==0):x+=(X>x)-(X<x)
    elif z!=Z:z+=(Z>z)-(Z<z)
 return out
def hollow(w,own):
 H={}
 for x,y,z in w:
  if w[x,y,z] not in {'minecraft:fern','minecraft:short_grass','minecraft:spruce_log','minecraft:spruce_leaves'}:H[x,z]=max(y,H.get((x,z),-255))
 occupied={p[::2] for p in w}
 C=center((LOW,HIGH))
 P=((950,2170,2195,(74,76,76,76,75)),(955,2159,2215,(74,76,76,76,75)),(967,2130,2225,(78,80,73,75,77)),(977,2119,2229,(86,83,72,75,80)),(987,2119,2215,(89,88,72,76,82)),(999,2125,2204,(86,85,74,81,86)),(1011,2141,2187,(85,86,78,89,89)),(1018,2150,2174,(83,85,84,87,89)))
 h={};mat={}
 for i in range(1,len(P)):
  A,B=P[i-1],P[i]
  for z in range(A[0],B[0]+(i==len(P)-1)):
   t=(z-A[0])/(B[0]-A[0]);lo=round(A[1]+(B[1]-A[1])*t);hi=round(A[2]+(B[2]-A[2])*t)
   levels=[p+(q-p)*t for p,q in zip(A[3],B[3])]
   for x in range(lo,hi+1):
    k=x,z
    if k in occupied or not own(x,z):continue
    u=(x-lo)/(hi-lo)*4;j=min(3,int(u));r=u-j
    bank=levels[j]+r*(levels[j+1]-levels[j])
    ds=x-2162-.18*(z-977)-3.2*math.sin((z-967)*.17)
    sb=x-2199+.28*(z-979)
    bank+=2.15*math.sin(x*.135-z*.142)+1.04*math.cos((z+x*.49)*.16)
    bank-=3.6*math.exp(-(ds/6.4)**2-((z-985)/34)**2)
    bank-=2.2*math.exp(-(sb/3.8)**2-((z-986)/17)**2)
    d,(U,V)=min((math.hypot(x-u,z-v),(u,v)) for u,v in C)
    wt=max(0.,min(1.,(d-1)/7))
    val=round((C[U,V]-1)*(1-wt)+bank*wt)
    if k in C:val=C[k]-1
    else:
     near=[H[(x+a,z+b)] for a,b in D4 if (x+a,z+b) in H]
     if near:val=min(val,min(near)-2)
    h[k]=val
    thaw= math.sin((x+z)*.16)+.44*math.cos((x*1.3-z)*.19)
    if val<75 and abs(ds)<1.9:cap='clay'
    elif val<82 and (2.2<abs(ds)<7+2.1*max(0,thaw) or abs(sb)<4 and z>973):cap='moss_block'
    elif abs(val-(81+.1*(x-2160)+.19*(z-986)))<1.55 and z>969 and x<2158:cap='smooth_basalt'
    elif val>=84:cap='basalt' if thaw>.1 else 'andesite'
    else:cap='tuff' if val<81 and (d<3 or abs(ds)<14) else 'andesite'
    mat[k]=cap
 for x in range(S[0]-1,S[0]+2):
  for z in range(S[2]-1,S[2]+2):
   assert (x,z) in h and (x,z) not in occupied
   h[x,z]=S[1]-1;mat[x,z]='moss_block'
 # Two uneven basalt folds rooted in a single old runoff shoulder.
 rib={974:{2163:77,2164:78,2165:79,2166:78,2167:77},
  975:{2162:77,2163:79,2164:80,2165:80,2166:79,2167:77},
  976:{2162:77,2163:79,2164:80,2165:81,2166:80,2167:78},
  978:{2162:76,2163:78,2164:80,2165:81,2166:80,2167:78},
  979:{2162:76,2163:78,2164:80,2165:81,2166:81,2167:79,2168:77},
  980:{2163:76,2164:78,2165:79,2166:80,2167:78,2168:77}}
 for j,row in rib.items():
  for i,y in row.items():
   k=i,j;assert k in h and k not in C
   h[k]=max(h[k],y)
   mat[k]='smooth_basalt' if (i+j)%5<2 and y>=78 else 'basalt'
 assert C.keys()<=h.keys(), set(C)-set(h)
 new={}
 for (x,z),y in h.items():
  for Y in range(min(59,y-15),y+1):
   m=mat[x,z] if Y==y else ('tuff' if Y>y-4 else 'stone')
   new[x,Y,z]='minecraft:'+m
 # Place 27 compact rooted native fern/grass positions in damp hollows;
 # use actual native foothold, no plant crossing of a treading center.
 tufts=[(2181,969,4,3),(2167,984,4,2),(2170,993,5,3),(2149,978,5,3),(2155,997,5,3),(2201,984,5,4)]
 planted=0
 for x,z,rx,rz in tufts:
  for i in range(-rx,rx+1):
   for j in range(-rz,rz+1):
    p=x+i,z+j
    nearby=min((abs(x+i-u)+abs(z+j-v) for u,v in C))
    if p in h and mat[p]=='moss_block' and nearby>=3 and (i/rx)**2+(j/rz)**2<.86 and (i+3*j)%5 in (0,1):
     new[p[0],h[p]+1,p[1]]='minecraft:fern' if (i+j)%3==0 else 'minecraft:short_grass'
     planted+=1
 return h,new,planted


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


def sculpt(original,owned):
    world={inv(p):m for p,m in original.items()}
    def own(x,z):
        X,_,Z=fw((x,0,z))
        return bool(owned.get((X//16,Z//16),(0,)*16)[Z%16]&(1<<(X%16)))
    heights,editing,planted=hollow(world,own)
    new={fw(p):m for p,m in editing.items()}
    hx={fw((x,y,z))[::2]:y+22 for (x,z),y in heights.items()}
    a=original|new
    require(not(original.keys()&new.keys()) and len(hx)==4394 and len(new)==93049 and planted==31,'Owned native delta drift')
    e,r,f,watch,bed,reunion=map(fw,(E,R,F,W,S,J))
    actual=[(ROAD_ACTUAL,e),(e,r),(r,f),(f,watch),(watch,bed),(f,reunion),(watch,r),(e,bed)]
    require(tuple(len(walking(a,p,q))-1 for p,q in actual)==(9,14,11,10,13,42,21,48),'Foot leg changed')
    p0=browse(original,ROAD_ACTUAL);p1=browse(a,ROAD_ACTUAL)
    require(len(p0)==6092 and len(p1)==10445 and all(p1.get(p)==k for p,k in p0.items()),'Existing local native distance changed')
    roots={p for p in new if any((p[0]+i,p[1],p[2]+j) in original for i,j in D4)}
    seen=set(roots);q=deque(roots)
    while q:
        x,y,z=q.popleft()
        for i,j,k in ((-1,0,0),(1,0,0),(0,-1,0),(0,1,0),(0,0,-1),(0,0,1)):
            p=x+i,y+j,z+k
            if p in new and p not in seen:seen.add(p);q.append(p)
    require(len(seen)==len(new),'Unrooted geometry')
    oldxz={p[::2] for p in original}
    links=[]
    for (x,z),Y in hx.items():
        for i,j in D4:
            if (x+i,z+j) in oldxz:
                for y2 in range(Y,Y+3):
                    p=(x,Y+1,z);q=(x+i,y2,z+j)
                    if leg(a,p,q):links.append((p,q))
    require(links==[((2306,99,792),e)],'More than one old/new dry edge')
    ret=[fw(p) for p in walking(world|editing,W,R)]
    require(all(leg(a,p,q) for p,q in zip(ret,ret[1:])) and len(ret)==22,'Reviewed retreat is not physically walked shortest')
    def fails_ray(p):
        v=(bed[0]+.5,bed[1]+.78,bed[2]+.5)
        q=(p[0]+.5,p[1]+1.62,p[2]+.5)
        return next((k for k in grid_trace(q,v) if k in a and a[k] not in {'minecraft:fern','minecraft:short_grass'}),None)
    require(all(fails_ray(p) is None for p in ret[:2]) and all(fails_ray(p) is not None for p in ret[2:]),'Reviewed retreat screening drift')
    require(all((bed[0]+i,bed[1]-1,bed[2]+j) in a and all((bed[0]+i,bed[1]+k,bed[2]+j) not in a for k in (0,1,2)) for i in (-1,0,1) for j in (-1,0,1)),'Bed changed or obstructed')
    return new,{'parent':PARENT,'oldRegionSHA256':SOURCE,'proposal':'Brackenwake Hollow · Shinx F056 L5',
           'actualSignedRoadFeet':ROAD_ACTUAL,'oldRimFeet':e,'newSeamFeet':(2306,99,792),
           'refugeFeet':r,'watchFeet':watch,'bedFeet':bed,'reunionFeet':reunion,
           'newColumns':len(hx),'newDryBlocks':len(new),'rootedWetlandPlants':planted,
           'oldLocalDistancesExact':len(p0),'newLocalReachableStances':len(p1)-len(p0),
           'oldNativeGroundContactColumns':sum(any((x+i,z+j) in oldxz for i,j in D4) for x,z in hx),
           'firstScreenedRetreatStep':2,'screenedRetreatPath':ret,'visualApproval':False,'runtimeEnabled':False}
def build(parent,mask,out=None,codec=None):
    require(digest(parent.read_bytes())==PARENT,'Wrong exact Cindervein Combined archive')
    raw_mask=mask.read_bytes()
    require(digest(raw_mask)==MASK,'Wrong continental ownership map')
    m=parse_masks(json.loads(gzip.decompress(raw_mask)))['zapdos']
    opts={'persistent_spruce':True,'wetland_plants':True,'extra_dry':{'moss_block'}}
    with ZipFile(parent) as z:
        raw=z.read(REGION)
        require(digest(raw)==SOURCE,'Exact inherited region bytes changed')
        w=load((z,),BOX)[1][z]
        new,p=sculpt(w,m)
        base=records(raw);revised=dict(base);groups={}
        for (x,y,j),kind in new.items():
            require((x//512,j//512)==(4,1),'Nonlocal native region')
            groups.setdefault(x//16%32+32*(j//16%32),{})[(x%16,y,j%16)]=kind
        require(len(groups)==29,'Changed packet set drift')
        package_dry=0
        for i,adds in sorted(groups.items()):
            cx,cz=4*32+i%32,1*32+i//32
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
        hdr['composition']['brackenwakeHollow']=p
        if out:
            with ZipFile(out,'x') as dst:
                for name in sorted(hdr['regions']):
                    data=raw2 if name==REGION else z.read(name)
                    require(digest(data)==hdr['regions'][name]['sha256'],'Unrelated region changed')
                    zip_item(dst,name,data)
                zip_item(dst,'geometry-receipt.json',json.dumps(hdr,sort_keys=True).encode()+b'\n')
                zip_item(dst,'README.txt',b'Optional Brackenwake Hollow dry habitat review. No installation or runtime.')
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
