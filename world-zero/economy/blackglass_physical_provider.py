"""Separate corrected OFF legacy provider; all three physically authored ore hosts required."""
from argparse import ArgumentParser
from io import BytesIO
from pathlib import Path
from zipfile import ZipFile,ZipInfo,ZIP_DEFLATED
from hashlib import sha256
import json,re
from iceglass_commercial_miner import need
from author_blackglass_physical_hosts import ADDITIONS
BASE='1c77236516106a3e133dcaeb1b2d43532e69c120d937e58e17c4d63cbabb10c4'
SOURCE='c256b86fd82ea31ab627828e24502f9e6e56bc79dda6595536ea5ff332a76de4'
NS='origins_canonical_blackglass';P=f'data/{NS}/function/'
SITES=('basalt_shoulder','calcite_rib','dry_fan')
def h(v):return sha256(v).hexdigest()
def build(geometry,raw):
    need(h(geometry)==BASE and h(raw)==SOURCE,'exact physical candidate + paid source required')
    with ZipFile(BytesIO(raw)) as z:f={n:z.read(n) for n in z.namelist()}
    old=dict(f)
    for k in SITES:
        ore=f[P+'ore/'+k+'.mcfunction'];place=f[P+'place/'+k+'.mcfunction'];pre=f[P+'empty_or_existing/'+k+'.mcfunction']
        need(b'minecraft:copper_ore' in ore and b'run setblock' in place and b'minecraft:air' in pre,'old physical placeholder changed')
        f[P+'empty_or_existing/'+k+'.mcfunction']=ore
        f[P+'place/'+k+'.mcfunction']=b'execute if entity @a run return 0\nexecute unless score #armed owxb_gate matches 0 run return 0\nreturn run function '+NS.encode()+b':ore/'+k.encode()+b'\n'
    meta='origins-physical-blackglass-provider.json';f[meta]=json.dumps({'schema':'origins/blackglass-physical-provider/1','geometry':BASE,'source':SOURCE,'physicalHosts':sorted((list(k),v) for k,v in ADDITIONS.items()),'dynamicPlacement':False,'active':False,'nativeGatherAuthority':False,'availability':'unchanged shared native interaction lease/600-700 cycle; physical block remains intact; native alternative writer must keep legacy gate zero'},sort_keys=True).encode()
    need(not any(b'run setblock' in v or v.startswith(b'setblock ') for k,v in f.items() if k.endswith('.mcfunction')),'unexpected remaining dynamic placement')
    changed=[k for k,v in old.items() if f[k]!=v];need(len(changed)==6,'unexpected legacy paid source change')
    out=BytesIO()
    with ZipFile(out,'w') as z:
        for k,v in sorted(f.items()):z.writestr(ZipInfo(k,(2026,1,1,0,0,0)),v,ZIP_DEFLATED,compresslevel=9)
    return out.getvalue()
if __name__=='__main__':
    p=ArgumentParser(description=__doc__)
    for k in ('geometry','source','out'):p.add_argument(k,type=Path)
    a=p.parse_args();raw=build(a.geometry.read_bytes(),a.source.read_bytes())
    with a.out.open('xb') as f:f.write(raw)
    print(h(raw))
