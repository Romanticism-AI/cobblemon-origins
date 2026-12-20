"""Tinefall strata and drift V5: materials only; no installation."""
from argparse import ArgumentParser
from pathlib import Path
from hashlib import sha256
from zipfile import ZipFile
from collections import Counter
import math,json,sys
ROOT=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(ROOT),str(ROOT/'continental'),str(ROOT/'qa'),str(ROOT/'platform')]
from windfold_tread_review import load
from zapdos_ecological_surface import encode,rebuild_region,zip_item
from galespine_lee_spall import records,payload
from offline_anvil import parse_chunk,chunk_nbt
from compact_realm_access_routes import PASSABLE

V1='4ddfe63d7f16e0bf3cca7bc167deb1ed640ec249777d3753fb7b7078898f9ab5'
V2='f614dfe4b6130f9cce06e9b7172dfc77f3a3118b44d59371c3cf0db1260f8278'
V4='519cd10ae5eaaa400d26c0735a4a6fce516c473246003b7963f6989a2b4fdfde'
REGION='region/r.-5.-3.mca'
def digest(data):return sha256(data).hexdigest()
def require(cond,msg):
    if not cond:raise ValueError(msg)

def strata(v1,v2,parent):
    older={p[::2] for p in v1};tops={}
    for (x,y,z) in v2:
        if (x,z) not in older:tops[x,z]=max(y,tops.get((x,z),-128))
    require(len(tops)==8705,'Unknown V2 mountain footprint')
    out={};C=((-1,0),(1,0),(0,-1),(0,1))
    for (x,z),top in tops.items():
        n=[tops[x+i,z+j] for i,j in C if (x+i,z+j) in tops]
        slope=sum(abs(top-s) for s in n)/max(1,len(n))
        # Glacial runoff and old weathered bands follow the same catchment,
        # not object-shaped dabs. Rock bedding dips northeast and offsets
        # across a discontinuous gully, then reappears in another segment.
        channel=z+1412-.24*(x+2147)+1.5*math.sin((x+2156)*.16)
        fault=2.5*max(-1,min(1,(z+1401-.24*(x+2141))/5))
        bedding=113.4+.12*(z+1407)-.1*(x+2140)+fault+1.12*math.sin((z+1382+x*.17)*.118)
        split=bedding+7.4+.8*math.sin((z+1407)*.24)
        talus=top<114 and (abs(channel)<6.2 or slope<.75)
        # Three snow fingers branch from the upper accumulation zone,
        # narrowing downhill under the crest instead of a fixed Y boundary.
        fingers=[]
        for cx,cz,lean,width,reach,depth in ((-2180,-1392,-.24,9.5,32,9),(-2190,-1417,.37,9,35,7),(-2157,-1378,-.50,6,17,6)):
            xx=x-cx
            uz=abs(z-cz-xx*lean+1.9*math.sin(xx*.16))
            scale=width*max(.24,1-max(0,xx)/reach)
            a=max(0.,1-uz/scale)*max(0.,1-abs(xx)/(reach+12)) if -22<xx<reach else 0.
            fingers.append(depth*a)
        winter=128+2.3*math.sin((z+1400)*.114)+2.05*math.sin((z+1377)*.27)-max(fingers)
        for y in range(top,top-5,-1):
            P=(x,y,z)
            if P not in v2 or P not in parent or parent[P]!=v2[P] or P in v1:continue
            if y<top and all((x+i,y,z+j) in parent for i,j in C):continue
            # Snow settles flatter and extends downslope in lee fingers.
            if y==top and y>=winter+max(0,slope-1.32)*4.2 and (slope<2.25 or max(fingers)>4.4):m='snow_block'
            # Broad downwash carries soft tuff, but no black cave mouths.
            elif talus and abs(channel)<5.6:m='tuff'
            # A score lower than 0.7 only near physical channel interruption:
            # strokes are continuous across the slope, broken at the scour.
            elif abs(y-bedding)<.72 and abs(channel)>2.6:m='tuff'
            elif .72<=y-bedding<2.20 and abs(channel)>3.7:m='stone'
            elif -.8<y-split<.55 and -2160<=x and -1424<z<-1386 and abs(channel)>3.4:m='diorite'
            elif y<top-1 and y>bedding+2.4:m='stone'
            elif slope>1.21 and y>bedding+3.3:m='stone'
            elif slope<.75 and abs(channel)<8.4 and top<118:m='tuff'
            else:m='andesite'
            m='minecraft:'+m
            if m!=parent[P]:out[P]=m
    return out
def build(baseline,backdrop,parent,out=None,codec=None):
    require(digest(baseline.read_bytes())==V1 and digest(backdrop.read_bytes())==V2 and digest(parent.read_bytes())==V4,'Wrong exact V1/V2/V4 review input')
    opts={'persistent_spruce':True,'wetland_plants':True,'extra_dry':{'moss_block'}}
    with ZipFile(baseline) as original,ZipFile(backdrop) as raw_v2,ZipFile(parent) as z:
        q=load((original,raw_v2,z),(-2220,-1490,-2030,-1304))[1]
        old,w=q[original],q[z]
        colors=strata(old,q[raw_v2],w)
        require(len(colors)==2260 and len({p[::2] for p in colors})==1923,'V5 expected swatch delta drift')
        require(not(colors.keys()&old.keys()) and all(p in w and w[p] not in PASSABLE and v not in PASSABLE for p,v in colors.items()),'V1 voxel or dry clearance altered')
        raw=z.read(REGION);base=records(raw);revised=dict(base);groups={}
        for (x,y,z0),kind in colors.items():
            require((x//512,z0//512)==(-5,-3),'Nonlocal native packet')
            groups.setdefault((x//16)%32+32*((z0//16)%32),{})[(x%16,y,z0%16)]=kind
        package_dry=0
        for i,edit in sorted(groups.items()):
            cx,cz=-5*32+i%32,-3*32+i//32
            blocks=parse_chunk(payload(base[i]),cx,cz,**opts)
            require(edit.keys()<=blocks.keys(),'Color pass affects air')
            expected=blocks|edit
            require(expected.keys()==blocks.keys(),'Solid geometry changed')
            require(all((blocks[p] in PASSABLE)==(k in PASSABLE) for p,k in expected.items()),'Dry graph changed')
            nbt=chunk_nbt(cx,cz,expected,persistent_spruce=True,wetland_plants=True)
            require(parse_chunk(nbt,cx,cz,**opts)==expected,'Native packet readback mismatch')
            revised[i]=encode(nbt);package_dry+=len(expected)
        tile=rebuild_region(raw,revised)
        require(records(tile)==revised,'Assembled native region drift')
        hdr=json.loads(z.read('geometry-receipt.json'))
        require(hdr['regions'][REGION]['sha256']==digest(raw),'V4 receipt region mismatch')
        hdr['regions'][REGION]['sha256']=digest(tile)
        proof={'parent':V4,'materialTarget':V2,'baseline':V1,'recolorCount':len(colors),'columns':1923,'materials':dict(Counter(colors.values())),
               'changedPackets':len(groups),'addedPackets':0,'voxelsAdded':0,'voxelsRemoved':0,
               'exactAllOccupancyAndPassabilityPreserved':True,'visualApproval':False,'runtimeEnabled':False}
        hdr['composition']['tinefallLeeStrataV5']=proof
        if out:
            with ZipFile(out,'x') as dst:
                for n in sorted(hdr['regions']):
                    data=tile if n==REGION else z.read(n)
                    require(digest(data)==hdr['regions'][n]['sha256'],'Unrelated native region drift')
                    zip_item(dst,n,data)
                zip_item(dst,'geometry-receipt.json',json.dumps(hdr,sort_keys=True).encode()+b'\n')
                zip_item(dst,'README.txt',b'Tinefall V5 exact strata review. No activation.')
        if codec:
            with ZipFile(codec,'x') as dst:
                region=rebuild_region(raw,{i:revised[i] for i in groups})
                zip_item(dst,REGION,region)
                row={'sha256':digest(region),'chunks':len(groups),'dry_blocks':package_dry}
                meta={'schema':'origins.world-zero.offline-anvil-receipt.v1','regions':{REGION:row},
                      'terrain_chunks':len(groups),'dry_blocks':package_dry}
                zip_item(dst,'geometry-receipt.json',json.dumps(meta,sort_keys=True).encode()+b'\n')
                zip_item(dst,'README.txt',b'Native changed-packets codec proof only. Never mount.')
    return {**proof,'nativeRegionSHA256':digest(tile),'archive':digest(out.read_bytes()) if out else None,'codec':digest(codec.read_bytes()) if codec else None}
if __name__=='__main__':
    p=ArgumentParser(description=__doc__)
    for k in ('baseline','backdrop','parent'):p.add_argument(k,type=Path)
    p.add_argument('--out',type=Path)
    p.add_argument('--codec',type=Path)
    print(json.dumps(build(**vars(p.parse_args())),indent=2))
