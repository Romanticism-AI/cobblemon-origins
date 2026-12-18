"""Exact reviewed-six copy with one OFF overlay and a native movement plan."""
import json,shutil,sys
from pathlib import Path
from zipfile import ZipFile

HERE=Path(__file__).resolve().parent
sys.path[:0]=[str(HERE.parents[1]/'continental'),str(HERE.parents[1]/'moltres'),str(HERE.parent)]
from ashen_crown_traverse import HOST,REGION,FILE,SEATS,RETREAT,exact
from galespine_lee_spall import records,payload,walk
from offline_anvil import parse_chunk
from verify_with_minecraft import SERVER_SHA256
from ashen_crown_interior import RIM
from ashford_channel import interpolate

ZIP='1d6455a679a4a6a5c09c3b7d7ffabe952500cfd53cd6957521658d31edf5e5f0'
PACK='ORIGINS-Ashen-Crown-Traverse-OFF.zip'
WORLD='ORIGINS-Private-Rehearsal'

def stage(dry,overlay,dst):
    if (dry/'source.sha256').read_text().strip()!=HOST or any(p.is_symlink() for p in dry.rglob('*')):
        raise ValueError('requires exact dry reviewed-six fixture')
    if any(p.exists() for p in (dry/'eula.txt',dry/'logs',dry/WORLD/'playerdata')):
        raise ValueError('refusing previously played fixture')
    exact((dry/'server.jar').read_bytes(),SERVER_SHA256)
    raw=exact((dry/FILE).read_bytes(),REGION)
    content=exact(overlay.read_bytes(),ZIP)
    with ZipFile(overlay) as z:
        proof=json.loads(z.read('origins-ashen-crown-traverse-evidence.json'))
        if proof['source']!=HOST or proof['region']!=REGION or not proof['privateDefaultOff']:
            raise ValueError('incorrect OFF candidate scope')
    blocks={}
    for k,p in records(raw).items():
        cx,cz=k%32,128+k//32
        if 6<=cx<=13 and 131<=cz<=138:
            for (x,y,z),m in parse_chunk(payload(p),cx,cz).items():
                blocks[16*cx+x,y,16*cz+z]=m.removeprefix('minecraft:')
    vault,egg=SEATS[2][0],SEATS[3][0]
    rim=interpolate(RIM)[::-1]
    if rim[-1]!=RETREAT:raise ValueError('independent rim exit changed')
    out=walk(blocks,vault,egg)
    back=walk(blocks,egg,rim[0])[:-1]+rim
    if len(out)!=38 or set(out[0:-1])&set(back[1:]):
        raise ValueError('entered route is not distinct from the signed dry rim')
    for path in (out,back):
        for (x,y,z),(a,b,c) in zip(path,path[1:]):
            if ((x,y-1,z) not in blocks or (a,b-1,c) not in blocks or abs(y-b)>1
                or abs(x-a)+abs(z-c)!=1 or any(t in blocks for t in
                 ((x,y,z),(a,b,c),(x,min(y,b)+2,z),(a,min(y,b)+2,c)))):
                raise ValueError(f'unsafe route at {(x,y,z),(a,b,c)}')
    rows=lambda p:[(x,y,z,blocks[x,y-1,z]) for x,y,z in p]
    shutil.copytree(dry,dst)
    (dst/WORLD/'datapacks'/PACK).write_bytes(content)
    (dst/'Ashen-Crown-Traverse-Tread.json').write_text(json.dumps({'out':rows(out),'back':rows(back)}))

if __name__=='__main__':stage(*map(Path,sys.argv[1:]))
