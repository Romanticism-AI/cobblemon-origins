"""Exact native art-overlay audit and refusal of changes to real controls."""
import json
from pathlib import Path
import sys
from zipfile import ZipFile

from dead_kiln_refractory import (COMBINE,GUARDIAN,HOST,NATIVE,PROOF,REGION,
    audit,piecework,pinned,read)
from rimecross_valley import distances, floors, neighbors


def main(host,proof_path,candidate):
    pinned(host.read_bytes(),HOST)
    room=json.loads(pinned(proof_path.read_bytes(),PROOF))
    with ZipFile(host) as h,ZipFile(candidate) as c:
        p=json.loads(c.read('Dead-Kiln-Refractory-Proof.json'))
        _,a=read(pinned(h.read(REGION),NATIVE),(-4,2))
        _,b=read(pinned(c.read(REGION),p['candidateRegion']),(-4,2))
    painted,raised=piecework(a)
    assert b==a|painted|raised and len(painted)==70 and len(raised)==31
    exact=audit(a,painted,raised,room)
    af,bf=floors(a),floors(b)
    active=distances(a,af,COMBINE)
    assert all(set(neighbors(a,af,p))==set(neighbors(b,bf,p)) for p in active)
    assert exact['oldReachableDistances']==20852 and exact['oldControlCells']==325
    assert exact['existingFixtureRays']=={'kiln_flues':2,'return_trace':13}
    assert exact['kilnWindowRays']==dict.fromkeys(('kiln-arrival','kiln-controls','kiln-return'),3)
    raised_guard=raised|{GUARDIAN:'basalt'}
    raise_centre=raised|{COMBINE:'basalt'}
    for label,d in [('guardian check',raised_guard),('combine marker',raise_centre),('retreat obstruction',
        raised|{tuple(room['return_route'][len(room['return_route'])//2]):'basalt'})]:
        try:audit(a,painted,d,room)
        except ValueError:pass
        else:raise AssertionError('Allowed '+label)
    print('Dead Kiln: exact geometry, fixture/survey rays and three protected-space refusals PASS')


if __name__=='__main__':
    main(*map(Path,sys.argv[1:]))
