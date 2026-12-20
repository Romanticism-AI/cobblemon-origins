"""Exercise exact old control volumes and real feet under both corridor closures."""
import json
from pathlib import Path
import sys
from zipfile import ZipFile

from fulgar_bus_canopy import (ANCHORS,NATIVE,PARENT,PROOF,REGION,check,design,offset,pinned,read)


def main(host,proof,variant):
    pinned(host.read_bytes(),PARENT)
    geometry=json.loads(pinned(proof.read_bytes(),PROOF))
    with ZipFile(host) as h,ZipFile(variant) as v:
        meta=json.loads(v.read('Fulgar-Bus-Canopy-Proof.json'))
        _,before=read(pinned(h.read(REGION),NATIVE),(4,0))
        _,after=read(pinned(v.read(REGION),meta['candidateRegion']),(4,0))
    fixture=design(before)
    assert len(fixture)==29 and after==before|fixture
    p=check(before,fixture,geometry)
    assert p['stancesPreserved']==17283 and p['protectedCells']==1147
    assert p['dryReturnWithGateBlocked']==87 and p['freightAlternativesWhenBlocked']==[29,50,31]
    assert all(v['clear'] for v in p['canonicalPortRays'].values())
    assert not any(meta[k] for k in ('runtime','electricity','water','newCombat','rewards','installed'))
    for label,q in [('correct Ground Bus',offset('ground')),('wrong Live Bypass',offset('bypass')),
                    ('release',offset('release')),('physical service return',ANCHORS['return'])]:
        try:check(before,fixture|{q:'basalt'},geometry)
        except ValueError:pass
        else:raise AssertionError('Accepted movement into '+label)
    print('Fulgar exact native port sightlines, movement graph, both freight alternatives, independent dry exit, and 4 mutation refusals PASS')


if __name__=='__main__':
    main(*map(Path,sys.argv[1:]))
