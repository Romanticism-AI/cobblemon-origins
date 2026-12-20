"""Exact changed native packets only, retains separate full-world evidence."""
from pathlib import Path
from argparse import ArgumentParser
from zipfile import ZipFile
from hashlib import sha256
import json,sys
ROOT=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(ROOT/'continental'),str(ROOT/'platform')]
from galespine_lee_spall import records,payload
from zapdos_ecological_surface import rebuild_region
from offline_anvil import parse_chunk
from rimefold_basin import zip_item
BASE='0d34f8dfdb498e1dac276293070531994c6329c85c9865db61fbf52064844244'
NEXT='6b8bf520bcbcfc4f00de21cf991384bf358f2f73eb9f3398bc35fb046edc7661'
DELTA={'region/r.-2.1.mca':8,'region/r.1.0.mca':6,'region/r.-3.-1.mca':10}
def sha(raw):return sha256(raw).hexdigest()
def build(base,next,out):
    assert sha(base.read_bytes())==BASE and sha(next.read_bytes())==NEXT
    with ZipFile(base) as old,ZipFile(next) as new,ZipFile(out,'x') as z:
        m=json.loads(new.read('geometry-receipt.json'))
        assert {n for n in m['regions'] if old.read(n)!=new.read(n)}==set(DELTA)
        regions={}
        for n,count in DELTA.items():
            a=records(old.read(n));b=records(new.read(n));assert a.keys()<=b.keys()
            changed={i:v for i,v in b.items() if a.get(i)!=v};assert len(changed)==count
            rx,rz=map(int,n.removesuffix('.mca').split('.')[1:])
            cells=sum(len(parse_chunk(payload(v),rx*32+i%32,rz*32+i//32,persistent_spruce=True,wetland_plants=True,extra_dry={'moss_block'})) for i,v in changed.items())
            raw=rebuild_region(new.read(n),changed);regions[n]={'sha256':sha(raw),'dry_blocks':cells,'chunks':len(changed)}
            zip_item(z,n,raw)
        m['regions']=regions;m['dry_blocks']=sum(v['dry_blocks'] for v in regions.values());m['terrain_chunks']=sum(v['chunks'] for v in regions.values())
        zip_item(z,'geometry-receipt.json',json.dumps(m,sort_keys=True).encode()+b'\n')
        zip_item(z,'README.txt',b'Exact 24 sanctuary edited native packets only; not installable.\n')
    return {'archive':sha(out.read_bytes()),'chunks':m['terrain_chunks'],'dryBlocks':m['dry_blocks']}
if __name__=='__main__':
 p=ArgumentParser(description=__doc__)
 for k in ('base','next','out'):p.add_argument(k,type=Path)
 a=p.parse_args();print(json.dumps(build(a.base,a.next,a.out),indent=2))
