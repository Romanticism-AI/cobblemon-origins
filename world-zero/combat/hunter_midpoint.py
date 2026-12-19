"""Exact private Aim Drill replacement with additional intermediate obstruction sampling."""
from argparse import ArgumentParser
from hashlib import sha256
from pathlib import Path
from zipfile import ZipFile, ZipInfo, ZIP_DEFLATED
from io import BytesIO

BASE='4338897d5f2ec4f6f3a62ad1dd09e492812f7c28ba9943d193a990b26be33291'
NS='origins_canonical_drills'
ROOT=f'data/{NS}/function/'

def build(base):
    raw=base.read_bytes()
    if sha256(raw).hexdigest()!=BASE: raise ValueError('exact reviewed base Drills required')
    with ZipFile(BytesIO(raw)) as z:
        files={n:z.read(n).decode() for n in z.namelist()}
    def fn(n):return ROOT+n+'.mcfunction'
    def call(n):return 'function '+NS+':'+n
    scoped='execute unless '+call('bound_cast')+' run return 0'
    trace=files[fn('trace')]
    shot='execute anchored eyes positioned ^ ^ ^0.5 anchored feet run '+call('trace')
    role=files[fn('role/3')]
    if role.count(shot)!=1 or not trace.startswith(scoped):
        raise ValueError('reviewed Hunter trace changed')
    midpoint='positioned ^ ^ ^0.25 anchored feet if '+call('hunter_midpoint/air')
    files[fn('role/3')]=role.replace(shot,
        'execute anchored eyes '+midpoint+' positioned ^ ^ ^0.25 run '+ call('hunter_midpoint/trace'))
    files[fn('hunter_midpoint/trace')]=trace.replace(scoped,scoped+
        '\nexecute unless score @s owzp_class matches 3 run return 0',1).replace(
        'positioned ^ ^ ^0.5 run '+call('trace'),
        midpoint+' positioned ^ ^ ^0.25 run '+call('hunter_midpoint/trace'))
    files[fn('hunter_midpoint/air')]=(
        'execute unless loaded ~ ~ ~ run return 0\n'
        'execute unless block ~ ~ ~ minecraft:air unless block ~ ~ ~ minecraft:cave_air run return 0\n'
        'return 1\n')
    return files

if __name__=='__main__':
    p=ArgumentParser(description=__doc__)
    p.add_argument('--base',type=Path,required=True);p.add_argument('--out',type=Path,required=True)
    a=p.parse_args()
    data=build(a.base)
    with ZipFile(a.out,'x') as z:
        for n,s in sorted(data.items()):
            z.writestr(ZipInfo(n,(2026,1,1,0,0,0)),s,compress_type=ZIP_DEFLATED)
