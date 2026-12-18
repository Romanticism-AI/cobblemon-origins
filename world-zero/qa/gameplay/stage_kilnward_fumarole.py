"""Stage only the exact private Kilnward candidate from an unplayed six-region fixture."""
import json,shutil,sys
from pathlib import Path
from zipfile import ZipFile

HERE=Path(__file__).resolve().parent
sys.path[:0]=[str(HERE.parents[1]/'continental'),str(HERE.parent)]
from kilnward_fumarole_basin import HOST,SOURCE,REGION,WORLD,read,pinned
from verify_with_minecraft import SERVER_SHA256

ZIP='bfbccb13f94b0ab462b0e1385d962322d8c306263d9c450fb7b67bcf5f0cf731'
NEW='31350ce557a3dceb2d5808920adb28bd4a490076e289431602bb8b7074cda8b2'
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
        north,south,low,rim=json.loads(z.read('Kilnward-Fumarole-Proof.json'))['paths']
    _,cells=read(raw)
    def plan(path):
        return [(x,y,z,cells[x,y-1,z]) for x,y,z in path]
    rows={'out':plan(north[:-1]+low[:-1]+south[::-1]),'back':plan(south[:-1]+rim[::-1][:-1]+north[::-1])}
    shutil.copytree(dry,dest)
    (dest/WORLD/REGION).write_bytes(raw)
    (dest/'Kilnward-Fumarole-Tread.json').write_text(json.dumps(rows))
if __name__=='__main__':
    stage(*map(Path,sys.argv[1:]))
