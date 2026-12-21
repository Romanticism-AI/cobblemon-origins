"""OFF one-attempt dedicated inherited native final gathering pipes.
HMAC integrity only; process/activation/freeze independently approved, never launched here.
"""
from hashlib import sha256
import hmac,os,secrets,stat,struct,time
from field_use_local_ipc import _read,_write
from final_gather_profession_progress import need
from final_gather_xp_wire import encode,decode_ack,MAX
from final_gather_hit_wire import decode as decode_hit
DOMAIN=b'origins/final-native-gather-local-ipc/2\0'
def mac(key,direction,challenge,length,data):return hmac.new(key,DOMAIN+direction+challenge+length+data,sha256).digest()
def send(fd,key,direction,challenge,data,end):
 need(type(data) is bytes and 0<len(data)<=MAX,'bounded final native IPC frame');length=struct.pack('>I',len(data));_write(fd,length+data+mac(key,direction,challenge,length,data),end)
def receive(fd,key,direction,challenge,end):
 length=_read(fd,4,end);n=struct.unpack('>I',length)[0];need(0<n<=MAX,'bounded final native IPC frame');data=_read(fd,n,end);tag=_read(fd,32,end);need(hmac.compare_digest(tag,mac(key,direction,challenge,length,data)),'final native IPC authentication failed');return data
class PrivateFinalGatherPipe:
 def __init__(self,process,expected_pid):
  need(type(expected_pid) is int and expected_pid>0 and process.pid==expected_pid and process.poll() is None and process.stdin is not None and process.stdout is not None,'exact independently approved native process required');self.process=process;self.input=process.stdout.fileno();self.output=process.stdin.fileno();need(stat.S_ISFIFO(os.fstat(self.input).st_mode) and stat.S_ISFIFO(os.fstat(self.output).st_mode),'dedicated inherited pipes only');os.set_blocking(self.input,False);os.set_blocking(self.output,False);self.used=False
 def _begin(self,seconds):
  need(not self.used and self.process.poll() is None and type(seconds) is float and 0<seconds<=5,'one attempt dedicated private IPC');self.used=True;end=time.monotonic()+seconds;key=secrets.token_bytes(32);challenge=secrets.token_bytes(32);_write(self.output,key+challenge,end);return key,challenge,end
 def exchange_started(self,mark,seconds=5.0):
  try:
   key,challenge,end=self._begin(seconds);send(self.output,key,b'P',challenge,encode(mark),end);return decode_ack(receive(self.input,key,b'R',challenge,end),mark)
  finally:self.close()
 def receive_accepted_hit(self,book,seconds=5.0):
  try:
   key,challenge,end=self._begin(seconds);return decode_hit(receive(self.input,key,b'H',challenge,end),book)
  finally:self.close()
 def close(self):self.process.stdin.close();self.process.stdout.close()
