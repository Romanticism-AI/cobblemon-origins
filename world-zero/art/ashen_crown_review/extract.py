import argparse, hashlib, json, sys
from pathlib import Path
from zipfile import ZipFile
p=argparse.ArgumentParser()
for arg in ('checkout','before','after','output'): p.add_argument(arg,type=Path)
a=p.parse_args()
sys.path[:0]=[str(a.checkout/'world-zero'/d) for d in ('','wildlife','platform','continental')]
from audit_counterpart_habitats import chunk_payload
from offline_anvil import parse_chunk
from moltres.ashen_crown_collapse import sculpture

PIN=['865e134ae41bb38956b0c450110a9efe687b150a314ac51c755fcec0c727f2f6','1b69a8e24fbe70696c31df43f9f7cfbfcee349a5e33dfff9d62867c886cb722d']
bounds=(48,147,-64,319,2096,2191)
def load(archive,pin):
    assert hashlib.sha256(archive.read_bytes()).hexdigest()==pin
    x0,x1,y0,y1,z0,z1=bounds
    out={}
    with ZipFile(archive) as z:
        regions={n.rsplit('/',1)[-1]:z.read(n) for n in z.namelist() if n.endswith('.mca')}
    for cx in range(x0//16,x1//16+1):
        for cz in range(z0//16,z1//16+1):
            reg=regions.get(f'r.{cx//32}.{cz//32}.mca')
            k=4*((cx%32)+(cz%32)*32)
            if not reg or reg[k:k+4]==bytes(4): continue
            for (x,y,w),mat in parse_chunk(chunk_payload(reg,cx,cz),cx,cz).items():
                x+=cx*16; w+=cz*16
                if x0<=x<=x1 and y0<=y<=y1 and z0<=w<=z1:
                    out[x,y,w]=mat.removeprefix('minecraft:')
    return out
old,new=(load(f,pin) for f,pin in zip((a.before,a.after),PIN))
assert all(p in new and new[p]==m for p,m in old.items())
delta={p:m for p,m in new.items() if p not in old}
assert delta==sculpture()
print(len(old),len(new),len(delta),sorted(set(old.values())|set(new.values())))
a.output.write_text(json.dumps(dict(bounds=bounds,source_sha256=PIN,added=len(delta),frames=[sorted([*p,m] for p,m in v.items()) for v in (old,new)])))
