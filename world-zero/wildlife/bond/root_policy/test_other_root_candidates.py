"""Strict exact F006/F007/F017 policy and Spirit projection checks, no game."""
from argparse import ArgumentParser
from hashlib import sha256
from pathlib import Path
from subprocess import run
from tempfile import TemporaryDirectory
import json
from audit_root_policy import PINS
HERE=Path(__file__).resolve().parent
SOURCES=('RootBondPolicy','TideSlidePolicy','TideSlideExpiryTest',
         'RiftRingBlink','RiftRingBlinkTest','RattataSuckerPunch','RattataSuckerPunchTest',
         'RiftBlinkCooldownLog','RiftBlinkCooldownLogTest','SpiritProjection','SpiritProjectionTest','PsyduckHeadacheProposal','PsyduckHeadacheProposalTest')
TESTS=('TideSlideExpiryTest','RiftRingBlinkTest','RattataSuckerPunchTest','RiftBlinkCooldownLogTest','SpiritProjectionTest')
def main(a):
    raw=a.catalog.read_bytes();assert sha256(raw).hexdigest()==PINS['catalog']
    rows=json.loads(raw)['registry']
    data=''.join(f"{r['id']}\tcobblemon:{r['species'].lower()}\t{r['class']}\n" for r in rows).encode('ascii')
    assert sha256(data).hexdigest()==PINS['manifest']
    with TemporaryDirectory() as d:
        root=Path(d);p=root/'roots.tsv';p.write_bytes(data)
        run([a.java,'-m','jdk.compiler/com.sun.tools.javac.Main','-Werror','-Xlint:all','-proc:none','-source','21','-target','21','-d',d,
             *[str(HERE/(n+'.java')) for n in SOURCES]],check=True,timeout=45)
        for test in TESTS:
            run([a.java,'-ea','-cp',d,'origins.partybond.root.'+test,str(p)],check=True,timeout=30)
        # F005 is a separate unapproved feasibility sketch, not canonical coverage.
        run([a.java,'-ea','-cp',d,'origins.partybond.root.PsyduckHeadacheProposalTest',str(p),str(a.catalog.resolve())],check=True,timeout=30)
if __name__=='__main__':
    p=ArgumentParser(description=__doc__);p.add_argument('--catalog',type=Path,required=True);p.add_argument('--java',default='java')
    main(p.parse_args())
