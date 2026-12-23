"""Off-thread private death mailbox bridge. Shares exact directory format with
ordinary transport but a separate namespace of native death phases. No native
thread filesystem work, no unsupported recovery/respawn generation.
"""
from hashlib import sha256
from corrected_owner_fence import canonical,need,uid,tick
from corrected_ordinary_gear_transport import read,publish,enc,dec,wire,parts,_dir
from corrected_gear_death_worker import CorrectedGearDeathWorker
class CorrectedGearDeathTransport:
 def __init__(self,worker,requests,responses,mailbox_key,*,explicit=False):
  need(explicit is True and type(worker)is CorrectedGearDeathWorker and _dir(requests)and _dir(responses)and requests!=responses and requests not in responses.parents and responses not in requests.parents,'actual private death worker paths')
  need(type(mailbox_key)is bytes and len(mailbox_key)==32 and any(mailbox_key)and mailbox_key not in {worker.reconnect,worker.death_key,worker.prior_key,worker.ordinary.request,worker.ordinary.title,worker.ordinary.rank,worker.gear.key,worker.common._coordinator,*worker.common.keys.values()},'independent actual death mailbox')
  self.worker=worker;self.requests=requests;self.responses=responses;self.key=mailbox_key;self.done=set()
 def poll(self,now):
  need(tick(now),'exact saved death worker clock');files=sorted(x.name for x in self.requests.glob('*.wire'));need(len(files)<=4096,'bounded actual death request roster');out=[]
  for name in files:
   nonce,_,suffix=name.partition('.');phase=suffix.removesuffix('.wire')
   if not uid(nonce)or phase not in ('DEATH_PRIOR','DEATH_HOLD','DEATH_RECEIPT','DEATH_QUARANTINE')or name in self.done:continue
   try:
    packet=read(self.requests,name);v=dec(self.key,packet);need(v.get('nonce')==nonce and v.get('phase')==phase,'exact actual death mailbox identity');base=dict(nonce=nonce,phase=phase,inputSha=sha256(packet).hexdigest())
    try:
     existing=dec(self.key,read(self.responses,name));need(all(existing.get(k)==x for k,x in base.items()),'changed retained death response');self.done.add(name);continue
    except FileNotFoundError:pass
    if phase=='DEATH_PRIOR':
     need(set(v)=={'nonce','phase','observation'},'actual native dead primary observation');r=self.worker.observe_prior(nonce,v['observation'],now);res=dict(base,permit=wire(r.raw,r.tag))
    elif phase=='DEATH_HOLD':
     need(set(v)=={'nonce','phase','wire'},'actual native death start');raw,seal=parts(v['wire']);h=self.worker.j.parse_hold(raw,seal);need(h.nonce==nonce,'wrong actual native death nonce');r=self.worker.begin(raw,seal);res=dict(base,permit=wire(r.raw,r.tag))
    elif phase=='DEATH_RECEIPT':
     from corrected_gear_death_journal import auth,RECEIPT
     need(set(v)=={'nonce','phase','wire'},'actual native death replacement');raw,seal=parts(v['wire']);o=auth(raw,seal,self.worker.death_key,RECEIPT);need(o['nonce']==nonce,'wrong actual native death receipt nonce');r=self.worker.commit(raw,seal);res=dict(base,permit=wire(r.raw,r.tag))
    else:
     need(set(v)=={'nonce','phase','owner'}and uid(v['owner']),'exact native death quarantine');need(self.worker.quarantine(v['owner'],nonce),'no exact durable death to quarantine');r=self.worker.j.checked_row(nonce);need(r is not None and r[1][4]=='quarantined','actual held death quarantine lost');res=dict(base,permit=wire(r[0].raw,r[0].tag))
    publish(self.responses,name,enc(self.key,res));self.done.add(name);out.append(name)
   except (ValueError,OSError,KeyError,TypeError):continue # durable hold remains, never mint/replay stock death
  return out
