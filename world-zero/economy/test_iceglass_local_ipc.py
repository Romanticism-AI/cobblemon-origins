import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

import iceglass_local_ipc as ipc
import iceglass_native_wire as wire
import iceglass_commercial_miner as m
import iceglass_native_commit as commit
from test_iceglass_native_commit import NativeDouble
from test_iceglass_commercial_miner import uid

CHILD="""import os,sys,time
sys.path.insert(0,sys.argv[1])
from iceglass_local_ipc import _read,_recv_frame,_send_frame
end=time.monotonic()+3
key=_read(0,32,end);challenge=_read(0,32,end)
_recv_frame(0,key,b'P',challenge,end)
_send_frame(1,b'x'*32,b'R',challenge,b'not a proof',end)
"""

class LocalIpc(unittest.TestCase):
    def spawn(self):
        p=subprocess.Popen([sys.executable,'-c',CHILD,str(Path(__file__).resolve().parent)],stdin=subprocess.PIPE,stdout=subprocess.PIPE,stderr=subprocess.PIPE)
        self.addCleanup(p.stderr.close)
        self.addCleanup(lambda: p.wait(timeout=5) if p.poll() is not None else (p.kill(),p.wait()))
        self.addCleanup(p.stdout.close);self.addCleanup(p.stdin.close)
        return p
    def test_started_and_exact_process_guard(self):
        with tempfile.TemporaryDirectory() as d:
            h=NativeDouble(uid(),uid(),uid());j=m.Journal(Path(d)/'ledger',h.p.world,create=True)
            try:
                o=j.issue(h,h.p.player,uid(),0);commit.prepare(j,h,o.owner)
                child=self.spawn()
                with self.assertRaises(m.Refused):ipc.PrivatePlanPipe(child,child.pid+1)
                endpoint=ipc.PrivatePlanPipe(child,child.pid)
                with self.assertRaisesRegex(m.Refused,'STARTED'):endpoint.exchange_started(j,o.owner)
                self.assertFalse(endpoint.used)
                endpoint.close()
            finally:j.close()
    def test_absolute_deadline_closes_only_our_pipe(self):
        child=subprocess.Popen([sys.executable,'-c','import time;time.sleep(5)'],stdin=subprocess.PIPE,stdout=subprocess.PIPE,stderr=subprocess.PIPE)
        try:
            endpoint=ipc.PrivatePlanPipe(child,child.pid)
            with self.assertRaisesRegex(m.Refused,'deadline'):
                endpoint._exchange_fixture_or_started(wire.wire_fixture(),0.05)
            self.assertTrue(child.stdin.closed and child.stdout.closed)
            self.assertIsNone(child.poll()) # never terminate an ambiguous host
        finally:
            child.kill();child.wait();child.stderr.close()

    def test_hmac_and_one_attempt_refusal(self):
        p=wire.wire_fixture();child=self.spawn();endpoint=ipc.PrivatePlanPipe(child,child.pid)
        try:
            endpoint._exchange_fixture_or_started(p,3.0)
        except m.Refused as exc:
            try:status=child.wait(timeout=3);diagnostic=child.stderr.read().decode()
            except subprocess.TimeoutExpired:self.fail(f'forged-HMAC child did not exit after {exc!s}')
            self.assertIn('authentication',str(exc),f'child exit={status}, stderr={diagnostic!r}')
            self.assertEqual(status,0,diagnostic)
        else:self.fail('forged HMAC was accepted')
        with self.assertRaisesRegex(m.Refused,'one-attempt'):endpoint._exchange_fixture_or_started(p,3.0)
        endpoint.close()

if __name__=='__main__':unittest.main()
