"""Optional rooted West Fan sill, additive to the exact first Iceglass access."""
from argparse import ArgumentParser
from pathlib import Path
import json
from zipfile import ZipFile

from iceglass_moraine_sill import LATE,REG,local,top,need,digest,h,write_region,zip_item,records,chunk_key,ROWS as FIRST_ROWS

FIRST='b52e5629fd9c324d354edeaa5705c6afa5979099db0d0710f9ab2bc0989d1359'
FIRST_REGION='5bbc6a33c5408a4d4bf99436436f5ab2b5bcdf099259ad3a74e8d5e23aa8aebb'
# Five named walking lanes. The secondary gravel shoulders at their sides
# are shaped separately and do not establish additional signed lanes.
LANES=((-1614,-1903,120,-1907,122,(120,121,122)),
       (-1613,-1903,120,-1907,122,(121,121,122)),
       (-1612,-1902,120,-1907,122,(120,121,121,122)),
       (-1611,-1902,120,-1907,122,(120,120,121,122)),
       (-1610,-1902,120,-1907,122,(120,121,122,122)))
SHOULDERS=(
    (-1617,-1904,117),(-1617,-1905,118),
    (-1616,-1904,118),(-1616,-1905,119),(-1616,-1906,120),(-1616,-1907,120),
    (-1615,-1904,119),(-1615,-1905,120),(-1615,-1906,121),(-1615,-1907,121),(-1615,-1908,121),
    (-1609,-1902,119),(-1609,-1903,120),(-1609,-1904,121),(-1609,-1905,121),(-1609,-1906,122),
    (-1608,-1902,119),(-1608,-1903,119),(-1608,-1904,120),(-1608,-1905,121),(-1608,-1906,122),
    (-1607,-1902,118),(-1607,-1903,118),(-1607,-1904,119),(-1607,-1905,120),(-1607,-1906,121),
    (-1606,-1902,118),(-1606,-1903,118),(-1606,-1904,118),(-1606,-1905,119),
    (-1605,-1902,117),(-1605,-1903,117),(-1605,-1904,118),
)
CHALK={(x,z) for x,z in ((-1617,-1904),(-1616,-1904),(-1616,-1905),(-1615,-1904),
                        (-1614,-1904),(-1613,-1904),(-1612,-1903),(-1611,-1903),(-1610,-1903),
                        (-1609,-1902),(-1608,-1902),(-1608,-1903),(-1607,-1902),(-1607,-1903),
                        (-1606,-1903),(-1605,-1902))}
GRAVEL={(-1617,-1905),(-1616,-1907),(-1615,-1906),(-1614,-1905),(-1614,-1906),
        (-1612,-1905),(-1612,-1904),(-1611,-1905),(-1610,-1904),(-1609,-1904),
        (-1609,-1905),(-1608,-1904),(-1607,-1904),(-1606,-1904),(-1606,-1905),(-1605,-1904)}


def author(before,prior_column):
    height={};ends=[]
    for x,start,ys,end,ye,levels in LANES:
        need((before.get((x,start)),before.get((x,end)))==(ys,ye),'exact West Fan endpoint elevation drift')
        need(prior_column(x,start) and not prior_column(x,end),'source is not retained ground and detached edge')
        seq=(ys,*levels,ye)
        need(len(levels)==start-end-1 and all(0<=y-z<=1 for z,y in zip(seq,seq[1:])),'unsupported primary lane grade')
        height.update({(x,z):y for z,y in zip(range(start-1,end,-1),levels,strict=True)})
        ends.append(((x,ys+1,start),(x,ye+1,end)))
    core=set(height)
    for x,z,y in SHOULDERS:
        need((x,z) not in height,'shoulder overlaps a lane or repeats')
        height[x,z]=y
    need(not set(height)&before.keys(),'the fan overlaps existing occupied columns')
    need(all(abs(y-height.get((x+1,z),y))<=1 for (x,z),y in height.items()),'fan lateral grade exceeds one')
    add={}
    for (x,z),y in height.items():
        p=x,z
        d=14 if p in core else 13 if any((x+dx,z+dz) in core for dx,dz in ((-1,0),(1,0),(0,-1),(0,1))) else 11
        for y0 in range(y-d+1,y+1):
            m='andesite'
            if p in CHALK:
                if y0==y:m='calcite'
                elif y-d//3<=y0<y:m='tuff'
            elif p in GRAVEL and y0>=y-2:m='tuff'
            add[x,y0,z]=m
    return add,height,ends


def dimensions():
    cols={(x,z) for x,s,_,e,_,_ in LANES for z in range(e,s+1)}
    return {(x//16,z//16) for x,z in cols|{(a,b) for a,b,_ in SHOULDERS}}


def build(first,late,out):
    need(digest(first)==FIRST and digest(late)==LATE,'exact first sill and signed late review required')
    with ZipFile(first) as a,ZipFile(late) as b:
        raw=a.read(REG);need(h(raw)==FIRST_REGION,'wrong exact first sill native bytes')
        old=records(raw);prior=records(b.read(REG))
        chunks=dimensions();existing=local(old,chunks)
        added,grade,ends=author(top(existing),lambda x,z:chunk_key(x//16,z//16) in prior)
        need(all(existing.get((x,y-1,z)) not in ('spruce_leaves','short_grass','fern')
                 and all((x,y+d,z) not in existing for d in (0,1))
                 for pair in ends for x,y,z in pair),'plant or headroom invalidates a signed endpoint')
        changed=write_region(raw,added);after=records(changed)
        need(local(after,chunks)==existing|added,'new native packets do not read as exact additive fan')
        touched={chunk_key(x//16,z//16) for x,z in grade}
        need(all(after.get(k)==v for k,v in old.items() if k not in touched),'protected old/native sill packet changed')
        first_chunks={chunk_key(x//16,z//16) for x,lo,_,hi,_,_ in FIRST_ROWS for z in range(lo,hi+1)}
        need(not touched&first_chunks and all(old[k]==after[k] for k in first_chunks),'first sill terrain was touched')
        rec=json.loads(a.read('geometry-receipt.json'));regions=rec['regions']
        need(len(regions)==55 and set(a.namelist())==set(regions)|{'README.txt','geometry-receipt.json'},'unexpected input members')
        rec['terrain_chunks']+=len(after)-len(old);rec['dry_blocks']+=len(added)
        regions[REG]={'chunks':len(after),'dry_blocks':regions[REG]['dry_blocks']+len(added),'sha256':h(changed)}
        rec['composition']={'parentFirstSill':FIRST,'changedRegion':REG,'originalOccupiedVoxelsChanged':0,
                             'firstSillPacketsChanged':0,'visualApproval':False,'runtimeVerified':False}
        with ZipFile(out,'x') as z:
            for n in sorted(regions):
                data=changed if n==REG else a.read(n)
                need(h(data)==regions[n]['sha256'],'unverified region '+n)
                zip_item(z,n,data)
            zip_item(z,'geometry-receipt.json',json.dumps(rec,sort_keys=True).encode())
            zip_item(z,'README.txt',b'Two independent Articuno ties; offline geometry only, not a playable world.')
    return {'archive':digest(out),'parentFirstSill':FIRST,'preservedLateReview':LATE,'changedRegion':REG,
            'oldRegion':FIRST_REGION,'newRegion':h(changed),'unchangedRegions':54,'touchedChunks':len(touched),
            'firstSillPacketsPreserved':len(first_chunks),'oldOccupiedVoxelsChanged':0,'newColumns':len(grade),
            'shoulderColumns':len(SHOULDERS),'newVoxels':len(added),'laneEndpoints':ends,
            'nativeChunks':rec['terrain_chunks'],'dryBlocks':rec['dry_blocks'],'visualApproval':False,'runtimeVerified':False,
            'deploymentAuthorized':False}


if __name__=='__main__':
    p=ArgumentParser(description=__doc__)
    for n in ('first','late','out'):p.add_argument('--'+n,type=Path,required=True)
    print(json.dumps(build(**vars(p.parse_args())),indent=2))
