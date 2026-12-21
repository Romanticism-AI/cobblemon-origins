"""Exact direct seven-block native qualification successor. Never installs or activates."""
from argparse import ArgumentParser
from collections import defaultdict
from hashlib import sha256
from io import BytesIO
from itertools import product
import json
from pathlib import Path
from zipfile import ZipFile,ZipInfo,ZIP_DEFLATED
import zlib
from offline_anvil import chunk_nbt,parse_chunk,SECTOR
from galespine_lee_spall import records,payload,chunk_key
from forge_shelf_trial import FACES,BENCH,STAND
from iceglass_commercial_miner import REGION,need

BASE='264547f886991524bc74709b55372c2c9decde4daca1deaf92c3b19b5c10ff9d'
NAME='region/r.-4.-4.mca'
ADDITIONS={BENCH:'minecraft:smithing_table',**{p:m for _,_,sample,seam in FACES for p,m in ((sample,'minecraft:copper_ore'),(seam,'minecraft:iron_ore'))}}
def h(v):return sha256(v).hexdigest()
def decode(raw,cx,cz,*,shelf=False):
    return parse_chunk(raw,cx,cz,extra_dry={'moss_block'},persistent_spruce=True,wetland_plants=True,cook_plants=True,commercial_shelf=shelf)
def build(raw):
    need(h(raw)==BASE,'exact late training terrace V1 required')
    with ZipFile(BytesIO(raw)) as z:
        meta=json.loads(z.read('geometry-receipt.json'));regions={n:z.read(n) for n in meta['regions']}
    need(len(regions)==55 and all(h(v)==meta['regions'][n]['sha256'] for n,v in regions.items()) and h(regions[NAME])==REGION,'source region lineage mismatch')
    original=regions[NAME];packets=records(original);changed=dict(packets);updates=defaultdict(dict);witness=[]
    for (x,y,z),m in ADDITIONS.items():updates[x//16,z//16][x%16,y,z%16]=m
    for (cx,cz),added in sorted(updates.items()):
        index=chunk_key(cx,cz);oldraw=payload(packets[index]);old=decode(oldraw,cx,cz)
        need(not(old.keys()&added.keys()) and all(m.startswith('minecraft:') for m in old.values()),'exact air-only source and raw namespace required')
        need(any(oldraw==chunk_nbt(cx,cz,old,persistent_spruce=p,wetland_plants=w,cook_plants=c) for p,w,c in product((False,True),repeat=3)),'old native packet metadata cannot be exactly regenerated')
        newraw=chunk_nbt(cx,cz,old|added,persistent_spruce=True,wetland_plants=True,cook_plants=True,commercial_shelf=True)
        need(decode(newraw,cx,cz,shelf=True)==old|added,'new native cell mismatch')
        blob=zlib.compress(newraw,9);packet=(len(blob)+1).to_bytes(4,'big')+b'\2'+blob;changed[index]=packet+bytes(-len(packet)%SECTOR)
        witness.append(dict(chunk=[cx,cz],before=h(oldraw),after=h(newraw),oldExact=len(old),added=len(added)))
    header=bytearray(SECTOR);contents=[];sector=2
    for k,p in sorted(changed.items()):
        n=len(p)//SECTOR;need(0<n<256,'invalid chunk span');header[k*4:k*4+4]=sector.to_bytes(3,'big')+bytes([n]);sector+=n;contents.append(p)
    revised=bytes(header)+original[SECTOR:2*SECTOR]+b''.join(contents)
    need(records(revised)==changed and all(changed[k]==v for k,v in packets.items() if k not in {chunk_key(*p) for p in updates}),'unexpected chunk change')
    regions[NAME]=revised;entry=meta['regions'][NAME];entry.update(sha256=h(revised),dry_blocks=entry['dry_blocks']+len(ADDITIONS));meta['dry_blocks']+=len(ADDITIONS)
    meta['composition']['qualificationShelf']={'parent':BASE,'blocks':sorted((list(k),v) for k,v in ADDITIONS.items()),'desk':'smithing_table','noBlockEntities':True,'addedDryBlocks':7,'oldOccupiedBlocksChanged':0,'unchangedRegions':54,'runtimeActivated':False}
    out=BytesIO()
    with ZipFile(out,'w') as z:
        def put(n,v):z.writestr(ZipInfo(n,(2026,1,1,0,0,0)),v,ZIP_DEFLATED,compresslevel=9)
        for n,v in sorted(regions.items()):put(n,v)
        put('geometry-receipt.json',json.dumps(meta,sort_keys=True).encode());put('README.txt',b'OFF qualification shelf; no native block entities, install, runtime or authority.')
    result=out.getvalue()
    proof=dict(schema='origins/current-commercial-qualification-shelf/1',base=BASE,archive=h(result),oldRegion=REGION,newRegion=h(revised),regionsChanged=[NAME],unchangedRegions=54,addedBlocks=7,occupiedChanged=0,terrainChunks=meta['terrain_chunks'],dryBlocks=meta['dry_blocks'],chunks=witness,blocks=meta['composition']['qualificationShelf']['blocks'],runtimeActivated=False,nativePlayed=False,visualApproval=False)
    return result,proof
if __name__=='__main__':
    p=ArgumentParser(description=__doc__)
    for k in ('base','out','proof'):p.add_argument(k,type=Path)
    a=p.parse_args();data,proof=build(a.base.read_bytes())
    with a.out.open('xb') as f:f.write(data)
    with a.proof.open('x') as f:json.dump(proof,f,sort_keys=True,indent=2)
    print(json.dumps(proof,sort_keys=True))
