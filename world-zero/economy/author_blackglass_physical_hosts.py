"""OFF direct 31db physical Blackglass Copper hosts, exact additive full cubes."""
from argparse import ArgumentParser
from collections import defaultdict
from itertools import product
from io import BytesIO
from pathlib import Path
from zipfile import ZipFile,ZipInfo,ZIP_DEFLATED
import json,zlib
from author_current_commercial_shelf import decode,h
from offline_anvil import chunk_nbt,SECTOR
from galespine_lee_spall import records,payload,chunk_key
from iceglass_commercial_miner import SHELF_GEOMETRY,need
BASE=SHELF_GEOMETRY
ADDITIONS={(-1077,99,665):'minecraft:copper_ore',(-1031,94,713):'minecraft:copper_ore',(-967,91,675):'minecraft:copper_ore'}
NAMES=tuple(sorted({f'region/r.{x//512}.{z//512}.mca' for x,y,z in ADDITIONS}))
def build(raw):
    need(h(raw)==BASE,'exact current 31db only')
    with ZipFile(BytesIO(raw)) as z:
      m=json.loads(z.read('geometry-receipt.json'));regions={n:z.read(n) for n in m['regions']}
    need(all(h(v)==m['regions'][n]['sha256'] for n,v in regions.items()),'current region checksum mismatch')
    touched=[];changed={}
    for name in NAMES:
      old=regions[name];packets=records(old);out=dict(packets);by=defaultdict(dict)
      for (x,y,z),material in ADDITIONS.items():
        if f'region/r.{x//512}.{z//512}.mca'==name:by[x//16,z//16][x%16,y,z%16]=material
      for (cx,cz),add in sorted(by.items()):
        k=chunk_key(cx,cz);src=payload(packets[k]);prior=decode(src,cx,cz,shelf=True)
        need(not prior.keys()&add.keys() and all(v.startswith('minecraft:') for v in prior.values()),'occupied host or raw state namespace changed')
        need(any(src==chunk_nbt(cx,cz,prior,persistent_spruce=p,wetland_plants=w,cook_plants=c,commercial_shelf=True) for p,w,c in product((False,True),repeat=3)),'old native metadata not reproducible')
        dst=chunk_nbt(cx,cz,prior|add,persistent_spruce=True,wetland_plants=True,cook_plants=True,commercial_shelf=True)
        need(decode(dst,cx,cz,shelf=True)==prior|add,'native readback delta changed')
        blob=zlib.compress(dst,9);p=(len(blob)+1).to_bytes(4,'big')+b'\2'+blob;out[k]=p+bytes(-len(p)%SECTOR)
        touched.append(dict(chunk=[cx,cz],oldExact=len(prior),added=len(add),before=h(src),after=h(dst)))
      header=bytearray(SECTOR);contents=[];sector=2
      for k,p in sorted(out.items()):
        n=len(p)//SECTOR;need(0<n<256,'invalid chunk span');header[k*4:k*4+4]=sector.to_bytes(3,'big')+bytes([n]);sector+=n;contents.append(p)
      new=bytes(header)+old[SECTOR:2*SECTOR]+b''.join(contents);need(records(new)==out,'packet table mismatch')
      changed[name]={'before':h(old),'after':h(new)};regions[name]=new;m['regions'][name]['sha256']=h(new);m['regions'][name]['dry_blocks']+=sum(map(len,by.values()))
    m['dry_blocks']+=3;m['composition']['blackglassPhysicalHosts']={'parent':BASE,'blocks':sorted((list(k),v) for k,v in ADDITIONS.items()),'addedDryBlocks':3,'unrelatedRegions':len(regions)-len(NAMES),'runtimeActivated':False}
    result=BytesIO()
    with ZipFile(result,'w') as z:
      def put(n,v):z.writestr(ZipInfo(n,(2026,1,1,0,0,0)),v,ZIP_DEFLATED,compresslevel=9)
      for n,v in sorted(regions.items()):put(n,v)
      put('geometry-receipt.json',json.dumps(m,sort_keys=True).encode());put('README.txt',b'OFF physical Blackglass Copper source; no dynamic placement, install or authority.')
    proof=dict(schema='origins/blackglass-physical-hosts/1',base=BASE,archive=h(result.getvalue()),regions=changed,touched=touched,added=3,oldChanged=0,unrelatedRegions=len(regions)-len(NAMES),dryBlocks=m['dry_blocks'],runtimeActivated=False)
    return result.getvalue(),proof
if __name__=='__main__':
    p=ArgumentParser(description=__doc__)
    for k in ('base','out','proof'):p.add_argument(k,type=Path)
    a=p.parse_args();raw,proof=build(a.base.read_bytes())
    with a.out.open('xb') as f:f.write(raw)
    with a.proof.open('x') as f:json.dump(proof,f,sort_keys=True)
    print(json.dumps(proof,sort_keys=True))
