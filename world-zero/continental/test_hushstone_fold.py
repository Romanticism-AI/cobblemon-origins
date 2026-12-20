"""Independent native continuity and mutation tests for the private early hunt."""
import json
from pathlib import Path
import sys
from zipfile import ZipFile

from hushstone_fold import (BED,HOST,NATIVE,REGION,ROAD,SAFE,STAND,TOE,
    digest,distances,floors,neighbors,pinned,read,sense)


def main(host,variant):
    pinned(host.read_bytes(),HOST)
    with ZipFile(host) as a,ZipFile(variant) as b:
        _,prior=read(pinned(a.read(REGION),NATIVE),(-4,-2))
        proof=json.loads(b.read('Hushstone-Fold-Proof.json'))
        native=pinned(b.read(REGION),proof['candidateRegion'])
        _,candidate=read(native,(-4,-2))
    assert all(candidate[k]==v for k,v in prior.items())
    assert len(candidate)-len(prior)==57407
    stands=floors(candidate)
    path=distances(candidate,stands,ROAD)
    assert path[STAND]==26 and BED in path and SAFE in path
    r=tuple(map(tuple,proof['regroup']))
    assert r[0]==STAND and r[-1]==SAFE and len(r)==17
    assert all(b in neighbors(candidate,stands,a) and a in neighbors(candidate,stands,b)
               for a,b in zip(r,r[1:]))
    assert all(candidate[x,y-1,z] not in ('packed_ice','blue_ice') for x,y,z in r)
    clear=sense(STAND,BED)[1]
    assert not any(k in candidate for k in clear)
    assert any(k in candidate for k in sense(SAFE,BED)[1])
    x,y,z=BED
    assert all(candidate[a,y-1,b]=='calcite' for a in range(x-1,x+2) for b in range(z-1,z+2))
    assert proof['species']=='Abra' and proof['family']=='F007' and proof['roleApproval']=='user_approved'
    assert not proof['newSpawns'] and not proof['gate'] and not proof['reward']
    # Blocking the sole native lip isolates the candidate from
    # the exact old approach. Neither lateral terrain nor regroup is a gate.
    x,y,z=TOE
    mutated=candidate | {(x,v,z):"stone" for v in range(y,y+5)}
    assert STAND not in distances(mutated,floors(mutated),ROAD)
    print('Hushstone native seams, reciprocal regroup, clear view and no-side-entrance mutation PASS')


if __name__=='__main__':
    main(*map(Path,sys.argv[1:]))
