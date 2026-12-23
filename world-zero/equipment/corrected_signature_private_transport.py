"""Exact private signature worker mailbox. Separate phase domain, common authenticated envelope.
One immutable request and result; uncertain STARTED remains held."""
from hashlib import sha256
import json,os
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
  need(tick(now),'actual signature saved worker tick');names=sorted(p.name for p in self.requests.glob('*.wire'));self.done.intersection_update(names)
  # Read-only observations are not durable title operations. Retire expired
  # immutable nonce files if a native response was never received; never prune
  # SIG_REQUEST/FROZEN/RECEIPT or ordinary owner operations this way.
  for name in names:
   if not (name.endswith('.SIG_OFFER.wire')or name.endswith('.SIG_BINDING.wire')):continue
   try:
    v=dec(self.key,read(self.requests,name));o=json.loads(parts(v['wire'])[0]);need(tick(o['observed']),'exact observation tick')
    if now-o['observed']<=40:continue
    for folder in (self.responses,self.requests):
     fd=os.open(folder,os.O_DIRECTORY|os.O_RDONLY|os.O_NOFOLLOW)
     try:
      try:read(folder,name);os.unlink(name,dir_fd=fd);os.fsync(fd)
      except FileNotFoundError:pass
     finally:os.close(fd)
    self.done.discard(name)
   except (ValueError,OSError,TypeError,KeyError):continue
  names=sorted(p.name for p in self.requests.glob('*.wire'));need(len(names)<=4096,'bounded signature mailbox');out=[]
  for name in names:
   nonce,_,phasefile=name.partition('.');phase=phasefile.removesuffix('.wire')
   if name in self.done or not uid(nonce)or phase not in ('SIG_OFFER','SIG_REQUEST','SIG_FROZEN','SIG_UNSTARTED','SIG_RECEIPT','SIG_MOVE_REQUEST','SIG_BINDING'):continue
   try:
    packet=read(self.requests,name);v=dec(self.key,packet);need(set(v)==({'nonce','phase','wire','plan'}if phase=='SIG_MOVE_REQUEST' else {'nonce','phase','wire','serial','slot'}if phase=='SIG_BINDING'else {'nonce','phase','wire'}) and v['nonce']==nonce and v['phase']==phase,'exact signature mailbox request')
    base=dict(nonce=nonce,phase=phase,inputSha=sha256(packet).hexdigest())
    try:
     old=dec(self.key,read(self.responses,name));need(all(old.get(k)==value for k,value in base.items()),'immutable exact signature response');self.done.add(name);continue
    except FileNotFoundError:pass
    raw,seal=parts(v['wire'])
    if phase=='SIG_OFFER':
     result=self.b.preview(raw,seal,now);res=dict(base,permit=wire(result.raw,result.tag))
    elif phase=='SIG_MOVE_REQUEST':
     from corrected_gear_journal import parse_plan
     move=self.b.ordinary.signature_move;need(move is not None,'explicit exact signature GEAR move authority');plan,pt=parts(v['plan']);g=parse_plan(plan);need(g.owner_plan.nonce==nonce,'exact signature move nonce');r=move.admit(plan,pt,raw,seal,now);proof=move.visual_proof(g,now);res=dict(base,permit=wire(r.permit.payload,r.permit.tag),admission=wire(r.admission.raw,r.admission.tag),visual=None if proof is None else wire(proof.raw,proof.tag))
    elif phase=='SIG_BINDING':
     move=self.b.ordinary.signature_move;need(move is not None,'exact signature binding source');result=move.binding_frame(raw,seal,v['serial'],v['slot'],now);res=dict(base,permit=wire(result.raw,result.tag))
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
