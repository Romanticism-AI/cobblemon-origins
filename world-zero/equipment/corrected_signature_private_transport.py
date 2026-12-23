"""Exact private signature worker mailbox. Separate phase domain, common authenticated envelope.
One immutable request and result; uncertain STARTED remains held."""
from hashlib import sha256
import json
from corrected_owner_fence import need,tick,uid
from corrected_ordinary_gear_transport import _dir,read,publish,enc,dec,wire,parts
from corrected_signature_private_worker import CorrectedSignaturePrivateWorker
from corrected_signature_journal import parse_receipt
class CorrectedSignaturePrivateTransport:
 def __init__(self,broker,requests,responses,key,*,explicit=False):
  need(explicit is True and type(broker)is CorrectedSignaturePrivateWorker and _dir(requests)and _dir(responses)and requests!=responses and requests not in responses.parents and responses not in requests.parents,'exact separate actual signature mailbox')
  need(type(key)is bytes and len(key)==32 and any(key)and key not in {broker.request,broker.payment,broker.material,broker.drop_key,broker.offer_key,broker.signature.key,broker.c._coordinator,*broker.c.keys.values()},'independent signature mailbox key')
  self.b=broker;self.requests=requests;self.responses=responses;self.key=key;self.done=set()
 def poll(self,now):
  need(tick(now),'actual signature saved worker tick');names=sorted(p.name for p in self.requests.glob('*.wire'));need(len(names)<=4096,'bounded signature mailbox');out=[]
  for name in names:
   nonce,_,phasefile=name.partition('.');phase=phasefile.removesuffix('.wire')
   if name in self.done or not uid(nonce)or phase not in ('SIG_OFFER','SIG_REQUEST','SIG_FROZEN','SIG_UNSTARTED','SIG_RECEIPT'):continue
   try:
    packet=read(self.requests,name);v=dec(self.key,packet);need(set(v)=={'nonce','phase','wire'} and v['nonce']==nonce and v['phase']==phase,'exact signature mailbox request')
    base=dict(nonce=nonce,phase=phase,inputSha=sha256(packet).hexdigest())
    try:
     old=dec(self.key,read(self.responses,name));need(all(old.get(k)==value for k,value in base.items()),'immutable exact signature response');self.done.add(name);continue
    except FileNotFoundError:pass
    raw,seal=parts(v['wire'])
    if phase=='SIG_OFFER':
     result=self.b.preview(raw,seal,now);res=dict(base,permit=wire(result.raw,result.tag))
    elif phase=='SIG_REQUEST':
     g=self.b._plan(raw,seal);need(g.owner_plan.nonce==nonce,'exact signature plan nonce');r=self.b.reserve(raw,seal,now);res=dict(base,permit=wire(r.permit.payload,r.permit.tag),admission=wire(r.payment.raw,r.payment.tag))
    elif phase in ('SIG_FROZEN','SIG_UNSTARTED'):
     ack=json.loads(raw);need(ack.get('nonce')==nonce and ack.get('phase')==phase.removeprefix('SIG_'),'exact signature freeze nonce and phase');r=self.b.ingest_ack(raw,seal,now)
     if phase=='SIG_FROZEN':res=dict(base,permit=wire(r.permit.payload,r.permit.tag),admission=wire(r.payment.raw,r.payment.tag))
     else:need(r is not None,'exact signature expiry release');res=dict(base,permit=wire(r.payload,r.tag))
    else:
     r=parse_receipt(raw,seal,self.b.signature.key);need(r.plan.owner_plan.nonce==nonce,'exact signature receipt nonce');permit=self.b.commit(raw,seal);res=dict(base,permit=wire(permit.payload,permit.tag))
    publish(self.responses,name,enc(self.key,res));self.done.add(name);out.append(name)
   except (ValueError,OSError,KeyError,TypeError):continue
  return out
