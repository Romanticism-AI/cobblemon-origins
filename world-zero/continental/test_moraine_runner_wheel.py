"""Exact original Moraine movement/first-hit and mutation tests."""
from pathlib import Path
import json
import sys
from zipfile import ZipFile

from moraine_runner_wheel import HOST,NATIVE,REGION,PROOF,audit,ornament,pinned,read


def main(host,proof,variant):
    pinned(host.read_bytes(),HOST)
    p=json.loads(pinned(proof.read_bytes(),PROOF))
    with ZipFile(host) as h,ZipFile(variant) as z:
        final=json.loads(z.read('Moraine-Runner-Wheel-Proof.json'))
        _,a=read(pinned(h.read(REGION),NATIVE),(-4,-3))
        _,b=read(pinned(z.read(REGION),final['candidateRegion']),(-4,-3))
    paint,raised=ornament(a)
    assert b==a|paint|raised and len(paint)==51 and len(raised)==10
    exact=audit(a,paint,raised,p)
    assert exact['reachableOriginalStances']==16126 and exact['walkGraphIdentical']
    assert exact['originalVisibleLampsByControl']=={'screen_gantries':4,'settling_gauges':2,'runner_hardware':6}
    assert exact['originalFixturesPreserved']==124 and final['physicalInteriorLoop']=={'old':140,'new':140}
    for label,point in [('Screen Lever',p['control_stances']['Screen Lever']),
                        ('Runner Ledge',p['control_stances']['Runner Ledge']),
                        ('dry return mouth',p['return_socket'])]:
        try:audit(a,paint,raised|{tuple(point):'tuff'},p)
        except ValueError:pass
        else:raise AssertionError('Accepted obstruction at '+label)
    assert not any(final[k] for k in ('water','runtime','guardian','reward','installed'))
    print('Moraine runner: exact old topology, 3 controls, 22 original ray targets, 140-edge escape, and mutation refusals PASS')


if __name__=='__main__':
    main(*map(Path,sys.argv[1:]))
