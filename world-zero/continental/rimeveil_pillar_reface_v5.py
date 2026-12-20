"""Reface one proven Whiteout procedural side-classification pillar."""
from argparse import ArgumentParser
from pathlib import Path
from zipfile import ZipFile
from collections import deque
from hashlib import sha256
import json,sys
ROOT=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(ROOT),str(ROOT/'continental'),str(ROOT/'qa'),str(ROOT/'platform')]
from windfold_tread_review import load
from windfold_stormfern_survey import clear,standable
from zapdos_ecological_surface import encode,rebuild_region,zip_item
from galespine_lee_spall import records,payload
from offline_anvil import parse_chunk,chunk_nbt
V2='38ef4ff184fe9165367cae359613b63431d670e1a036bef94deb5459318a0712'
V3='0c8f3757f4a1bfce4489a01d5b9db23702c78b0d1982886f9f62e832c5d08c10'
V4_OF_V2='15ac2149ad8cced6276a8c17afac88904aa0fae57952a239d31cf9e542d7780f'
V4_OF_V3='974402c5f14f6da1e10d517beb0e32b0a5ce10cb0ee3df69c40bd394920038e8'
SOURCES={V2:'961e74672df4b3a5354e4441ec12b9ecc36d2d331fc4b39582055f7ccc011c28',
         V3:'65b87a173724a1a82f6c9ae3b24528e81ef39a041a8d82858b323e371fa1a16c',
         V4_OF_V2:'f0d6924a9284aab0018c5f724d571e652c5e4c085aa8041d88d61aa68a2f3f46',
         V4_OF_V3:'22e9c8edee50ad68863d1662d4c0220af199628dfadae853e40d39b204b11c4d'}
REGION='region/r.-2.-5.mca'
BOX=(-1024,-2528,-891,-2399)
STANCES=((-939,162,-2459),(-927,163,-2446),(-980,150,-2468),(-969,149,-2462),(-955,160,-2468))
X,Z=-944,-2452
OLD_VERTICAL=['stone','calcite','calcite','stone','stone','snow_block']
D4=((-1,0),(1,0),(0,-1),(0,1))
def digest(data):return sha256(data).hexdigest()
def require(cond,msg):
    if not cond:raise ValueError(msg)
def browse(w,start):
 q=deque([start]);d={start:0}
 while q:
  x,y,z=p=q.popleft()
  for i,j in D4:
   for dy in (0,1,-1):
    n=x+i,y+dy,z+j
    if n in d or not standable(w,n) or dy==1 and not clear(w,(x,y+2,z)) or dy==-1 and not clear(w,(n[0],y+1,n[2])):continue
    d[n]=d[p]+1;q.append(n)
 return d

def build(parent,out=None,codec=None):
    source=digest(parent.read_bytes())
    require(source in SOURCES,'Wrong exact predecessor')
    opts={'persistent_spruce':True,'wetland_plants':True,'extra_dry':{'moss_block'}}
    with ZipFile(parent) as z:
        raw=z.read(REGION)
        require(digest(raw)==SOURCES[source],'Wrong exact predecessor region')
        before=load((z,),BOX)[1][z]
        remove={(X,y,Z):'minecraft:'+m for y,m in zip(range(158,164),OLD_VERTICAL)}
        require(all(before.get(p)==kind for p,kind in remove.items()),'Observed procedural cap differs')
        require(before.get((X,157,Z))=='minecraft:stone','Candidate predecessor face missing')
        after={p:kind for p,kind in before.items() if p not in remove}
        expected=4888 if source in (V4_OF_V2,V4_OF_V3) else 4458
        for s in STANCES:
            a=browse(before,s);b=browse(after,s)
            require(len(a)==expected and len(b)==expected+1 and (-944,164,-2452) not in a
                    and all(b.get(p)==v for p,v in a.items()),'Old reachable stance or distance changed')
        idx=X//16%32+32*(Z//16%32)
        cx,cz=X//16,Z//16
        base=records(raw);old=parse_chunk(payload(base[idx]),cx,cz,**opts)
        blocks=dict(old)
        for (x,y,z0),kind in remove.items():
            require(blocks.pop((x%16,y,z0%16))==kind,'Exact packet material differs')
        nbt=chunk_nbt(cx,cz,blocks,persistent_spruce=True,wetland_plants=True)
        require(parse_chunk(nbt,cx,cz,**opts)==blocks,'Native one-packet roundtrip drift')
        records2={**base,idx:encode(nbt)}
        raw2=rebuild_region(raw,records2)
        require(records(raw2)==records2,'Native written packets disagree')
        hdr=json.loads(z.read('geometry-receipt.json'));row=hdr['regions'][REGION]
        require(row['sha256']==digest(raw),'Wrong original geometry receipt scope')
        row['sha256']=digest(raw2)
        row['dry_blocks']-=len(remove);hdr['dry_blocks']-=len(remove)
        p={'parent':source,'positionXZ':[X,Z],'previousTopY':163,'refacedTopY':157,
           'removedVoxels':len(remove),'replacedExistingVoxels':0,'exactChangedPacketIndex':idx,
           'oldLocalStancesUnchanged':expected,'unchangedStarts':STANCES,'newReachableStances':1,
           'nativeOldColumnWasCompilerSideDiscontinuity':True,'nativeRegionSHA256':digest(raw2),
           'visualApproval':False,'runtimeEnabled':False}
        hdr['composition']['rimeveilPillarRefaceV5']=p
        if out:
            with ZipFile(out,'x') as dst:
                for name in sorted(hdr['regions']):
                    data=raw2 if name==REGION else z.read(name)
                    require(digest(data)==hdr['regions'][name]['sha256'],'Unrelated native region altered')
                    zip_item(dst,name,data)
                zip_item(dst,'geometry-receipt.json',json.dumps(hdr,sort_keys=True).encode()+b'\n')
                zip_item(dst,'README.txt',b'Rimeveil single procedural pillar correction. No activation.')
        if codec:
            with ZipFile(codec,'x') as dst:
                part=rebuild_region(raw,{idx:records2[idx]})
                meta={'schema':'origins.world-zero.offline-anvil-receipt.v1','terrain_chunks':1,'dry_blocks':len(blocks),
                      'regions':{REGION:{'sha256':digest(part),'chunks':1,'dry_blocks':len(blocks)}}}
                zip_item(dst,REGION,part)
                zip_item(dst,'geometry-receipt.json',json.dumps(meta,sort_keys=True).encode()+b'\n')
                zip_item(dst,'README.txt',b'Native one-packet codec proof only, do not mount.')
    return {**p,'archive':digest(out.read_bytes()) if out else None,'codec':digest(codec.read_bytes()) if codec else None}
if __name__=='__main__':
    p=ArgumentParser(description=__doc__)
    p.add_argument('parent',type=Path)
    p.add_argument('--out',type=Path)
    p.add_argument('--codec',type=Path)
    print(json.dumps(build(**vars(p.parse_args())),indent=2))
