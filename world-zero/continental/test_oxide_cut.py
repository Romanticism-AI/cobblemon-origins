"""Exact native mining-face geometry and physical-mutation regression."""
from pathlib import Path
import sys
from zipfile import ZipFile

from oxide_cut import BASE,NATIVE,REGION,HOST,BACK,STANCE,examine,pinned,records,surface_window


def main(base,candidate):
    pinned(base.read_bytes(),BASE)
    with ZipFile(base) as old,ZipFile(candidate) as new:
        a=surface_window(records(pinned(old.read(REGION),NATIVE)))
        b=surface_window(records(new.read(REGION)))
    assert all(b[k]==v for k,v in a.items())
    extra={k:b[k] for k in b.keys()-a.keys()}
    proof=examine(a,extra)
    assert proof['walkFromSaddle']==31 and proof['retreatEdges']==8
    assert proof['denDistancePreserved']==32 and proof['commodityTier']==1
    assert proof['reservedHost']==HOST and proof['stance']==STANCE and HOST not in b
    assert not any('ore' in extra[k] for k in extra)
    assert not proof['harvest'] and not proof['drops'] and not proof['registered']
    x,y,z=STANCE
    for name,m in [('host occupied',extra|{HOST:'stone'}),
                   ('face backing removed',{k:v for k,v in extra.items() if k!=BACK}),
                   ('standing head blocked',extra|{(x,y+1,z):'stone'})]:
        try:examine(a,m)
        except ValueError:pass
        else:raise AssertionError(f'Accepted {name}')
    print('Oxide Cut: unchanged old voxels, canonical reserved footprint, exact dry route, and three physical refusals PASS')


if __name__=='__main__':
    main(*map(Path,sys.argv[1:]))
