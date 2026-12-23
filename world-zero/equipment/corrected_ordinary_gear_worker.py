"""Concrete ordinary PLAIN equipment worker custody. No native actor reads.
Native request envelope must be signed by separate reviewed request key;
the common journal still independently authenticates actor and exact native
freeze, and the local journal must verify independently saved receipt bytes.
No full visual/signature/death/reconnect admission or automatic activation.
"""
from dataclasses import dataclass
from hmac import digest,compare_digest
from corrected_owner_fence import canonical,need,tick,DOMAIN
import json
from corrected_gear_journal import CorrectedGearJournal,parse_plan,parse_receipt
from corrected_gear_admission import sign_current_title,sign_earned_rank,Signed
REQUEST=b'origins/corrected-ordinary-gear-native-request/1\0'
ACK=b'origins/corrected-ordinary-gear-native-freeze/1\0'
@dataclass(frozen=True)
class Reserved:
 plan:object
 permit:object
 admission:Signed
class CorrectedOrdinaryGearWorker:
 def __init__(self,journal,request_key,title_key,rank_key,workshop=None,*,explicit=False):
  need(explicit is True and type(journal)is CorrectedGearJournal and journal.frame_recipes is not None,'explicit exact ordinary gear journal + native frame debit')
  keys=(request_key,title_key,rank_key);need(all(type(k)is bytes and len(k)==32 and any(k)for k in keys)and len(set(keys))==3 and not set(keys)&{journal.key,journal.common._coordinator,*journal.common.keys.values()},'independent ordinary gear request/title/rank keys')
  self.j=journal;self.c=journal.common;self.request,self.title,self.rank=keys;self.workshop=workshop;self.requests={};self.freeze={};self.expired={}
 def _native(self,raw,seal):
  need(type(raw)is bytes and type(seal)is bytes and len(seal)==32 and compare_digest(seal,digest(self.request,REQUEST+raw,'sha256')),'exact native ordinary request signature')
  g=parse_plan(raw);self.j._scope(g);need(g.body['loadedVisualProfile']=='none' and g.body['appearance'] in ('plain','title_move'),'ordinary PLAIN only');return g
 def _lane_tag(self,p):return digest(self.c.keys[p.lane],DOMAIN+b'PLAN\0'+canonical(p.body()),'sha256')
 def reserve(self,raw,seal,now):
  g=self._native(raw,seal);p=g.owner_plan;need(tick(now)and p.observed<=now<=p.expires,'exact saved request window')
  for nonce,(old,_) in list(self.requests.items()):
   if now>old.expires+120 and self.c.outstanding(old.owner) is None:self.requests.pop(nonce,None);self.freeze.pop(nonce,None);self.expired.pop(nonce,None)
  need(len(self.requests)<4096 or p.nonce in self.requests,'bounded exact gear request roster');prior=self.requests.get(p.nonce);need(prior is None or prior==(p,raw),'changed request');self.requests[p.nonce]=(p,raw);current=self.c.outstanding(p.owner)
  if current is None:permit=self.c.reserve(p,self._lane_tag(p),now)
  else:
   # Recover only exact unstarted reservation after transport interruption;
   # never generate a second native operation/STARTED permit.
   need(current[0]==p and current[1]=='reserved','different or dispatched common operation');self.c._cache_verify(p);self.c._fresh(p,now);permit=self.c._permit(p,'RESERVED',now)
  try:
   row=self.j.db.execute('SELECT plan,phase FROM corrected_gear_operation_v1 WHERE nonce=?',(p.nonce,)).fetchone()
   if row is None:self.j.reserve(raw)
   else:need(row==(raw,'reserved'),'changed ordinary reservation')
   proof=sign_current_title(self.j,raw,self.title,now)if p.lane=='GEAR' else sign_earned_rank(self.j,self.workshop,raw,self.rank,now)
   return Reserved(p,permit,proof)
  except Exception:
   # Common reservation remains fail-closed. An independently proved
   # no-dispatch expiration must release it; this never infers rollback.
   raise
 def current_authenticated(self,p,now):
  q=self.requests.get(p.nonce);return q is not None and q[0]==p and p.observed<=now<=p.expires and (now-p.observed<=5 or self.exclusive_native_freeze(p,now))
 def exclusive_native_freeze(self,p,now):
  v=self.freeze.get(p.nonce);return v is not None and v[0]==p and p.observed<=v[1]<=now<=p.expires and now-v[1]<=5
 def no_native_dispatch(self,p):
  v=self.expired.get(p.nonce);return v is not None and v[0]==p and v[1]>p.expires
 def ingest_ack(self,raw,seal,now):
  need(type(raw)is bytes and len(raw)<=20000 and type(seal)is bytes and len(seal)==32 and compare_digest(seal,digest(self.request,ACK+raw,'sha256')),'actual native gear freeze envelope')
  v=json.loads(raw);need(type(v)is dict and canonical(v)==raw and set(v)=={'nonce','observed','phase','permit','permitTag'} and v['phase']in ('FROZEN','UNSTARTED') and tick(v['observed'])and tick(now)and 0<=now-v['observed']<=5,'exact saved ordinary freeze/expiry');q=self.requests.get(v['nonce']);need(q is not None,'unknown actual ordinary request');p,plan_raw=q;pr=bytes.fromhex(v['permit']);pt=bytes.fromhex(v['permitTag'])
  need(compare_digest(pt,digest(self.c._coordinator,DOMAIN+b'PERMIT\0'+pr,'sha256')),'independent common coordinator permit')
  a=json.loads(pr);need(canonical(a)==pr and set(a)=={'plan','phase','tick'}and a['phase']=='RESERVED'and a['plan']==p.body()and p.observed<=a['tick']<=p.expires,'exact original RESERVED permit')
  request_tag=digest(self.request,REQUEST+plan_raw,'sha256')
  if v['phase']=='UNSTARTED':
   need(v['observed']>p.expires,'early unstarted expiry');self.expired[p.nonce]=(p,v['observed']);return self.expire(plan_raw,request_tag,now)
  need(p.observed<=v['observed']<=now<=p.expires,'native freeze outside exact request');self.freeze[p.nonce]=(p,v['observed']);return self.start(plan_raw,request_tag,now)
 def start(self,raw,seal,now):
  g=self._native(raw,seal);p=g.owner_plan;need(self.j._row(g)[5]=='reserved' and self.exclusive_native_freeze(p,now),'missing exact local gear reservation or independently signed native freeze')
  proof=sign_current_title(self.j,raw,self.title,now)if p.lane=='GEAR' else sign_earned_rank(self.j,self.workshop,raw,self.rank,now)
  permit=self.c.start(p,self._lane_tag(p),now);return Reserved(p,permit,proof)
 def commit(self,raw,seal,frame_raw=None,frame_tag=None):
  r=parse_receipt(raw,seal,self.j.key);p=r.plan.owner_plan;need(r.plan.body['loadedVisualProfile']=='none','ordinary PLAIN receipt only')
  s=self.j.commit_native(raw,seal,frame_raw,frame_tag);self.c.settle(s,digest(self.c.keys[p.lane],DOMAIN+b'SETTLE\0'+canonical(s.body()),'sha256'));permit=self.c.release_permit(p);need(permit is not None,'missing exact native settled release');return permit
 def expire(self,raw,seal,now):
  g=self._native(raw,seal);p=g.owner_plan
  if not self.c.expire(p,now):return False
  row=self.j.db.execute('SELECT phase FROM corrected_gear_operation_v1 WHERE nonce=?',(p.nonce,)).fetchone()
  return row is None or self.j.expire_unstarted(raw)
