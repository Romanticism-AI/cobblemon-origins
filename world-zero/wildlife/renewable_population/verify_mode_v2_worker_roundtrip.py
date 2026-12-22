#!/usr/bin/env python3
"""Java's actual detached worker and Python actual durable SQLite worker interoperate."""
import argparse,json,subprocess,tempfile,time
from pathlib import Path
from test_mode_v2_worker import Cases
from mode_v2_worker import *

def main():
    ap=argparse.ArgumentParser();ap.add_argument('classpath');args=ap.parse_args()
    t=Cases();t.setUp()
    try:
        evidence=t.path/'evidence';evidence.mkdir(mode=0o700)
        with subprocess.Popen(['java','-ea','-cp',args.classpath,'origins.nativeproof.ModeV2ReceiptWorkerTest',str(t.spool),str(evidence)],stdout=subprocess.PIPE,stderr=subprocess.STDOUT,text=True) as p:
            seen=set();limit=time.monotonic()+25
            while p.poll() is None:
                for f in sorted(t.spool.glob('*.receipt')):
                    if f.stem in seen:continue
                    raw=json.loads(f.read_bytes())
                    try:status=t.w.apply(f.stem)
                    except (Refused,OSError):continue # hardlink publication may be transiently nlink=2; never weaken ingress
                    assert status=='DURABLY_COMMITTED',raw
                    seen.add(f.stem)
                if time.monotonic()>limit:p.kill();raise AssertionError('cross-process timeout')
                time.sleep(.02)
            out=p.communicate()[0]
            assert p.returncode==0,out
            assert len(seen)==4 and t.x.snapshot(t.slot.slot)['state']=='BOUND' and t.x.snapshot(t.other.slot)['state']=='BOUND', (out,t.x.snapshot(t.slot.slot),t.x.snapshot(t.other.slot))
            print(out.strip())
    finally:t.tearDown()
if __name__=='__main__':main()
