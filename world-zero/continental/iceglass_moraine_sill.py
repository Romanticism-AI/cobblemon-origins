"""One exact five-lane glacier-sill connection; detached substrate stays OFF."""
from argparse import ArgumentParser
from pathlib import Path
from hashlib import file_digest
from zipfile import ZipFile
import json
import sys

ROOT=Path(__file__).resolve().parents[1]
if (ROOT/'qa').is_dir():
    sys.path[:0]=[str(ROOT),str(ROOT/'qa'),str(ROOT/'platform')]

from compose_landscape_review import h, zip_item
from fulgar_floodplain_reach import write_region
from galespine_lee_spall import chunk_key,payload,records
from offline_anvil import parse_chunk

SOURCE='526e44589aa5dcd57e1a6c8298f16fb4e11599c556d6bf3efb57ef25c9801f3d'
CODEC='5bd3ecb106764be5ded388132850e2f3ecec9fbc11c4d2b8a39eedf440d5f32b'
LATE='3fbdcd3894eeaaf4f5dcee9786e428b1aa25195d92bae12dd5a3edfc8d23ee92'
REG='region/r.-4.-4.mca'
# X, retained and detached Z, exact endpoint support Y, explicit southerly grade.
# Two outer lanes shoulder slightly; the middle stays at 135 for easy transit.
ROWS=((-1611,-1869,136,-1854,135,(136,136,136,135,135,135,135,135,135,135,135,135,135,135)),
      (-1610,-1869,135,-1854,135,(135,135,135,135,135,135,135,135,135,135,135,135,135,135)),
      (-1609,-1869,135,-1854,135,(135,135,135,135,135,135,135,135,135,135,135,135,135,135)),
      (-1608,-1869,134,-1854,135,(134,134,135,135,135,135,135,135,135,135,135,135,135,135)),
      (-1607,-1869,134,-1854,135,(134,134,134,135,135,135,135,135,135,135,135,135,135,135)))


def digest(path):
    with path.open('rb') as stream:return file_digest(stream,'sha256').hexdigest()


def need(ok,why):
    if not ok:raise ValueError(why)


def chunk_columns(x,z,height):
    # Hand-authored short andesite sill: one chalk/tuff streak close to the
    # old road, bare gravel ribs in the centre, scattered snow uphill.
    for y in range(height-13,height+1):
        if y==height:
            mat=('snow_block' if (x,z) in {(-1611,-1855),(-1607,-1856),(-1611,-1862),(-1607,-1863)} else
                 'tuff' if (x,z) in {(-1610,-1866),(-1609,-1865),(-1608,-1864),(-1609,-1859),(-1608,-1858),(-1611,-1865),(-1607,-1859)}
                 else 'andesite')
        elif y>=height-2 and x<-1611:mat='tuff'
        else:mat='andesite'
        yield (x,y,z),mat


def author(existing,prior_column):
    add={};grade={};endpoints=[]
    for x,start,ys,end,ye,levels in ROWS:
        need((existing.get((x,start)),existing.get((x,end)))==(ys,ye),'signed seam elevation differs')
        need(prior_column(x,start) and not prior_column(x,end),'seam bank authority differs')
        endpoints.append(((x,ys+1,start),(x,ye+1,end)))
        seq=(ys,*levels,ye)
        need(len(levels)==end-start-1 and all(abs(b-a)<=1 for a,b in zip(seq,seq[1:])),'signed seam is not a regular grade')
        for z,y in zip(range(start+1,end),levels,strict=True):
            need((x,z) not in existing,'seam would fill an old occupied column')
            grade[x,z]=y;add.update(chunk_columns(x,z,y))
    need(all(abs(y-grade.get((x+1,z),y))<=1 for (x,z),y in grade.items()),'lateral crossing exceeds one block')
    return add,grade,endpoints


def local(packets,chunks):
    out={}
    for cx,cz in chunks:
        k=chunk_key(cx,cz)
        if k not in packets:continue
        for (x,y,z),m in parse_chunk(payload(packets[k]),cx,cz,persistent_spruce=True,
                                     wetland_plants=True,extra_dry={'moss_block'}).items():
            out[cx*16+x,y,cz*16+z]=m.removeprefix('minecraft:')
    return out


def top(vox):
    out={}
    for (x,y,z),m in vox.items():
        if m not in ('short_grass','fern'):out[x,z]=max(y,out.get((x,z),-65))
    return out


def build(source,codec,late,out):
    need(digest(source)==SOURCE and digest(codec)==CODEC and digest(late)==LATE,'exact matched, union codec and late-review archives required')
    with ZipFile(source) as a,ZipFile(codec) as b,ZipFile(late) as c:
        raw=a.read(REG);need(raw==b.read(REG),'target differs in independent codec union')
        prior=records(c.read(REG));pack=records(raw)
        need(all(pack.get(k)==v for k,v in prior.items()),'retained old packets differ before the sill')
        chunks={(x//16,z//16) for x,s,_,e,_,_ in ROWS for z in range(s,e+1)}
        old=local(pack,chunks);tops=top(old)
        add,grade,ends=author(tops,lambda x,z:chunk_key(x//16,z//16) in prior)
        need(all(old.get((x,y-1,z)) not in ('spruce_leaves','short_grass','fern') and
                     all((x,y+d,z) not in old for d in (0,1))
                 for pair in ends for x,y,z in pair),'vegetation or headroom invalidates endpoint')
        revised=write_region(raw,add)
        changed=records(revised)
        need(local(changed,chunks)==old|add,'changed native chunks are not an exact additive overlay')
        touched={chunk_key(x//16,z//16) for x,z in grade}
        need(all(changed.get(k)==v for k,v in pack.items() if k not in touched),'unaffected packet byte drift')
        receipt=json.loads(b.read('geometry-receipt.json'))
        members=receipt['regions']
        need(len(members)==55 and set(b.namelist())==set(members)|{'README.txt','geometry-receipt.json'},'foreign codec members')
        receipt['terrain_chunks']+=len(changed)-len(pack);receipt['dry_blocks']+=len(add)
        members[REG]={'chunks':len(changed),'dry_blocks':members[REG]['dry_blocks']+len(add),'sha256':h(revised)}
        receipt['composition']={'parentUnion':CODEC,'targetRegion':REG,'oldVoxelsChanged':0,
                                'newColumns':len(grade),'visualApproval':False,'runtimeVerified':False}
        with ZipFile(out,'x') as z:
            for n in sorted(members):
                data=revised if n==REG else b.read(n)
                need(h(data)==members[n]['sha256'],'unverified native region '+n)
                zip_item(z,n,data)
            zip_item(z,'geometry-receipt.json',json.dumps(receipt,sort_keys=True).encode())
            zip_item(z,'README.txt',b'Iceglass Moraine Sill offline geometry comparison; not a world or gameplay approval.')
    return {'baseUnion':CODEC,'matchedSource':SOURCE,'meaningfulBase':LATE,'archive':digest(out),
            'region':REG,'oldRegion':h(raw),'newRegion':h(revised),'untouchedRegions':54,
            'touchedChunks':len(touched),'oldOccupiedVoxelsChanged':0,'newColumns':len(grade),'newVoxels':len(add),
            'nativeChunks':receipt['terrain_chunks'],'dryBlocks':receipt['dry_blocks'],'laneEndpoints':ends,
            'visualApproval':False,'runtimeVerified':False,'deploymentAuthorized':False}


if __name__=='__main__':
    p=ArgumentParser(description=__doc__)
    for n in ('source','codec','late','out'):p.add_argument('--'+n,type=Path,required=True)
    args=p.parse_args()
    print(json.dumps(build(**vars(args)),indent=2))
