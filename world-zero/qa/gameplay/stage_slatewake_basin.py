"""Stage only the exact private Slatewake candidate from an unplayed six-region fixture."""
import json,shutil,sys
from pathlib import Path
from zipfile import ZipFile

HERE=Path(__file__).resolve().parent
sys.path[:0]=[str(HERE.parents[1]/'continental'),str(HERE.parent)]
from rimefold_basin import HOST,SOURCE,REGION,WORLD,read,pinned
from verify_with_minecraft import SERVER_SHA256

ZIP='7825d02f4e05dd8466178c13f4b245d2b66dd435d766af5621553c3679d8bc0e'
NEW='30725f1241859007f5f146e886b9ed4cfa445a7d4c87bd04dd25440665c1d8ab'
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
        north,south,low,rim=json.loads(z.read('Slatewake-Basin-Proof.json'))['paths']
    _,cells=read(raw,True)
    def plan(path):
        return [(x,y,z,cells[x,y-1,z]) for x,y,z in path]
    rows={'out':plan(north[:-1]+low[:-1]+south[::-1]),'back':plan(south[:-1]+rim[::-1][:-1]+north[::-1])}
    shutil.copytree(dry,dest)
    (dest/WORLD/REGION).write_bytes(raw)
    (dest/'Slatewake-Basin-Tread.json').write_text(json.dumps(rows))
if __name__=='__main__':
    stage(*map(Path,sys.argv[1:]))
