"""Private bounded mailbox for actual ordinary gear worker. No fake actor,
automatic activation, or native file authority. Common host remains exact.
Each stage has immutable input/output; no retry after ambiguous STARTED.
"""
from pathlib import Path
from hmac import digest,compare_digest
import json,os,stat,tempfile
from corrected_owner_fence import canonical,need,uid,tick,Refused
from corrected_ordinary_gear_worker import CorrectedOrdinaryGearWorker
DOMAIN=b'origins/corrected-ordinary-gear-mailbox/1\0'
MAX=65536
def _dir(p):
 return isinstance(p,Path)and p.is_absolute()and p.resolve()==p and p.is_dir()and stat.S_IMODE(p.stat().st_mode)==0o700
def read(root,name):
 d=os.open(root,os.O_DIRECTORY|os.O_RDONLY|os.O_NOFOLLOW)
 try:
  ds=os.fstat(d);need(stat.S_IMODE(ds.st_mode)==0o700,'private gear transport');f=os.open(name,os.O_RDONLY|os.O_NOFOLLOW,dir_fd=d)
  try:
   st=os.fstat(f);need(stat.S_ISREG(st.st_mode)and stat.S_IMODE(st.st_mode)==0o600 and st.st_uid==ds.st_uid and st.st_nlink==1 and 33<=st.st_size<=MAX,'exact private bounded mailbox')
   raw=b''
   while len(raw)<st.st_size:
    part=os.read(f,st.st_size-len(raw));need(bool(part),'short mailbox');raw+=part
   new=os.fstat(f);named=os.stat(name,dir_fd=d,follow_symlinks=False);sig=lambda s:(s.st_dev,s.st_ino,s.st_size,s.st_mode,s.st_uid,s.st_nlink,s.st_mtime_ns);need(not os.read(f,1)and sig(st)==sig(new)==sig(named),'changed mailbox')
  finally:os.close(f)
  end=os.stat(root,follow_symlinks=False);need((ds.st_dev,ds.st_ino)==(end.st_dev,end.st_ino),'changed mailbox directory')
 finally:os.close(d)
 return raw
def publish(root,name,raw):
 need(33<=len(raw)<=MAX,'bounded mailbox output');d=os.open(root,os.O_DIRECTORY|os.O_RDONLY|os.O_NOFOLLOW);tmp=None
 try:
  ds=os.fstat(d);need(stat.S_IMODE(ds.st_mode)==0o700,'private mailbox output')
  try:
   prior=read(root,name);need(prior==raw,'immutable existing mailbox output');return
  except FileNotFoundError:pass
  fd,tmp=tempfile.mkstemp(prefix='.gear-',dir=root);os.fchmod(fd,0o600)
  with os.fdopen(fd,'wb')as f:f.write(raw);f.flush();os.fsync(f.fileno())
  end=os.stat(root,follow_symlinks=False);need((ds.st_dev,ds.st_ino)==(end.st_dev,end.st_ino),'changed mailbox directory')
  os.link(Path(tmp).name,name,src_dir_fd=d,dst_dir_fd=d,follow_symlinks=False);os.unlink(Path(tmp).name,dir_fd=d);tmp=None;os.fsync(d)
 finally:
  if tmp is not None:os.unlink(tmp)
  os.close(d)
def enc(k,v):
 raw=canonical(v);return digest(k,DOMAIN+raw,'sha256')+raw
def dec(k,b):
 need(compare_digest(b[:32],digest(k,DOMAIN+b[32:],'sha256')),'invalid gear mailbox HMAC');o=json.loads(b[32:]);need(type(o)is dict and canonical(o)==b[32:],'canonical gear mailbox');return o
def wire(raw,tag):return {'raw':raw.hex(),'tag':tag.hex()}
def parts(w):
 need(type(w)is dict and set(w)=={'raw','tag'}and type(w['raw'])is str and type(w['tag'])is str and len(w['tag'])==64,'exact gear wire');return bytes.fromhex(w['raw']),bytes.fromhex(w['tag'])
class CorrectedOrdinaryGearTransport:
 def __init__(self,broker,requests,responses,mailbox_key,*,explicit=False):
  need(explicit is True and type(broker)is CorrectedOrdinaryGearWorker and _dir(requests)and _dir(responses)and requests!=responses and requests not in responses.parents and responses not in requests.parents,'exact private distinct gear mailboxes')
  need(type(mailbox_key)is bytes and len(mailbox_key)==32 and any(mailbox_key)and mailbox_key not in {broker.request,broker.title,broker.rank,broker.j.key,broker.c._coordinator,*broker.c.keys.values()},'independent mailbox key')
  self.b=broker;self.requests=requests;self.responses=responses;self.key=mailbox_key;self.done=set()
 def poll(self,now):
  need(tick(now),'exact saved worker tick');names=sorted(p.name for p in self.requests.glob('*.wire'));need(len(names)<=4096,'bounded mailbox roster');out=[]
  for name in names:
   nonce,_,phasefile=name.partition('.');phase=phasefile.removesuffix('.wire')
   if not uid(nonce)or phase not in ('REQUEST','FROZEN','RECEIPT','UNSTARTED')or name in self.done:continue
   try:
    v=dec(self.key,read(self.requests,name));need(v.get('nonce')==nonce and v.get('phase')==phase,'exact mailbox identity');base=dict(nonce=nonce,phase=phase)
    if phase=='REQUEST':
     need(set(v)=={'nonce','phase','wire'},'exact native request');raw,seal=parts(v['wire']);r=self.b.reserve(raw,seal,now);need(r.plan.nonce==nonce,'wrong native request nonce');res=dict(base,permit=wire(r.permit.payload,r.permit.tag),admission=wire(r.admission.raw,r.admission.tag))
    elif phase in ('FROZEN','UNSTARTED'):
     need(set(v)=={'nonce','phase','wire'},'exact native freeze request');raw,seal=parts(v['wire']);r=self.b.ingest_ack(raw,seal,now)
     if phase=='FROZEN':need(r.plan.nonce==nonce,'wrong native started nonce');res=dict(base,permit=wire(r.permit.payload,r.permit.tag),admission=wire(r.admission.raw,r.admission.tag))
     else:
      need(r is True,'exact unstarted expiry');p=self.b.requests[nonce][0];permit=self.b.c.release_permit(p);need(permit is not None,'missing exact expiry release');res=dict(base,permit=wire(permit.payload,permit.tag))
    else:
     need(set(v)=={'nonce','phase','wire','frame'},'exact native receipt request');raw,seal=parts(v['wire']);from corrected_gear_journal import parse_receipt
     r=parse_receipt(raw,seal,self.b.j.key);need(r.plan.owner_plan.nonce==nonce,'wrong native receipt nonce');args=()if v['frame']is None else parts(v['frame']);p=self.b.commit(raw,seal,*args);res=dict(base,permit=wire(p.payload,p.tag))
    publish(self.responses,name,enc(self.key,res));self.done.add(name);out.append(name)
   except (ValueError,OSError,KeyError,TypeError):continue # uncertain dispatched operations remain held
  return out
