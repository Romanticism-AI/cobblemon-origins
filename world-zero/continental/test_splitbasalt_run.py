"""Independent native continuity and mutation tests for the private early hunt."""
import json
from pathlib import Path
import sys
from zipfile import ZipFile

from splitbasalt_run import (BED,HOST,NATIVE,REGION,ROAD,SAFE,STAND,TOE,
    digest,distances,floors,neighbors,pinned,read,sense)


def main(host,variant):
    pinned(host.read_bytes(),HOST)
    with ZipFile(host) as a,ZipFile(variant) as b:
        _,prior=read(pinned(a.read(REGION),NATIVE),(-4,1))
        proof=json.loads(b.read('Splitbasalt-Run-Proof.json'))
        native=pinned(b.read(REGION),proof['candidateRegion'])
        _,candidate=read(native,(-4,1))
    assert all(candidate[k]==v for k,v in prior.items())
    assert len(candidate)-len(prior)==57460
    stands=floors(candidate)
    path=distances(candidate,stands,ROAD)
    assert path[STAND]==25 and BED in path and SAFE in path
    r=tuple(map(tuple,proof['regroup']))
    assert r[0]==STAND and r[-1]==SAFE and len(r)==19
    assert all(b in neighbors(candidate,stands,a) and a in neighbors(candidate,stands,b)
               for a,b in zip(r,r[1:]))
    clear=sense(STAND,BED)[1]
    assert not any(k in candidate for k in clear)
    assert any(k in candidate for k in sense(SAFE,BED)[1])
    x,y,z=BED
    assert all(candidate[a,y-1,b]=='tuff' for a in range(x-1,x+2) for b in range(z-1,z+2))
    assert proof['species']=='Sandshrew' and proof['family']=='F083' and proof['roleApproval']=='agent_reviewed'
    assert not proof['newSpawns'] and not proof['gate'] and not proof['reward']
    # Blocking the sole native lip isolates the candidate from
    # the exact old approach. Neither lateral terrain nor regroup is a gate.
    x,y,z=TOE
    mutated=candidate | {(x,v,z):"basalt" for v in range(y,y+5)}
    assert STAND not in distances(mutated,floors(mutated),ROAD)
    print('Splitbasalt native seams, reciprocal regroup, clear view and no-side-entrance mutation PASS')


if __name__=='__main__':
    main(*map(Path,sys.argv[1:]))
