"""Exact native art checks and physical optic/return tamper refusals."""
import json
from pathlib import Path
import sys
from zipfile import ZipFile

from iceglass_transfer_bank import (HOST,JOB,NATIVE,POINTS,PROOF,REGION,check,ornament,pinned,read)
from iceglass_observation import audit as legacy_optics


def main(host,job,proof,variant):
    pinned(host.read_bytes(),HOST)
    layout=json.loads(pinned(job.read_bytes(),JOB))
    p=json.loads(pinned(proof.read_bytes(),PROOF))
    with ZipFile(host) as h,ZipFile(variant) as c:
        m=json.loads(c.read('Iceglass-Transfer-Bank-Proof.json'))
        _,old=read(pinned(h.read(REGION),NATIVE),(-3,-4))
        _,current=read(pinned(c.read(REGION),m['candidateRegion']),(-3,-4))
    cols={(r['cx']*16+x,r['cz']*16+z) for r in layout['chunks'] for x,z,*_ in r['columns']}
    art=ornament(old)
    assert len(art)==30 and current==old|art
    info=check(old,art,p,cols)
    assert info['oldStancesPreserved']==4696 and info['throughBothDirections']==140
    assert info['frontLipCutIndependentReturn']=={'Prism Landing':128,'Split Lens Gallery':109,'High Relay':81}
    assert all(len(r)==3 for r in info['optical12Rays'].values())
    assert set(legacy_optics(job,proof)['exact_eye_traces'])==set(POINTS)
    assert not any(m[k] for k in ('liveFluids','installed','opticalRuntime','guardian','rewards'))
    targets=[POINTS['rail'][2],POINTS['east'][0],tuple(p['return_socket'])]
    for target in targets:
        try:check(old,art|{target:'andesite'},p,cols)
        except ValueError:pass
        else:raise AssertionError('Accepted alteration to genuine optics or escape')
    print('Iceglass original native paths, all 12 optics rays, all 4 campaign cues and 3 mutation refusals PASS')


if __name__=='__main__':
    main(*map(Path,sys.argv[1:]))
