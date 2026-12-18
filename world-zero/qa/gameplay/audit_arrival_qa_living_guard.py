"""No-boot canonical delta validator: known 4bee historical bytes vs one QA-only living-guard variant."""
import sys
from hashlib import sha256
from zipfile import ZipFile
from pathlib import Path
SRC='4bee5b9ead9a858d50e32e26c6c3ec05fa4dd193ffe601281217576f94ccf37c'
QA='80e03f553a8aa69e397b3f6e175590de228c1f5ac221234cd157ef26a1b525a4'
NAME='data/origins_canonical_arrival/function/player/tick.mcfunction'
ORIGINAL=b'execute if score @s owca_death matches 1.. if entity @s[nbt={DeathTime:0s}] run function origins_canonical_arrival:player/respawn'
NEW=ORIGINAL.replace(b' run function',b' unless entity @s[nbt={Health:0.0f}] run function')

def audit(src,qa):
    for path,h in ((src,SRC),(qa,QA)):
        if not path.is_file() or path.is_symlink() or sha256(path.read_bytes()).hexdigest()!=h:
            raise ValueError('expected exact local immutable Arrival pack')
    with ZipFile(src) as a, ZipFile(qa) as b:
        names=a.namelist()
        if len(names)!=len(set(names)) or sorted(names)!=sorted(b.namelist()):
            raise ValueError('candidate pack member inventory changed')
        if [n for n in names if a.read(n)!=b.read(n)]!=[NAME]:
            raise ValueError('only exact single tick member may change')
        x=a.read(NAME).splitlines(keepends=True);y=b.read(NAME).splitlines(keepends=True)
        if x[-1].rstrip()==ORIGINAL and y[-1].rstrip()==NEW and x[:-1]==y[:-1]:
            return
        raise ValueError('the exact last alive guard is the only allowed change')
if __name__=='__main__':
    audit(Path(sys.argv[1]),Path(sys.argv[2]))
