"""Optional Tinefall backdrop V2, exact V1 input, no spawn/installation."""
from argparse import ArgumentParser
from pathlib import Path
from hashlib import sha256
import math,gzip,json,sys
from collections import deque
from zipfile import ZipFile
ROOT=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(ROOT),str(ROOT/'continental'),str(ROOT/'qa'),str(ROOT/'platform')]
from windfold_tread_review import load
from windfold_stormfern_survey import walking,standable
from sparse_world import parse_masks
from poke_silhouette_tools import grid_trace
from zapdos_ecological_surface import encode,rebuild_region,zip_item
from galespine_lee_spall import records,payload
from offline_anvil import parse_chunk,chunk_nbt
OLD='d91bfa61150d6d390eda8f228207c7bc9e2f52163c6bc4ae28cb57081019e8af'
V1='4ddfe63d7f16e0bf3cca7bc167deb1ed640ec249777d3753fb7b7078898f9ab5'
MASK='6b1c4fc1ea08f957619ded766040073577c012febd0fca04af5c1bf21ea71658'
REGION='region/r.-5.-3.mca'
def digest(data):return sha256(data).hexdigest()
def require(cond,msg):
    if not cond:raise ValueError(msg)
def sculpt(old,w,m):
    def own(x,z):return bool(m.get((x//16,z//16),(0,)*16)[z%16]&(1<<(x%16)))
    o={(x,z) for x,y,z in old}
    S=(-2110,103,-1393);W=(-2102,104,-1389);F=(-2092,106,-1388);R=(-2085,108,-1390);E=(-2077,112,-1390);J=(-2127,105,-1403)
    live={}
    for x,y,z in w:
     if (x,z) not in o and w[x,y,z] not in ('minecraft:spruce_leaves','minecraft:spruce_log'):live[x,z]=max(live.get((x,z),-128),y)
    C=((-2210,-1438,-1382,(119,125,135,143,136)),(-2191,-1461,-1368,(114,124,138,149,139)),(-2171,-1471,-1357,(106,117,133,145,130)),(-2155,-1469,-1353,(104,114,122,135,121)),(-2138,-1454,-1361,(99,104,114,127,118)),(-2125,-1445,-1368,(101,105,110,118,111)),(-2112,-1431,-1399,(100,104,106,105,105)),(-2105,-1420,-1406,(102,103,104,105,104)))
    def section(x):
     for i in range(1,len(C)):
      A,B=C[i-1],C[i]
      if A[0]<=x<=B[0]:
       t=(x-A[0])/(B[0]-A[0])
       return (A[1]+t*(B[1]-A[1]),A[2]+t*(B[2]-A[2]),tuple(y+t*(z-y) for y,z in zip(A[3],B[3])))
    raiseby={}
    card=((1,0),(-1,0),(0,1),(0,-1))
    occupied={(x,z) for x,y,z in w}
    for x in range(C[0][0],C[-1][0]+1):
     lo,hi,levels=section(x)
     for z in range(math.ceil(lo),math.floor(hi)+1):
      if (x,z) in occupied or not own(x,z) or any((x+i,z+j) in o for i,j in card):continue
      n=4*(z-lo)/(hi-lo);k=min(3,int(n));t=n-k
      h=levels[k]+t*(levels[k+1]-levels[k])
      h+=3.7*math.sin(x*.096+z*.053)+2.1*math.cos(z*.151-x*.063)
      scour=5.*math.exp(-((z+1412-(x+2147)*.24)/4.8)**2 -((x+2158)/34)**2)
      h-=scour
      if x>-2150:
       dist,(X,Z)=min((math.hypot(x-i,z-j),(i,j)) for i,j in live)
       f=max(0.,min(1.,(dist-1)/12))
       h=(live[X,Z]+min(dist,2)*.20)*(1-f)+h*f
      y=round(h)
      mat='snow_block' if y>126+(math.sin(x*.14+z*.11)*3) else 'tuff' if scour>2.9 else 'andesite'
      raiseby[x,z]=y,mat
    seen=set();q=deque()
    for x,z in raiseby:
     if any((x+i,z+j) in live for i,j in card):seen.add((x,z));q.append((x,z))
    while q:
     x,z=q.popleft()
     for i,j in card:
      k=(x+i,z+j)
      if k in raiseby and k not in seen:seen.add(k);q.append(k)
    new={}
    for x,z in sorted(seen):
     h,mat=raiseby[x,z]
     for y in range(min(84,h-17),h+1):new[x,y,z]='minecraft:'+(mat if y==h else 'andesite' if y>h-4 else 'stone')
    after=w|new
    def rays(eye,target):
     import itertools
     a=(eye[0]+.5,eye[1]+1.62,eye[2]+.5)
     d=[i-j for i,j in zip(target,a)];n=math.sqrt(sum(t*t for t in d));d=[t/n for t in d]
     n=math.hypot(d[0],d[2]);x,z=d[2]/n,-d[0]/n
     for i,j in itertools.product(range(-6,7),range(-3,5)):
      e=(a[0]+128*(d[0]+x*i*.066),a[1]+128*(d[1]+j*.062),a[2]+128*(d[2]+z*i*.066))
      yield a,e,i,j
    def hit(a,b,w):
     return next((p for p in grid_trace(a,b) if p in w),None)
    sight={}
    for label,p,target in [('old_rim',E,(-2105.5,109,-1391.5)),('watch',W,(-2111.5,104,-1393.5)),('upper',(-2118,110,-1389),(-2140.5,114,-1401.5))]:
     data=[(i,j,hit(a,b,w),hit(a,b,after)) for a,b,i,j in rays(p,target)]
     sight[label]=[sum(bool(r[2]) for r in data),sum(bool(r[3]) for r in data),sum(not r[2] and bool(r[3]) for r in data),sum(bool(r[2]) and r[2]!=r[3] for r in data)]
    require(sight=={'old_rim':[70,104,34,0],'watch':[98,104,6,0],'upper':[2,87,85,0]},'Same-eye native backdrop ray drift')
    eye=lambda p:(p[0]+.5,p[1]+1.62,p[2]+.5)
    aim=(S[0]+.5,S[1]+.74,S[2]+.5)
    legs=tuple(len(walking(after,a,b))-1 for a,b in [(E,S),(W,R),(W,S),(F,J)])
    require(legs==(38,18,12,50),'Physical hunt routes changed')
    require(hit(eye(W),aim,after) is None and all(hit(eye(p),aim,after) is not None for p in walking(after,W,R)[1:]),'Sight or retreat cover changed')
    require(len(seen)==8705 and len(new)==346603 and not(new.keys()&w.keys()),'Additive native volume drift')
    roots={p for p in new if any((p[0]+i,p[1],p[2]+j) in w for i,j in card)}
    require(roots,'Widest bank detached')
    linked=set(roots);q=deque(roots)
    while q:
     x,y,z=q.popleft()
     for i,j,k in ((1,0,0),(-1,0,0),(0,1,0),(0,-1,0),(0,0,1),(0,0,-1)):
      pp=(x+i,y+j,z+k)
      if pp in new and pp not in linked:linked.add(pp);q.append(pp)
    require(len(linked)==len(new),'New unsupported volumes')
    new_and_old=set(seen)&o
    require(not new_and_old and not any((x+i,z+j) in o for x,z in seen for i,j in card),'Backdrop creates new direct edge to original world')
    return new,{'parent':V1,'rootOriginal':OLD,'addedColumns':len(seen),'addedDryVoxels':len(new),
     'v1CardinalContactColumns':sum(any((x+i,z+j) in live for i,j in card) for x,z in seen),'oldCampaignTerrainContactColumns':0,
     'sameEyeNativeRays':sight,'rayFields':['V1Hit','V2Hit','newlyFilled','priorHitChanged'],
     'exactLegs':legs,'signedDistancesReplayed':False,'nativeMojangVerified':False,'visualApproval':False,'runtimeEnabled':False}

def build(old,parent,mask,out=None,codec=None):
    require(digest(old.read_bytes())==OLD and digest(parent.read_bytes())==V1,'Reviewed V1/d91b parents required')
    data=mask.read_bytes()
    require(digest(data)==MASK,'Reviewed Articuno reserve required')
    m=parse_masks(json.loads(gzip.decompress(data)))['articuno']
    opts={'persistent_spruce':True,'wetland_plants':True,'extra_dry':{'moss_block'}}
    with ZipFile(old) as src0,ZipFile(parent) as src:
        q=load((src0,src),(-2220,-1490,-2030,-1304))[1]
        new,proof=sculpt(q[src0],q[src],m)
        raw=src.read(REGION);base=records(raw);revised=dict(base);groups={}
        for (x,y,z),kind in new.items():
            require((x//512,z//512)==(-5,-3),'Nonlocal native region')
            groups.setdefault((x//16)%32+32*((z//16)%32),{})[(x%16,y,z%16)]=kind
        package_dry=0
        for i,adds in sorted(groups.items()):
            cx,cz=-5*32+i%32,-3*32+i//32
            blocks=parse_chunk(payload(base[i]),cx,cz,**opts) if i in base else {}
            require(not (adds.keys()&blocks.keys()),'Old packet collision')
            expected=blocks|adds
            nbt=chunk_nbt(cx,cz,expected,persistent_spruce=True,wetland_plants=True)
            require(parse_chunk(nbt,cx,cz,**opts)==expected,'Exact native packet readback drift')
            revised[i]=encode(nbt);package_dry+=len(expected)
        tile=rebuild_region(raw,revised)
        require(records(tile)==revised,'Assembled native region drift')
        hdr=json.loads(src.read('geometry-receipt.json'))
        require(hdr['regions'][REGION]['sha256']==digest(raw),'V1 receipt region mismatch')
        diff=len(revised)-len(base)
        hdr['regions'][REGION].update({'sha256':digest(tile),
            'chunks':hdr['regions'][REGION]['chunks']+diff,
            'dry_blocks':hdr['regions'][REGION]['dry_blocks']+len(new)})
        hdr['terrain_chunks']+=diff;hdr['dry_blocks']+=len(new)
        proof.update({'retouchedPackets':len(groups),'newPackets':diff,'nativeRegionSHA256':digest(tile)})
        hdr['composition']['tinefallLeeBackdropV2']=proof
        if out:
            with ZipFile(out,'x') as dst:
                for name in sorted(hdr['regions']):
                    data=tile if name==REGION else src.read(name)
                    require(digest(data)==hdr['regions'][name]['sha256'],'Other native region drift')
                    zip_item(dst,name,data)
                zip_item(dst,'geometry-receipt.json',json.dumps(hdr,sort_keys=True).encode()+b'\n')
                zip_item(dst,'README.txt',b'Optional Tinefall Lee backdrop V2 review. No installation or runtime.')
        if codec:
            with ZipFile(codec,'x') as dst:
                partial=rebuild_region(raw,{i:revised[i] for i in groups})
                zip_item(dst,REGION,partial)
                stamp={'sha256':digest(partial),'chunks':len(groups),'dry_blocks':package_dry}
                meta={'schema':'origins.world-zero.offline-anvil-receipt.v1','regions':{REGION:stamp},
                      'terrain_chunks':len(groups),'dry_blocks':package_dry}
                zip_item(dst,'geometry-receipt.json',json.dumps(meta,sort_keys=True).encode()+b'\n')
                zip_item(dst,'README.txt',b'Changed native packets only; Mojang reader, never mount.')
    return {**proof,'archive':digest(out.read_bytes()) if out else None,'codec':digest(codec.read_bytes()) if codec else None}
if __name__=='__main__':
    p=ArgumentParser(description=__doc__)
    for k in ('old','parent','mask'):p.add_argument(k,type=Path)
    p.add_argument('--out',type=Path)
    p.add_argument('--codec',type=Path)
    print(json.dumps(build(**vars(p.parse_args())),indent=2))
