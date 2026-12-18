"""Stage only the exact private Cistern Outwash on the unplayed reviewed-six."""
import json,shutil,sys
from pathlib import Path
from zipfile import ZipFile
HERE=Path(__file__).resolve().parent
sys.path[:0]=[str(HERE.parents[1]/'continental'),str(HERE.parent)]
from emberwell_overflow import HOST,REGION,REGION_SOURCE,WORLD,HOME,EAST,WEST,read,pinned
from galespine_lee_spall import walk
from verify_with_minecraft import SERVER_SHA256

ZIP='72b819f9e4a274559aef514a3a07af9ca3bebb96217d6b075b01703e2bc9684d'
NEW='7e961589b186d4d9999cd3df71fbccd8b188f32734f0524e8145a79e438bb44f'
def stage(dry,candidate,dest):
    if (dry/'source.sha256').read_text().strip()!=HOST or any(p.is_symlink() for p in dry.rglob('*')):
        raise ValueError('requires exact six-region dry fixture')
    if any(p.exists() for p in (dry/'eula.txt',dry/'logs',dry/WORLD/'playerdata')):
        raise ValueError('refusing previously played fixture')
    pinned((dry/'server.jar').read_bytes(),SERVER_SHA256)
    pinned(candidate.read_bytes(),ZIP)
    original=pinned((dry/WORLD/REGION).read_bytes(),REGION_SOURCE)
    with ZipFile(candidate) as z:
        raw=pinned(z.read(REGION),NEW)
        evidence=json.loads(z.read('Cistern-Outwash-Proof.json'))
    _,old=read(original)
    _,blocks=read(raw)
    if any(blocks.get(p)!=m for p,m in old.items()):
        raise ValueError('old Emberwell geometry changed')
    path_e=walk(old,HOME,EAST)
    path_w=walk(old,HOME,WEST)
    if (len(path_e),len(path_w))!=(18,19) or walk(blocks,HOME,EAST)!=path_e or walk(blocks,HOME,WEST)!=path_w:
        raise ValueError('original signed home paths changed')
    east,west,low,high=evidence['trails']
    east,west,low,high=([tuple(p) for p in route] for route in (east,west,low,high))
    out=path_e[:-1]+east[:-1]+low[:-1]+west[::-1]
    back=west[:-1]+high[::-1][:-1]+east[::-1][:-1]+path_e[::-1]
    if (len(out),len(back))!=(317,521) or out[-1]!=WEST or back[0]!=WEST or out[0]!=HOME or back[-1]!=HOME:
        raise ValueError('the exact old home/contacts and two distinct paths changed')
    def plan(q):return [(x,y,z,blocks[x,y-1,z]) for x,y,z in q]
    shutil.copytree(dry,dest)
    (dest/WORLD/REGION).write_bytes(raw)
    (dest/'Cistern-Outwash-Tread.json').write_text(json.dumps({'out':plan(out),'back':plan(back)}))
if __name__=='__main__':stage(*map(Path,sys.argv[1:]))
