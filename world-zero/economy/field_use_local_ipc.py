"""One-attempt private inherited process pipes for sealed field-use native plan/proof."""
from hashlib import sha256
import hmac
import os
import secrets
import select
import stat
import struct
import time

from iceglass_commercial_miner import need,Refused
from field_use_native_wire import MAX as MAX_BYTES,encode as encode_plan,decode as decode_proof

DOMAIN=b'origins/field-use-local-ipc/1\0'

def _remaining(end):
    n=end-time.monotonic();need(n>0,'private IPC deadline elapsed');return n

def _read(fd,n,end):
    buf=bytearray()
    while len(buf)<n:
        ready,_,_=select.select([fd],[],[],_remaining(end))
        need(ready,'private IPC read deadline')
        try:chunk=os.read(fd,n-len(buf))
        except BlockingIOError:continue
        need(chunk,'private IPC EOF');buf.extend(chunk)
    return bytes(buf)

def _write(fd,data,end):
    view=memoryview(data)
    while view:
        _,ready,_=select.select([],[fd],[],_remaining(end))
        need(ready,'private IPC write deadline')
        try:count=os.write(fd,view)
        except BlockingIOError:continue
        need(count>0,'private IPC write failed');view=view[count:]

def _mac(key,direction,challenge,length,data):
    return hmac.new(key,DOMAIN+direction+challenge+length+data,sha256).digest()

def _send_frame(fd,key,direction,challenge,data,end):
    need(type(data) is bytes and 0<len(data)<=MAX_BYTES,'invalid private IPC frame size')
    length=struct.pack('>I',len(data))
    _write(fd,length+data+_mac(key,direction,challenge,length,data),end)

def _recv_frame(fd,key,direction,challenge,end):
    length=_read(fd,4,end);n=struct.unpack('>I',length)[0]
    need(0<n<=MAX_BYTES,'invalid private IPC frame size')
    data=_read(fd,n,end);tag=_read(fd,32,end)
    need(hmac.compare_digest(tag,_mac(key,direction,challenge,length,data)),'private IPC authentication failed')
    return data

class PrivateFieldPipe:
    """Caller supplies the exact independently approved native host process.
    Its dedicated inherited pipes must not share Minecraft console/log output.
    No TCP/socket, path, registration or host process is opened by this class.
    """
    def __init__(self,process,expected_pid):
        need(type(expected_pid) is int and expected_pid>0 and process.pid==expected_pid and process.poll() is None
             and process.stdin is not None and process.stdout is not None,'exact live private host process required')
        self.process=process;self.input=process.stdout.fileno();self.output=process.stdin.fileno()
        need(stat.S_ISFIFO(os.fstat(self.input).st_mode) and stat.S_ISFIFO(os.fstat(self.output).st_mode),'dedicated inherited pipes required')
        os.set_blocking(self.output,False);os.set_blocking(self.input,False);self.used=False
    def close(self):
        # Closing our channel does not kill or restart the approved native host.
        self.process.stdin.close();self.process.stdout.close()
    def exchange_once(self,plan,seconds=5.0):
        # Invoke only inside Journal.invoke‘s one durably STARTED host call.
        # The pipe itself does not grant authorization.
        need(not self.used and self.process.poll() is None and type(seconds) is float and 0<seconds<=5,'one-attempt exact private IPC required')
        self.used=True;end=time.monotonic()+seconds
        key=secrets.token_bytes(32);challenge=secrets.token_bytes(32)
        try:
            # Ephemeral key stays on the inherited private process channel,
            # never command arguments/logs. HMAC is an integrity fence, not a
            # substitute for the independent trusted native host.
            _write(self.output,key+challenge,end)
            _send_frame(self.output,key,b'P',challenge,encode_plan(plan),end)
            response=_recv_frame(self.input,key,b'R',challenge,end)
            return decode_proof(response,plan)
        except OSError as e:raise Refused('private IPC interrupted; STARTED remains held') from e
        finally:self.close()
