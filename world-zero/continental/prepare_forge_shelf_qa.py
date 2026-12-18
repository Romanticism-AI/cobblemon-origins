"""Verify frozen archive, native shelf voxels and exact private addon before launch."""
from argparse import ArgumentParser
from hashlib import sha256
import json
from pathlib import Path
import struct
import sys
import zlib
from zipfile import ZipFile
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'platform'))
from offline_anvil import parse_chunk

SOURCE='865e134ae41bb38956b0c450110a9efe687b150a314ac51c755fcec0c727f2f6'
PACK='31b318263c0ddb1193eed41ec6e5e1d982de2ffb39cb948829e1a2a5225f9cb3'


def verify(archive,pack):
    if sha256(archive.read_bytes()).hexdigest()!=SOURCE or sha256(pack.read_bytes()).hexdigest()!=PACK:
        raise ValueError('Require exact hosted terrain and sample addon')
    with ZipFile(pack) as z:
        scope=json.loads(z.read('origins-forge-shelf-source.json'))
    with ZipFile(archive) as z:
        chunks={}
        for (x,y,t),b in scope['floor_materials']:
            cx,cz=x//16,t//16
            key=cx,cz
            if key not in chunks:
                region=z.read(f'ORIGINS-Private-Rehearsal/region/r.{cx//32}.{cz//32}.mca')
                rec=(cx%32+32*(cz%32))*4
                offset=int.from_bytes(region[rec:rec+3],'big')*4096
                if not offset or region[offset+4]!=2:
                    raise ValueError('Missing exact hosted support chunk')
                length=struct.unpack_from('>I',region,offset)[0]
                chunks[key]=parse_chunk(zlib.decompress(region[offset+5:offset+4+length]),cx,cz)
            chunk=chunks[key]
            if chunk.get((x%16,y-1,t%16))!='minecraft:'+b or any((x%16,y+dy,t%16) in chunk for dy in (0,1,2)):
                raise ValueError('Hosted support or three-block clearance differs')
    return len(scope['floor_materials'])


if __name__=='__main__':
    p=ArgumentParser(description=__doc__)
    p.add_argument('archive',type=Path)
    p.add_argument('pack',type=Path)
    a=p.parse_args()
    print(f'{verify(a.archive,a.pack)} exact hosted floor and headroom witnesses')
