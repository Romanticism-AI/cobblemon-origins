import subprocess,sys,unittest,os
from pathlib import Path
from final_gather_local_ipc import PrivateFinalGatherPipe
class IpcNegative(unittest.TestCase):
 def test_bad_tag_fails_and_one_attempt(self):
  # Deliberately foreign wire/incorrect auth. Parent closes this exact inherited child pipe.
  code='import sys,struct;sys.stdin.buffer.read(64);sys.stdout.buffer.write(struct.pack(">I",3)+b"bad"+b"\\0"*32);sys.stdout.buffer.flush()'
  child=subprocess.Popen([sys.executable,'-c',code],stdin=subprocess.PIPE,stdout=subprocess.PIPE,stderr=subprocess.PIPE,cwd=Path(__file__).parent)
  c=PrivateFinalGatherPipe(child,child.pid)
  try:
   with self.assertRaisesRegex(Exception,'authentication failed'):c.receive_accepted_hit(None)
   with self.assertRaisesRegex(Exception,'one attempt'):c.receive_accepted_hit(None)
  finally:
   if child.poll() is None:child.kill();child.wait()
   child.stderr.close()
 def test_wrong_pid_refuses(self):
  child=subprocess.Popen([sys.executable,'-c','import time;time.sleep(10)'],stdin=subprocess.PIPE,stdout=subprocess.PIPE,stderr=subprocess.PIPE)
  try:
   with self.assertRaises(ValueError):PrivateFinalGatherPipe(child,child.pid+1)
  finally:child.kill();child.wait();child.stdin.close();child.stdout.close();child.stderr.close()
if __name__=='__main__':unittest.main()
