"""Run actual approved Reedglass source checks and protected-foot mutation tests."""
import json
from pathlib import Path
import sys
from zipfile import ZipFile

from reedglass_counterhead import (ACTORS,FRONT,REGION,PARENT,NATIVE,EXTERIOR,PROOF,audit,
                                  decoded,ornament,pinned,read)


def main(host,proof,thing):
    pinned(host.read_bytes(),PARENT)
    p=json.loads(pinned(proof.read_bytes(),PROOF))
    with ZipFile(host) as a,ZipFile(thing) as b:
        meta=json.loads(b.read('Reedglass-Counterhead-Proof.json'))
        _,old=read(pinned(a.read(REGION),NATIVE),(2,1))
        _,new=read(pinned(b.read(REGION),meta['candidateRegion']),(2,1))
        _,front=decoded(pinned(a.read(FRONT),EXTERIOR),3,1,plants=True)
    all_old=old|{k:m for k,m in front.items() if m not in {'fern','short_grass'}}
    tile=ornament(all_old)
    assert new==old|tile and len(tile)==18
    proof=audit(all_old,tile,p)
    assert proof['reachableOldStances']==47409 and proof['dryExitRoadEdgesWhenEncounterOccluded']==98
    assert all(proof['newHeadRays'].values())
    assert proof['oldMarkerRays']['upper_freight_road']['targetVisible'] is False
    assert proof['oldMarkerRays']['sluice_contact']['targetVisible'] is True
    assert not meta['guardian'] and not meta['water'] and not meta['runtime'] and not meta['reward']
    for label,pos in [('inspection place',ACTORS['test']),('encounter stance',ACTORS['guardian']),
                      ('dry return',ACTORS['return'])]:
        try:audit(all_old,tile|{pos:'polished_tuff'},p)
        except ValueError:pass
        else:raise AssertionError('Allowed obstruction at '+label)
    print('Reedglass: exact full native movement graph, occluded exit, five fixtures, and three protected-site refusals PASS')


if __name__=='__main__':
    main(*map(Path,sys.argv[1:]))
