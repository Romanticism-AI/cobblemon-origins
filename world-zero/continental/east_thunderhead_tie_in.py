"""One exact graded scree tie-in from the retained Galespine road to the detached substrate."""
from argparse import ArgumentParser
from pathlib import Path
from zipfile import ZipFile
from hashlib import sha256
import json,gzip
from east_thunderhead_substrate import native_decode,digest
from realm_footprint import owners
from compose_landscape_review import decoded,zip_item
from galespine_lee_spall import records,payload,chunk_key
from frostpine_deadice_fan import write_packets

SOURCE='0c5146dee99e1a9d86c56e4e3b9126a3c5c75b82fe5ebc924be456cee3487845'
CODEC='4a15a0b6893297aaed3a265f39bfea95e2a3f63f2c69fb973f61bb333c8827fd'
REGION='region/r.4.-2.mca'
ROWS=((-599,2189,128,2197,123),(-598,2189,128,2197,123),(-597,2189,128,2197,124),
      (-596,2189,128,2196,123),(-595,2189,129,2196,124))
ROW_HEIGHTS={-599:(128,127,126,126,125,124,124),
             -598:(128,127,126,125,125,124,124),
             -597:(128,127,127,126,125,125,124),
             -596:(128,127,126,125,124,124),
             -595:(129,128,127,126,125,124)}

def need(ok,reason):
    if not ok:raise ValueError(reason)

def author(old):
    tops={}
    for (x,y,z),m in old.items():tops[x,z]=max(y,tops.get((x,z),-65))
    add={};heights={}
    for z,left,h0,right,h1 in ROWS:
        need((tops.get((left,z)),tops.get((right,z)))==(h0,h1),'reviewed seam endpoint height changed')
        for x in range(left+1,right):
            need((x,z) not in tops,'seam would overwrite previous column')
            y=ROW_HEIGHTS[z][x-left-1]
            heights[x,z]=y
            # Natural, broad five-column scree edge with supported ash/gravel,
            # not a floating bridge; all old solid voxels remain unedited.
            for q in range(y-13,y+1):
                mat='andesite' if q<y-2 else 'tuff'
                if q==y:mat='andesite' if z in (-599,-595) or x in (2190,2194) else 'tuff'
                add[x,q,z]=mat
        seq=[h0,*[heights[x,z] for x in range(left+1,right)],h1]
        need(all(abs(a-b)<=1 for a,b in zip(seq,seq[1:])),'graded surface not ordinary walkable')
    for (x,z),y in heights.items():
        if (x,z+1) in heights:need(abs(y-heights[x,z+1])<=1,'lateral walkability failed')
    return add,heights

def build(source,codec,mask,out):
    need(digest(source)==SOURCE and digest(codec)==CODEC,'exact source and independently decoded codec input required')
    with ZipFile(source) as src,ZipFile(codec) as review:
        raw=src.read(REGION)
        manifest=json.loads(review.read('geometry-receipt.json'))
        need(all(src.read(n)==review.read(n) for n in manifest['regions']),'source differs from verified native region bytes')
        oldpack,old=decoded(raw,4,-2,True)
        add,heights=author(old)
        ownership,_=owners(gzip.decompress(mask.read_bytes()))
        need(all(ownership.get((x//16,z//16),{}).get('zapdos',(0,)*16)[z%16]&(1<<(x%16)) for x,z in heights),'scree outside actual realm reserve')
        need(all(p not in old for p in add),'old voxel collision')
        revised,changed=write_packets(raw,oldpack,add)
        packets,points=decoded(revised,4,-2,True)
        need(points==old|add,'actual native region readback differs')
        modified={chunk_key(x//16,z//16) for x,z in heights}
        need(all(packets[i]==p for i,p in oldpack.items() if i not in modified),'unaffected old chunk changed')
        manifest['terrain_chunks']+=len(packets)-len(oldpack)
        manifest['dry_blocks']+=len(add)
        manifest['regions'][REGION]={'sha256':sha256(revised).hexdigest(),'chunks':len(packets),'dry_blocks':len(points)}
        manifest['composition']={'parentSubstrate':SOURCE,'tieInRegion':REGION,'newColumns':len(heights),
                                 'newVoxels':len(add),'visualApproval':False,'runtimeVerified':False}
        with ZipFile(out,'x') as z:
            for n in sorted(manifest['regions']):zip_item(z,n,revised if n==REGION else src.read(n))
            zip_item(z,'geometry-receipt.json',json.dumps(manifest,sort_keys=True).encode())
            zip_item(z,'README.txt',b'Substrate plus single trial scree connection; no native runtime or visual approval.')
    return {'archive':digest(out),'source':SOURCE,'region':REGION,'newRegion':sha256(revised).hexdigest(),
            'newColumns':len(heights),'newVoxels':len(add),'touchedChunks':changed,'oldOccupiedVoxelsChanged':0,
            'nativeChunks':manifest['terrain_chunks'],'dryBlocks':manifest['dry_blocks'],'visualApproval':False,'runtimeVerified':False,
            'rows':[list(r) for r in ROWS]}

if __name__=='__main__':
    p=ArgumentParser(description=__doc__)
    for n in ('source','codec','mask','out'):p.add_argument(n,type=Path)
    a=p.parse_args()
    print(json.dumps(build(a.source,a.codec,a.mask,a.out),indent=2))
