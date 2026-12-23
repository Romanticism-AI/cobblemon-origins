"""Concrete exact paid signature pilot worker (OFF until independent visual
review, actual native affinity and paid source custody). No detached-catalog
issuance expansion. Four known F028/F075 routes only.
"""
from dataclasses import dataclass
from hashlib import sha256
from hmac import compare_digest,digest
import json
from uuid import uuid4
from corrected_owner_fence import canonical,need,tick,sh,DOMAIN,Settlement,Refused
from corrected_signature_journal import CorrectedSignatureJournal,parse_plan,parse_receipt,RULES,INDEX
from corrected_signature_payment import sign_material_credit,sign_payment,charges,MATERIAL,DROP
from corrected_ordinary_gear_worker import CorrectedOrdinaryGearWorker
from corrected_gear_admission import Signed
REVIEW=b'origins/corrected-signature-private-review/1\0'
REQUEST=b'origins/corrected-signature-native-request/1\0'
ACK=b'origins/corrected-signature-native-freeze/1\0'
OBS=b'origins/corrected-signature-offer-observation/1\0'
OFFER=b'origins/corrected-signature-offer-control/1\0'
RESOURCE='6fae181869f66c2297e415d234a1daa55531c0671a1d715b50e48469d3b6fd30'
DATA='211ad7d0309997b54c09cc9b4aac9ff2c1976ccc2744fbf9c0e5ccb1aae729e1'
PILOT='2261fdd85142944a86c70bdad3aa649113f8ff0f557adfbcce20a3418c27de0a'
VISUAL='601f5b636d2ca7e01432b31f5675c71e67d5096d90da38ed42140e6e0ca86e7e'
RESOURCE_SHA1='8623c5ea37e6bb74daffa0fb37a4f55834d9af2b'
def h(x):return sha256(x).hexdigest()
def auth(k,domain,raw,tag):
 need(type(raw)is bytes and 1<=len(raw)<=32768 and type(tag)is bytes and len(tag)==32 and compare_digest(tag,digest(k,domain+raw,'sha256')),'exact independent native signature authority');o=json.loads(raw);need(type(o)is dict and canonical(o)==raw,'canonical signature input');return o
@dataclass(frozen=True)
class Reserved:
 plan:object
 permit:object
 payment:Signed
class CorrectedSignaturePrivateWorker:
 def __init__(self,ordinary,index,signature_key,workshop,budget,commercial,drop_credit,request_key,payment_key,material_key,drop_key,review_raw,review_tag,review_key,now,*,explicit=False,offer_key=None):
  from corrected_workshop_paid import Journal as Workshop
  from corrected_starter_material_budget import MaterialBudget
  from corrected_frostiron_paid import Journal as Commercial
  from corrected_drop_credit import CorrectedDropCreditBudget
  need(explicit is True and type(ordinary)is CorrectedOrdinaryGearWorker and ordinary.playerdata is not None and type(workshop)is Workshop and type(budget)is MaterialBudget and type(commercial)is Commercial and type(drop_credit)is CorrectedDropCreditBudget and workshop is budget.w and budget.shared is ordinary.c and commercial.shared is ordinary.c and drop_credit.gear is ordinary.j and ordinary.budget is budget and ordinary.workshop is workshop,'one actual independent signature economy/drop/native primary source')
  keys=(signature_key,request_key,payment_key,material_key,drop_key,review_key,offer_key);forbidden={ordinary.request,ordinary.title,ordinary.rank,ordinary.j.key,ordinary.c._coordinator,workshop._key,drop_credit.drop.key,drop_credit.drop.roll_key,*ordinary.c.keys.values()};need(all(type(k)is bytes and len(k)==32 and any(k)for k in keys)and len(set(keys))==len(keys)and not set(keys)&forbidden,'distinct actual signature review, payment and source keys')
  c=ordinary.c;scope=dict(world=c.world,deployment=c.deployment,stage=c.stage,geometry=c.geometry,packset=c.packset,runtime=ordinary.j.runtime)
  review=auth(review_key,REVIEW,review_raw,review_tag);expected=dict(scope=scope,resourceSha=RESOURCE,resourceSha1=RESOURCE_SHA1,dataSha=DATA,pilotSha=PILOT,basicVisualIndex=VISUAL,signatureIndex=INDEX,recipes=sorted(RULES),requestKeySha=h(request_key),paymentKeySha=h(payment_key),materialKeySha=h(material_key),dropKeySha=h(drop_key),receiptKeySha=h(signature_key),offerKeySha=h(offer_key),review='explicit-historical-visual-paid-pilot-only')
  from urllib.parse import urlparse
  from corrected_owner_fence import uid
  uri=urlparse(review.get('resourceUri',''));visual_keys=review.get('visualKeys')
  need(uid(review.get('packUuid')) and type(review.get('registryRevision'))is int and review['registryRevision']>=1 and uri.hostname is not None and uri.username is None and uri.password is None and uri.fragment=='' and (uri.scheme=='https'or uri.scheme=='http'and uri.hostname in ('localhost','127.0.0.1','::1')) and type(visual_keys)is dict and set(visual_keys)=={'resource','registry','title'}and all(sh(v)for v in visual_keys.values())and len(set(visual_keys.values()))==3,'exact independently reviewed actual visual client and registry authority')
  need(set(review)==set(expected)|{'issued','expires','packUuid','resourceUri','registryRevision','visualKeys'} and all(review[k]==v for k,v in expected.items())and tick(now)and tick(review['issued'])and tick(review['expires'])and review['issued']<=now<=review['expires'] and review['expires']-review['issued']<=288000,'independent exact bounded visual/payment review')
  self.ordinary=ordinary;self.c=c;self.workshop=workshop;self.budget=budget;self.commercial=commercial;self.drop_credit=drop_credit;self.request=request_key;self.payment=payment_key;self.material=material_key;self.drop_key=drop_key;self.review=review;self.offer_key=offer_key;self.offer_observed={};self.offer_roster={};self.visual_profile=h(review_raw);self.requests={};self.freeze={};self.expired={};self.payments={}
  self.signature=CorrectedSignatureJournal(ordinary.j,index,signature_key,self);budget.attach_signature(self.signature);commercial.attach_signature(self.signature)
  with ordinary.j.txn():ordinary.j.db.execute('CREATE TABLE IF NOT EXISTS corrected_signature_native_request_v1(nonce TEXT PRIMARY KEY,raw BLOB NOT NULL,tag BLOB NOT NULL,review_sha TEXT NOT NULL)')
 def _plan(self,raw,tag):
  auth(self.request,REQUEST,raw,tag);g=parse_plan(raw);self.signature.scope(g);need(g.body['loadedVisualProfile']==self.visual_profile and self.review['issued']<=g.owner_plan.observed<=g.owner_plan.expires<=self.review['expires'],'exact independently reviewed loaded visual profile');return g
 def _tag(self,p):return digest(self.c.keys[p.lane],DOMAIN+b'PLAN\0'+canonical(p.body()),'sha256')
 def _coverage_rule(self,owner,r):
  stock,_=self.budget.ledger(owner);drops,_=self.drop_credit.ledger(owner)
  for key,grade,units in r.debits:
   if key.startswith('material/'):
    k=key.removeprefix('material/')
    if k=='frostiron_ingot':need(units==1 and sh(self.commercial.paid_ingot(owner,grade)),'exact independently paid commercial ingot')
    else:need(stock.get((k,grade),0)>=units,'insufficient actual signature grade credit')
   else:need(grade==0 and drops.get(key,0)>=units,'insufficient actual settled DROP credit')
  # Native pilot reserve remains physically present, and must also remain
  # independently paid in the protected material ledger after exact debit.
  if r.family=='F028':need(sum(stock.get(('frostpine_timber',g),0)for g in (1,2,3))-2>=2,'independent paid post-craft Timber reserve')
  elif r.family=='F075':need(stock.get(('cistern_fitting',1),0)>=1,'independent paid Q1 repair Fitting reserve')
  levels=self.workshop.levels(owner)[1];level=levels[0];rank=1 if level<4 else 2 if level<7 else 3
  from corrected_workshop_paid import json_plan
  practice=0
  for raw, in self.c.db.execute("SELECT plan FROM owner_operation WHERE owner=? AND lane='WORKSHOP' AND state='settled' ORDER BY revision",(owner,)):
   plan=json_plan(raw);rec=self.workshop.durable(plan);_,order,_,_=self.workshop._row(plan);permit=self.c.release_permit(plan);need(permit is not None and permit.payload==canonical(dict(plan=plan.body(),phase='SETTLED',tick=rec.settled_tick,receipt=rec.receipt)),'exact signature practice source');practice+=order.recipe.realm==r.realm.lower() and order.recipe.profession=='art'
  need(rank>=r.rank and practice>=r.practice,'actual signature rank/practice below requirement');return rank,practice
 def _coverage(self,g):
  p=g.owner_plan;d=g.body['craft'];rank,practice=self._coverage_rule(p.owner,RULES[d['recipe']]);need((rank,practice)==(d['rank'],d['paidPractice']),'actual signature rank/practice differs from native proposal');return True
 def preview(self,raw,tag,now):
  from corrected_owner_fence import uid
  o=auth(self.request,OBS,raw,tag);need(set(o)=={'scope','owner','session','observed','profileSha','profileRevision','specimen','family','species','role','level','realm','visualProfile'} and o['scope']==self.review['scope']and o['visualProfile']==self.visual_profile and tick(o['observed'])and tick(now)and self.review['issued']<=o['observed']<=now<=o['observed']+4 and now+40<=self.review['expires'] and len({o['owner'],o['session'],o['specimen'],self.c.world,self.c.deployment})==5 and all(uid(o[k])for k in ('owner','session','specimen'))and sh(o['profileSha'])and type(o['profileRevision'])is int and o['profileRevision']>=1 and o['role']=='HUNTER'and type(o['level'])is int and 1<=o['level']<=10,'actual native current signature affinity')
  for owner,frame in list(self.offer_roster.items()):
   if frame['expires']<now-40 and self.c.outstanding(owner)is None:self.offer_roster.pop(owner,None);self.offer_observed.pop(owner,None)
  owner=o['owner'];head=self.c.db.execute('SELECT revision,tick FROM owner_head WHERE owner=?',(owner,)).fetchone()or(0,0);need(head[1]<=now and self.c.outstanding(owner)is None and not self.c.death_held(owner),'no signature offer while owner unresolved')
  prior=self.offer_observed.get(owner);need(prior is None or prior[0]<=o['observed'],'regressed actual signature affinity')
  offers=[]
  for rid,r in sorted(RULES.items()):
   if (o['family'],o['species'],o['realm'])!=(r.family,r.species,r.realm)or o['level']<r.level:continue
   try:rank,practice=self._coverage_rule(owner,r)
   except ValueError:continue
   previous=self.offer_roster.get(owner);prior_offer=None
   if previous is not None and previous['ownerRevision']==head[0] and all(previous[k]==o[k]for k in ('session','profileSha','profileRevision','specimen','family','species','role','level','realm','visualProfile')):
    prior_offer=next((a for a in previous['offers'] if a['recipe']==rid and (a['rank'],a['paidPractice'])==(rank,practice)),None)
   offers.append(prior_offer if prior_offer is not None else dict(recipe=rid,serial=str(uuid4()),nonce=str(uuid4()),rank=rank,paidPractice=practice))
  need((self.c.db.execute('SELECT revision,tick FROM owner_head WHERE owner=?',(owner,)).fetchone()or(0,0))==head and self.c.outstanding(owner)is None,'signature owner changed during offer')
  self.offer_observed[owner]=(o['observed'],o)
  body=dict(schema=OFFER[:-1].decode('ascii'),scope=o['scope'],owner=owner,session=o['session'],observed=o['observed'],issued=now,expires=now+8,ownerRevision=head[0],profileSha=o['profileSha'],profileRevision=o['profileRevision'],specimen=o['specimen'],family=o['family'],species=o['species'],role=o['role'],level=o['level'],realm=o['realm'],visualProfile=o['visualProfile'],offers=offers)
  need(owner in self.offer_roster or len(self.offer_roster)<50,'bounded actual signature owner offers');self.offer_roster[owner]=body;value=canonical(body);return Signed(value,digest(self.offer_key,OFFER+value,'sha256'))
 def independently_authorized_signature_plan(self,g):
  try:
   self.signature.scope(g);p=g.owner_plan;row=self.signature.db.execute('SELECT raw,tag,review_sha FROM corrected_signature_native_request_v1 WHERE nonce=?',(p.nonce,)).fetchone()
   return row is not None and row[0]==g.raw and row[2]==self.visual_profile and self._plan(row[0],row[1])==g and self._coverage(g)
  except (ValueError,TypeError,KeyError):return False
 def reserve(self,raw,tag,now):
  g=self._plan(raw,tag);p=g.owner_plan;need(tick(now)and p.observed<=now<=p.expires and self._coverage(g),'exact current native signature request and paid custody')
  persisted=self.signature.db.execute('SELECT raw,tag,review_sha FROM corrected_signature_native_request_v1 WHERE nonce=?',(p.nonce,)).fetchone()
  if persisted is None:
   frame=self.offer_roster.get(p.owner);d=g.body['craft'];need(frame is not None and frame['session']==p.session and frame['ownerRevision']+1==p.revision and frame['issued']<=p.observed<=now<=frame['expires'] and (frame['profileSha'],frame['profileRevision'],frame['specimen'],frame['family'],frame['species'],frame['level'],frame['realm'],frame['visualProfile'])==(d['profileSha'],d['profileRevision'],d['specimen'],d['family'],d['species'],d['characterLevel'],d['realm'],g.body['loadedVisualProfile']) and any((x['recipe'],x['serial'],x['nonce'],x['rank'],x['paidPractice'])==(d['recipe'],d['serial'],p.nonce,d['rank'],d['paidPractice'])for x in frame['offers']),'no exact current independent signature offer')
  else:need(persisted==(raw,tag,self.visual_profile),'changed native signature offer request')
  for nonce,(old,_,__) in list(self.requests.items()):
   if now>old.expires+120 and self.c.outstanding(old.owner)is None:self.requests.pop(nonce,None);self.freeze.pop(nonce,None);self.expired.pop(nonce,None);self.payments.pop(nonce,None)
  prior=self.requests.get(p.nonce);need(prior is None or prior==(p,raw,tag),'changed signature request');need(len(self.requests)<4096 or prior is not None,'bounded signature request roster');self.requests[p.nonce]=(p,raw,tag)
  with self.ordinary.j.txn():
   old=self.signature.db.execute('SELECT raw,tag,review_sha FROM corrected_signature_native_request_v1 WHERE nonce=?',(p.nonce,)).fetchone();need(old is None or old==(raw,tag,self.visual_profile),'changed durable signature request')
   if old is None:self.signature.db.execute('INSERT INTO corrected_signature_native_request_v1 VALUES(?,?,?,?)',(p.nonce,raw,tag,self.visual_profile))
  current=self.c.outstanding(p.owner)
  if current is None:permit=self.c.reserve(p,self._tag(p),now)
  else:need(current==(p,'reserved',None),'different/dispatched signature owner operation');self.c._cache_verify(p);self.c._fresh(p,now);permit=self.c._permit(p,'RESERVED',now)
  row=self.signature.db.execute('SELECT plan,phase FROM corrected_signature_operation_v1 WHERE nonce=?',(p.nonce,)).fetchone()
  if row is None:self.signature.reserve(raw)
  else:need(row==(raw,'reserved'),'changed exact signature reservation')
  proof=self._payment(raw,now);return Reserved(p,permit,proof)
 def _payment(self,raw,now):
  m=sign_material_credit(self.signature,self.budget,self.commercial,raw,self.material,now);dr=self.drop_credit.sign_signature_credit(self.signature,raw,self.drop_key,now);proof=sign_payment(self.signature,self.workshop,raw,m,self.material,dr,self.drop_key,self.payment,now);p=parse_plan(raw).owner_plan
  old=self.payments.get(p.nonce);need(old is None or old==proof,'changed independently signed signature payment');self.payments[p.nonce]=proof;return proof
 def current_authenticated(self,p,now):
  x=self.requests.get(p.nonce);return x is not None and x[0]==p and p.observed<=now<=p.expires and(now-p.observed<=5 or self.exclusive_native_freeze(p,now))
 def exclusive_native_freeze(self,p,now):
  x=self.freeze.get(p.nonce);return x is not None and x[0]==p and p.observed<=x[1]<=now<=p.expires and now-x[1]<=5
 def no_native_dispatch(self,p):
  x=self.expired.get(p.nonce);return x is not None and x[0]==p and x[1]>p.expires
 def ingest_ack(self,raw,tag,now):
  v=auth(self.request,ACK,raw,tag);need(set(v)=={'nonce','observed','phase','permit','permitTag'}and v['phase']in ('FROZEN','UNSTARTED')and tick(v['observed'])and tick(now)and 0<=now-v['observed']<=5,'exact native signature freeze proof')
  q=self.requests.get(v['nonce']);need(q is not None,'unknown exact native signature request');p,plan_raw,_=q;pr=bytes.fromhex(v['permit']);pt=bytes.fromhex(v['permitTag']);need(compare_digest(pt,digest(self.c._coordinator,DOMAIN+b'PERMIT\0'+pr,'sha256')),'independent exact coordinator permit')
  a=json.loads(pr);need(canonical(a)==pr and a==dict(plan=p.body(),phase='RESERVED',tick=a.get('tick'))and p.observed<=a['tick']<=p.expires,'exact signature RESERVED permit')
  if v['phase']=='UNSTARTED':
   need(v['observed']>p.expires,'unstarted signature not expired');self.expired[p.nonce]=(p,v['observed']);need(self.c.expire(p,now),'exact unstarted signature expiry');self.signature.expire_unstarted(plan_raw);return self.c.release_permit(p)
  need(p.observed<=v['observed']<=now<=p.expires,'exact signature frozen clock');self.freeze[p.nonce]=(p,v['observed']);need(self.exclusive_native_freeze(p,now),'actual signature freeze unavailable');payment=self._payment(plan_raw,now);return Reserved(p,self.c.start(p,self._tag(p),now),payment)
 def independently_durable_signature_receipt(self,r,tag):
  try:
   need(parse_receipt(r.raw,tag,self.signature.key)==r,'exact native signature receipt')
   p=r.plan.owner_plan;held=self.c.outstanding(p.owner);need(held is not None and held[0]==p,'exact native held signature');return self.ordinary.independently_observed_primary(p.owner,r.native_file) and self.c.outstanding(p.owner)==held
  except (ValueError,TypeError,KeyError):return False
 def independently_durable_lane_commit(self,s):
  try:
   if type(s)is not Settlement or not s.valid()or s.plan.lane!='SIGNATURE_CRAFT':return False
   r=self.signature.local_receipt(s.plan.nonce);return r is not None and (r.plan.owner_plan,r.receipt_sha,r.native_file,r.committed_tick)==(s.plan,s.receipt,s.native_file,s.settled_tick) and r.plan.body['loadedVisualProfile']==self.visual_profile
  except (ValueError,TypeError,KeyError):return False
 def commit(self,raw,tag):
  r=parse_receipt(raw,tag,self.signature.key);need(r.plan.body['loadedVisualProfile']==self.visual_profile,'foreign signature visual profile');s=self.signature.commit_native(raw,tag);self.c.settle(s,digest(self.c.keys[s.plan.lane],DOMAIN+b'SETTLE\0'+canonical(s.body()),'sha256'));permit=self.c.release_permit(s.plan);need(permit is not None,'exact signature release absent');return permit
