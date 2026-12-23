"""Concrete ordinary PLAIN equipment worker custody. No native actor reads.
Native request envelope must be signed by separate reviewed request key;
the common journal still independently authenticates actor and exact native
freeze, and the local journal must verify independently saved receipt bytes.
No full visual/signature/death/reconnect admission or automatic activation.
"""
from dataclasses import dataclass
from hmac import digest,compare_digest
from corrected_owner_fence import canonical,need,tick,DOMAIN,Settlement,Refused
import json,os,stat
from pathlib import Path
from hashlib import sha256
from corrected_gear_journal import CorrectedGearJournal,parse_plan,parse_receipt,parse_frame_debit
from corrected_gear_admission import sign_current_title,sign_earned_rank,Signed
REQUEST=b'origins/corrected-ordinary-gear-native-request/1\0'
ACK=b'origins/corrected-ordinary-gear-native-freeze/1\0'
@dataclass(frozen=True)
class Reserved:
 plan:object
 permit:object
 admission:Signed
class CorrectedOrdinaryGearWorker:
 def __init__(self,journal,request_key,title_key,rank_key,workshop=None,*,explicit=False,budget=None,playerdata=None):
  need(explicit is True and type(journal)is CorrectedGearJournal and journal.frame_recipes is not None,'explicit exact ordinary gear journal + native frame debit')
  keys=(request_key,title_key,rank_key);need(all(type(k)is bytes and len(k)==32 and any(k)for k in keys)and len(set(keys))==3 and not set(keys)&{journal.key,journal.common._coordinator,*journal.common.keys.values()},'independent ordinary gear request/title/rank keys')
  self.j=journal;self.c=journal.common;self.request,self.title,self.rank=keys;self.workshop=workshop;self.budget=budget;self.playerdata=playerdata
  if playerdata is not None:need(isinstance(playerdata,Path)and playerdata.is_absolute()and playerdata.resolve()==playerdata and playerdata.name=="playerdata" and playerdata.is_dir(),"exact native primary directory")
  self.materials={};self.requests={};self.freeze={};self.expired={};self.signature_move=None
  with journal.txn():journal.db.execute("CREATE TABLE IF NOT EXISTS ordinary_gear_material_request_v1(nonce TEXT PRIMARY KEY,plan BLOB NOT NULL,material BLOB NOT NULL)")
 def _native(self,raw,seal):
  need(type(raw)is bytes and type(seal)is bytes and len(seal)==32 and compare_digest(seal,digest(self.request,REQUEST+raw,'sha256')),'exact native ordinary request signature')
  g=parse_plan(raw);self.j._scope(g);need(g.body['loadedVisualProfile']=='none' and g.body['appearance'] in ('plain','title_move') or self.signature_move is not None and self.signature_move.authorized_move(g),'ordinary PLAIN or separately reviewed exact signature move only');return g
 def _lane_tag(self,p):return digest(self.c.keys[p.lane],DOMAIN+b'PLAN\0'+canonical(p.body()),'sha256')
 def reserve(self,raw,seal,now,*,materials=None):
  g=self._native(raw,seal);p=g.owner_plan;need(tick(now)and p.observed<=now<=p.expires,'exact saved request window')
  for nonce,(old,_) in list(self.requests.items()):
   if now>old.expires+120 and self.c.outstanding(old.owner) is None:self.requests.pop(nonce,None);self.freeze.pop(nonce,None);self.expired.pop(nonce,None)
  need(len(self.requests)<4096 or p.nonce in self.requests,'bounded exact gear request roster');prior=self.requests.get(p.nonce);need(prior is None or prior==(p,raw),'changed request');self.requests[p.nonce]=(p,raw);current=self.c.outstanding(p.owner)
  if p.lane=='GEAR_CRAFT' and self.budget is not None:
   from corrected_starter_material_budget import MaterialBudget
   need(type(self.budget)is MaterialBudget and self.budget.w is self.workshop and self.budget.shared is self.c and type(materials)is dict and set(materials)=={'frame','q1','q2','q3','common','commonCount'},'actual exact material budget')
   recipe=self.j.frame_recipes[g.body['craft']['item']];need(materials['frame']==recipe['frame'] and materials['common']==recipe['common'] and materials['commonCount']==recipe['commonCount'] and all(type(materials['q'+str(i)])is int and materials['q'+str(i)]>=0 for i in (1,2,3)),'exact native frame proposal')
   counts=[materials['q'+str(i)] for i in (1,2,3)];need(sum(counts)==recipe['frameCount'],'exact grade total');self.budget.exact_frame(p.owner,materials['frame'],*counts);self.materials[p.nonce]=materials
   with self.j.txn():
    old=self.j.db.execute("SELECT plan,material FROM ordinary_gear_material_request_v1 WHERE nonce=?",(p.nonce,)).fetchone();need(old is None or old==(raw,canonical(materials)),'changed durable material request')
    if old is None:self.j.db.execute("INSERT INTO ordinary_gear_material_request_v1 VALUES(?,?,?)",(p.nonce,raw,canonical(materials)))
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
  if p.lane=='GEAR_CRAFT' and self.budget is not None:
   m=self.materials.get(p.nonce);need(m is not None,'missing exact native material request');self.budget.exact_frame(p.owner,m['frame'],m['q1'],m['q2'],m['q3'])
  proof=sign_current_title(self.j,raw,self.title,now)if p.lane=='GEAR' else sign_earned_rank(self.j,self.workshop,raw,self.rank,now)
  permit=self.c.start(p,self._lane_tag(p),now);return Reserved(p,permit,proof)
 def commit(self,raw,seal,frame_raw=None,frame_tag=None):
  r=parse_receipt(raw,seal,self.j.key);p=r.plan.owner_plan;need(r.plan.body['loadedVisualProfile']=='none' or self.signature_move is not None and self.signature_move.authorized_move(r.plan),'ordinary PLAIN or exact previously authorized signature move receipt only')
  if p.lane=='GEAR_CRAFT' and self.budget is not None:
   d=parse_frame_debit(frame_raw,frame_tag,self.j.key,r,self.j.frame_recipes);old=self.j.db.execute('SELECT plan,material FROM ordinary_gear_material_request_v1 WHERE nonce=?',(p.nonce,)).fetchone();need(old is not None and old[0]==r.plan.raw,'durable exact native material request');m=json.loads(old[1]);need(canonical(m)==old[1],'changed durable native material request')
   need(m is not None and all(d[k]==v for k,v in m.items()),'native saved grade debit differs from exact authorized material request')
  s=self.j.commit_native(raw,seal,frame_raw,frame_tag);self.c.settle(s,digest(self.c.keys[p.lane],DOMAIN+b'SETTLE\0'+canonical(s.body()),'sha256'));permit=self.c.release_permit(p);need(permit is not None,'missing exact native settled release');return permit
 def independently_authorized_corrected_gear_plan(self,g):
  try:
   if parse_plan(g.raw)!=g:return False
   self.j._scope(g);p=g.owner_plan;q=self.requests.get(p.nonce);need(q is not None and q==(p,g.raw) and self.c.outstanding(p.owner)==(p,'reserved',None),'exact signed native ordinary request absent')
   if p.lane=='GEAR_CRAFT' and self.budget is not None:
    m=self.materials.get(p.nonce);need(m is not None,'exact credited native material request missing');self.budget.exact_frame(p.owner,m['frame'],m['q1'],m['q2'],m['q3'])
   return True
  except (ValueError,TypeError,KeyError):return False
 def independently_observed_primary(self,owner,file_sha):
  from corrected_owner_fence import uid,sh
  try:
   need(self.playerdata is not None and uid(owner) and sh(file_sha),'exact actual native primary observation')
   d=os.open(self.playerdata,os.O_DIRECTORY|os.O_RDONLY|os.O_NOFOLLOW)
   try:
    ds=os.fstat(d);name=owner+'.dat';f=os.open(name,os.O_RDONLY|os.O_NOFOLLOW,dir_fd=d)
    try:
     st=os.fstat(f);need(stat.S_ISREG(st.st_mode)and st.st_nlink==1 and 1<=st.st_size<=8*1024*1024,'bounded actual native primary')
     digest_file=sha256();left=st.st_size
     while left:
      b=os.read(f,min(left,65536));need(bool(b),'short primary');digest_file.update(b);left-=len(b)
     end=os.fstat(f);named=os.stat(name,dir_fd=d,follow_symlinks=False);identity=lambda s:(s.st_dev,s.st_ino,s.st_size,s.st_mtime_ns,s.st_nlink)
     need(not os.read(f,1) and identity(st)==identity(end)==identity(named)and digest_file.hexdigest()==file_sha,'actual native primary changed')
    finally:os.close(f)
    after=os.stat(self.playerdata,follow_symlinks=False);need((ds.st_dev,ds.st_ino)==(after.st_dev,after.st_ino),'actual native primary directory changed')
   finally:os.close(d)
   return True
  except (OSError,ValueError,TypeError,KeyError):return False
 def independently_durable_corrected_gear_receipt(self,r,seal):
  # Native actual same-file codec receipt plus independent primary byte hash.
  try:
   need(parse_receipt(r.raw,seal,self.j.key)==r,'exact native receipt')
   p=r.plan.owner_plan;held=self.c.outstanding(p.owner);need(held is not None and held[0]==p,'exact held native gear operation')
   return self.independently_observed_primary(p.owner,r.native_file) and self.c.outstanding(p.owner)==held
  except (ValueError,TypeError,KeyError):return False
 def independently_durable_lane_commit(self,s):
  try:
   if type(s)is not Settlement or not s.valid() or s.plan.lane not in ('GEAR','GEAR_CRAFT'):return False
   r=self.j.local_receipt(s.plan.nonce)
   if r is None or (r.plan.owner_plan,r.receipt_sha,r.native_file,r.committed_tick)!=(s.plan,s.receipt,s.native_file,s.settled_tick):return False
   self.j._scope(r.plan)
   frame=self.j.db.execute('SELECT receipt_sha,raw,tag FROM corrected_gear_frame_debit_v1 WHERE nonce=?',(s.plan.nonce,)).fetchone()
   if s.plan.lane=='GEAR_CRAFT':
    need(frame is not None and frame[0]==r.receipt_sha,'missing independent exact frame debit')
    d=parse_frame_debit(frame[1],frame[2],self.j.key,r,self.j.frame_recipes)
    if self.budget is not None:
     row=self.j.db.execute('SELECT plan,material FROM ordinary_gear_material_request_v1 WHERE nonce=?',(s.plan.nonce,)).fetchone();need(row is not None and row[0]==r.plan.raw,'missing exact authorized frame request');material=json.loads(row[1]);need(canonical(material)==row[1]and all(d[k]==v for k,v in material.items()),'changed exact authorized frame debit')
   else:need(frame is None,'unexpected frame debit on gear move')
   return self.j.local_receipt(s.plan.nonce)==r
  except (ValueError,TypeError,KeyError):return False
 def expire(self,raw,seal,now):
  g=self._native(raw,seal);p=g.owner_plan
  if not self.c.expire(p,now):return False
  row=self.j.db.execute('SELECT phase FROM corrected_gear_operation_v1 WHERE nonce=?',(p.nonce,)).fetchone()
  return row is None or self.j.expire_unstarted(raw)
