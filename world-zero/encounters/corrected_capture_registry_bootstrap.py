"""Worker-only exact actual native stock registry bootstrap source. No
invented registry key or item fingerprints. Opaque actual zero-client source."""
import json,hmac
from pathlib import Path
from native_stage33_scheduler import canonical,signed,need,hashid,hexid
from corrected_capture_runtime_worker_host import PrivateRoot
from corrected_capture_stock import REGISTRY
FILE='ORIGINS-CORRECTED-CAPTURE-REGISTRY-FILE-V1'
def read(root,scope,boot,runtime,source,key,key_pin):
 need(type(key)is bytes and len(key)==32 and any(key) and __import__('hashlib').sha256(key).hexdigest()==hashid(key_pin),'exact independent registry source key')
 data=PrivateRoot(root).file('registry.receipt',16384);env=json.loads(data)
 need(type(env)is dict and set(env)=={'body','seal'} and canonical(env)==data,'exact native registry bootstrap file')
 body=bytes.fromhex(env['body']);v=signed(body,env['seal'],key,FILE)
 need(set(v)=={'boot','runtime','raw','tag'} and v['boot']==hexid(boot) and v['runtime']==hashid(runtime),'foreign actual boot registry proof')
 raw=bytes.fromhex(v['raw']);tag=bytes.fromhex(v['tag']);proof=signed(raw,v['tag'],key,REGISTRY)
 need(proof['scope']==scope and proof['source']==hashid(source),'wrong actual selected stock registry source')
 return raw,tag
