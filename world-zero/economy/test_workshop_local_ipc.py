"""Bounded private pipe fixture; never a live native player host."""
import subprocess,sys,unittest
from pathlib import Path
import test_workshop_native_cas as fixtures
from workshop_native_cas import Refused,plan
from workshop_local_ipc import PrivateWorkshopPipe

CHILD=r"""
import sys,struct
key=sys.stdin.buffer.read(32);challenge=sys.stdin.buffer.read(32)
n=struct.unpack('>I',sys.stdin.buffer.read(4))[0]
sys.stdin.buffer.read(n+32)
sys.stdout.buffer.write(struct.pack('>I',1)+b'x'+b'0'*32);sys.stdout.buffer.flush()
"""
class Pipe(unittest.TestCase):
 @classmethod
 def setUpClass(cls):
    fixtures.Workshop.setUpClass();cls.book=fixtures.Workshop.book
 def test_exact_hmac_failure_and_no_retry(self):
    f=fixtures.Workshop();f.book=self.book;s=f.fixture();r=fixtures.request('stormfern_wrap',1);p=plan(self.book,r,s,fixtures.eligibility(self.book,r,s))
    proc=subprocess.Popen([sys.executable,'-c',CHILD],stdin=subprocess.PIPE,stdout=subprocess.PIPE,stderr=subprocess.PIPE,cwd=Path(__file__).parent)
    pipe=PrivateWorkshopPipe(proc,proc.pid)
    try:
        with self.assertRaisesRegex(Refused,'authentication failed'):pipe.exchange_once(p)
        with self.assertRaisesRegex(Refused,'one-attempt'):pipe.exchange_once(p)
        self.assertEqual(proc.wait(timeout=2),0)
    finally:
        if proc.poll() is None:proc.kill();proc.wait()
        proc.stderr.close();pipe.close()
 def test_pipe_deadline_no_retry(self):
    f=fixtures.Workshop();f.book=self.book;s=f.fixture();r=fixtures.request('stormfern_wrap',1);p=plan(self.book,r,s,fixtures.eligibility(self.book,r,s))
    proc=subprocess.Popen([sys.executable,'-c','import time;time.sleep(3)'],stdin=subprocess.PIPE,stdout=subprocess.PIPE,stderr=subprocess.PIPE)
    pipe=PrivateWorkshopPipe(proc,proc.pid)
    try:
        with self.assertRaisesRegex(Refused,'deadline'):pipe.exchange_once(p,0.05)
        with self.assertRaisesRegex(Refused,'one-attempt'):pipe.exchange_once(p)
    finally:
        if proc.poll() is None:proc.kill();proc.wait()
        proc.stderr.close();pipe.close()
