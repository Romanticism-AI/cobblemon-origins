"""Exercise precise shelter geometry and refusal of real sight/roof mutations."""
from pathlib import Path
import sys
from zipfile import ZipFile

from embercrust_lee import BED,OLD,REGION,SADDLE,pinned,records,surface_window,verify


def main(saddle,candidate):
    pinned(saddle.read_bytes(),SADDLE)
    with ZipFile(saddle) as a,ZipFile(candidate) as b:
        old=surface_window(records(pinned(a.read(REGION),OLD)))
        new=surface_window(records(b.read(REGION)))
    assert all(new.get(k)==m for k,m in old.items())
    placed={k:new[k] for k in new.keys()-old.keys()}
    p=verify(old,placed)
    assert p['fromSaddleDryEdges']==32 and p['retreatEdges']==8 and p['addedVoxels']==484
    bx,by,bz=BED
    blocker=next(k for k in p['eyeRay'] if k not in old and k not in placed and
                 k[2]>=2235 and k[0]>=-654)
    mutated=[('blocked standby sightline',placed|{blocker:'basalt'}),
             ('roof removed',{k:v for k,v in placed.items() if not(k[0]==bx and k[2]==bz and k[1]>by+2)})]
    for label,add in mutated:
        try:verify(old,add)
        except ValueError:pass
        else:raise AssertionError('Allowed '+label)
    print('Embercrust Lee exact floor, route, additive voxels, blocked-ray and roof refusal PASS')


if __name__=='__main__':
    main(*map(Path,sys.argv[1:]))
