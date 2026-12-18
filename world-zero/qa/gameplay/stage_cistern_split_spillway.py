"""Exact short Split Spillway architectural alternate, staged without boot."""
from itertools import product
import json,shutil,sys
from pathlib import Path
from zipfile import ZipFile
HERE=Path(__file__).resolve().parent
sys.path[:0]=[str(HERE.parents[1]/'continental'),str(HERE.parent)]
from emberwell_overflow import HOST,REGION,REGION_SOURCE,WORLD,read,pinned
from galespine_lee_spall import first_hit
from verify_with_minecraft import SERVER_SHA256
ZIP='c8b93c5202f5ff5a49c4664ebb572edc689207584079854a6c00b37fb973498d'
NEW='ddc126b0ed629f57e8c65cffb4c43e0178d7a30293809459212933661499400a'
SOURCE_ZIP='72b819f9e4a274559aef514a3a07af9ca3bebb96217d6b075b01703e2bc9684d'
SOURCE_REGION='7e961589b186d4d9999cd3df71fbccd8b188f32734f0524e8145a79e438bb44f'
STANCE=(-867,87,757)
CLAY=(-861,84,761)
AIM=(-860.5,84.8,761.5)
def stage(dry,original,candidate,dest):
    if (dry/'source.sha256').read_text().strip()!=HOST or any(p.is_symlink() for p in dry.rglob('*')):
        raise ValueError('requires exact prepared six-region fixture')
    if any(p.exists() for p in (dry/'eula.txt',dry/'logs',dry/WORLD/'playerdata')):
        raise ValueError('refusing previously played fixture')
    pinned((dry/'server.jar').read_bytes(),SERVER_SHA256)
    pinned((dry/WORLD/REGION).read_bytes(),REGION_SOURCE)
    pinned(original.read_bytes(),SOURCE_ZIP)
    pinned(candidate.read_bytes(),ZIP)
    with ZipFile(original) as z: _,old=read(pinned(z.read(REGION),SOURCE_REGION))
    with ZipFile(candidate) as z:
        raw=pinned(z.read(REGION),NEW)
        proof=json.loads(z.read('Cistern-Split-Spillway-Proof.json'))
    _,new=read(raw)
    low=[tuple(p) for p in proof['trails'][2][91:119]]
    if len(low)!=28 or STANCE not in low:
        raise ValueError('missing signed local approach')
    if any(new.get((x,y-1,z))!=old.get((x,y-1,z)) or any((x,y+i,z) in new for i in range(3))
           for x,y,z in low):
        raise ValueError('signed route clearance altered')
    eye=(STANCE[0]+.5,STANCE[1]+1.62,STANCE[2]+.5)
    occlusion=first_hit(old,eye,AIM)
    if occlusion!=(-865,87,759) or occlusion in new or new.get(CLAY)!='clay':
        raise ValueError('wrong old occlusion or candidate bed')
    if not all(first_hit(new,(eye[0]+a,eye[1],eye[2]+c),AIM)==CLAY for a,c in product((-.22,0,.22),repeat=2)):
        raise ValueError('actual diagonal notch cannot reach exact clay first across signed stance offsets')
    def plan(q):return [(x,y,z,new[x,y-1,z]) for x,y,z in q]
    shutil.copytree(dry,dest)
    (dest/WORLD/REGION).write_bytes(raw)
    (dest/'Cistern-Split-Spillway-Tread.json').write_text(json.dumps({'out':plan(low),'back':plan(low[::-1])}))
if __name__=='__main__':stage(*map(Path,sys.argv[1:]))
