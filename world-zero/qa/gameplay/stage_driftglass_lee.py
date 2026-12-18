"""Stage only the exact private Driftglass-Lee candidate from an unplayed six-region fixture."""
import json,shutil,sys
from pathlib import Path
from zipfile import ZipFile

HERE=Path(__file__).resolve().parent
sys.path[:0]=[str(HERE.parents[1]/'continental'),str(HERE.parent)]
from rimefold_basin import HOST,SOURCE,REGION,WORLD,read,pinned
from verify_with_minecraft import SERVER_SHA256

ZIP='c5edab31374df63ea8857b3898df37ba74ad0554a9f738ea4c93d94e5cd454dd'
NEW='0050bd2369b6c8409c921fdd8182fecbf1863e6dd0ebb31dd6202551156a6a54'
def stage(dry,candidate,dest):
    if (dry/'source.sha256').read_text().strip()!=HOST or any(p.is_symlink() for p in dry.rglob('*')):
        raise ValueError('requires exact six-region dry fixture')
    if any(p.exists() for p in (dry/'eula.txt',dry/'logs',dry/WORLD/'playerdata')):
        raise ValueError('refusing previously played fixture')
    pinned((dry/'server.jar').read_bytes(),SERVER_SHA256)
    pinned(candidate.read_bytes(),ZIP)
    pinned((dry/WORLD/REGION).read_bytes(),SOURCE)
    with ZipFile(candidate) as z:
        raw=pinned(z.read(REGION),NEW)
        proof=json.loads(z.read('Driftglass-Lee-Proof.json'))
        if proof['alternateRegion']!=NEW or proof['doorWitnessesPreserved']!=4:
            raise ValueError('exact signed architectural alternate required')
    _,cells=read(raw,True)
    out=[(-1838,116,z,cells[-1838,115,z]) for z in range(-854,-831)]
    if any((x,y+i,z) in cells for x,y,z,_ in out for i in (0,1,2)):
        raise ValueError('signed Watch corridor lacks three clear blocks')
    rows={'out':out,'back':out[::-1]}
    shutil.copytree(dry,dest)
    (dest/WORLD/REGION).write_bytes(raw)
    (dest/'Driftglass-Lee-Tread.json').write_text(json.dumps(rows))
if __name__=='__main__':
    stage(*map(Path,sys.argv[1:]))
