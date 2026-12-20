"""Independent region receipts: exact old chunk bytes, new reserve ownership, detached seam checks."""
from argparse import ArgumentParser
from pathlib import Path
from zipfile import ZipFile,ZipInfo,ZIP_DEFLATED
import json,gzip,sys
ROOT=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(ROOT/'continental'),str(ROOT/'platform')]
from hashlib import sha256
from realm_footprint import LATE_FRONTS,owners,GEOMETRY_REGION
from galespine_lee_spall import records,payload
from offline_anvil import parse_chunk
from collections import Counter

SUBSTRATE_SHA="0c5146dee99e1a9d86c56e4e3b9126a3c5c75b82fe5ebc924be456cee3487845"

def digest(b):return sha256(b).hexdigest()
def require(test,note):
    if not test:raise ValueError(note)
def name_info(name):
    i=ZipInfo(name,(2026,1,1,0,0,0));i.compress_type=ZIP_DEFLATED;return i
def regions(z):
    items=[n for n in z.namelist() if GEOMETRY_REGION.fullmatch(n)]
    require(len(items)==len(set(items)),'duplicate region members')
    return {tuple(map(int,GEOMETRY_REGION.fullmatch(n).groups())):n for n in items}

def review(parent,substrate,mask,out):
    require(digest(parent.read_bytes())==LATE_FRONTS,'exact reviewed late parent required')
    require(digest(substrate.read_bytes())==SUBSTRATE_SHA,'exact deterministic Zapdos substrate required')
    raw_mask=gzip.decompress(mask.read_bytes());ownership,_=owners(raw_mask)
    with ZipFile(parent) as old,ZipFile(substrate) as new:
        old_regions=regions(old);new_regions=regions(new)
        require(set(old_regions)<=set(new_regions),'discarded original region')
        old_receipt=json.loads(old.read('geometry-receipt.json'))
        source=json.loads(new.read('substrate-receipt.json'))
        require(source['schema']=='origins/zapdos-east-substrate/1' and source['parentSha256']==LATE_FRONTS and not source['sampleOnly'],'not full reviewed substrate')
        require(source['reserveSha256']==digest(raw_mask),'wrong reserve scope')
        require(new.read('provenance/parent-geometry-receipt.json')==old.read('geometry-receipt.json'),'parent receipt drift')
        existing=set()
        for (rx,rz),name in old_regions.items():
            for i in records(old.read(name)):existing.add((rx*32+i%32,rz*32+i//32))
        observed={};total=Counter();seams=set()
        with ZipFile(out,'x',ZIP_DEFLATED,compresslevel=6) as verified:
            for (rx,rz),name in sorted(new_regions.items()):
                native=new.read(name);after=records(native)
                prior_bytes=old.read(name) if (rx,rz) in old_regions else bytes(8192)
                before=records(prior_bytes);prior_counts=old_receipt['regions'].get(name,{'chunks':0,'dry_blocks':0})
                require(all(after.get(i)==b for i,b in before.items()),'old packet content drift '+name)
                require(native[4096:8192]==prior_bytes[4096:8192],'old timestamp table drift '+name)
                if name not in source['regions']:
                    require(native==prior_bytes,'unreported region replacement')
                c=Counter()
                for i,p in after.items():
                    if i in before:continue
                    cx,cz=rx*32+i%32,rz*32+i//32
                    require((cx,cz) not in existing,'attempt to share an occupied chunk')
                    maskrows=ownership.get((cx,cz),{}).get('zapdos',(0,)*16)
                    vox=parse_chunk(payload(p),cx,cz,persistent_spruce=True,extra_dry={'moss_block'},wetland_plants=True)
                    cols={(x,z) for x,y,z in vox}
                    require(cols and all(maskrows[z]&(1<<x) for x,z in cols),'new columns outside realm reserve')
                    for dx,dz,side in ((-1,0,'west'),(1,0,'east'),(0,-1,'north'),(0,1,'south')):
                        if (cx+dx,cz+dz) not in existing:continue
                        require(all((x>=2 if dx<0 else x<=13) if dx else (z>=2 if dz<0 else z<=13) for x,z in cols),
                                'new substrate can alter pre-existing route adjacency')
                        if any((x==(2 if dx<0 else 13)) if dx else (z==(2 if dz<0 else 13)) for x,z in cols):seams.add((cx,cz,side,cx+dx,cz+dz))
                    c.update(newChunks=1,newColumns=len(cols),newVoxels=len(vox))
                claimed=source['regions'].get(name,{'newChunks':0,'newColumns':0,'newVoxels':0})
                require(all(c[k]==claimed[k] for k in ('newChunks','newColumns','newVoxels')),'actual per-region counts differ')
                total.update(c)
                observed[name]={'chunks':len(after),'dry_blocks':prior_counts['dry_blocks']+c['newVoxels'],'sha256':digest(native)}
                verified.writestr(name_info(name),native)
            require(dict(total)=={'newChunks':3301,'newColumns':807366,'newVoxels':11303124},'unexpected independent full substrate census')
            require(seams=={tuple(p) for p in source['detachedSeams']} and len(seams)==218,'unverified seam census')
            receipt={'schema':'origins.world-zero.offline-anvil-receipt.v1','regions':observed,
                     'terrain_chunks':sum(v['chunks'] for v in observed.values()),'dry_blocks':sum(v['dry_blocks'] for v in observed.values())}
            verified.writestr(name_info('geometry-receipt.json'),json.dumps(receipt,sort_keys=True).encode())
            verified.writestr(name_info('README.txt'),b'Detached substrate geometry ONLY for Mojang codec analysis; no playable save.')
    return {'schema':'origins/substrate-independent-review/1','parent':LATE_FRONTS,'substrateSha256':digest(substrate.read_bytes()),
            'oldPacketsVerified':len(existing),'allNewColumnsMaskVerified':True,'allAdjacentNewChunksBufferVerified':True,
            **dict(total),'detachedSeams':len(seams),'regions':len(observed),'nativeChunks':receipt['terrain_chunks'],
            'dryBlocks':receipt['dry_blocks'],'nativeCodecFixtureSha256':digest(out.read_bytes()),
            'runtimeVerified':False,'visualApproval':False,'newTerrainConnectedToOldRoute':False}

if __name__=='__main__':
    p=ArgumentParser(description=__doc__)
    for k in ('parent','substrate','mask','out'):p.add_argument(k,type=Path)
    a=p.parse_args()
    print(json.dumps(review(a.parent,a.substrate,a.mask,a.out),indent=2))
