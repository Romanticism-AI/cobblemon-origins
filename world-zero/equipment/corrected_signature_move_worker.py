"""Optional exact GEAR signature move authority attached to the existing ordinary
worker. Same owner lane, no alternative title journal or ordinary visual alias."""
from hmac import digest
import json
from hashlib import sha256
from corrected_owner_fence import canonical,need,tick,sh
from corrected_gear_journal import parse_plan
from corrected_gear_admission import Signed,SCHEMA
from corrected_signature_private_worker import CorrectedSignaturePrivateWorker,auth,RESOURCE,DATA
from corrected_signature_journal import APPEARANCE,RULES
REVIEW=b'origins/corrected-signature-move-review/1\0'
OBS=b'origins/corrected-signature-native-move/1\0'
VISUAL='LOADED_VISUAL_PROFILE'
def h(x):return sha256(x).hexdigest()
class CorrectedSignatureMoveWorker:
 def __init__(self,signature,review_raw,review_tag,review_key,visual_key,binding_key,now,*,explicit=False):
  need(explicit is True and type(signature)is CorrectedSignaturePrivateWorker and signature.ordinary.signature_move is None and type(visual_key)is bytes and len(visual_key)==32 and any(visual_key)and type(review_key)is bytes and len(review_key)==32 and any(review_key) and type(binding_key)is bytes and len(binding_key)==32 and any(binding_key)and len({review_key,visual_key,binding_key})==3,'explicit independent signature GEAR mover')
  o=auth(review_key,REVIEW,review_raw,review_tag);need(set(o)=={'scope','visualProfile','visualKeySha','bindingKeySha','nativeRequestKeySha','issued','expires','review'}and o['scope']==signature.review['scope']and o['visualProfile']==signature.visual_profile and o['visualKeySha']==h(visual_key)and o['bindingKeySha']==h(binding_key)and o['nativeRequestKeySha']==h(signature.request)and o['review']=='explicit-exact-signature-move-only'and tick(now)and signature.review['issued']<=o['issued']<=now<=o['expires']<=signature.review['expires'],'exact independently reviewed signature move')
  need(len({review_key,visual_key,binding_key,signature.request,signature.payment,signature.material,signature.drop_key,signature.offer_key,signature.signature.key,signature.ordinary.request,signature.ordinary.title,signature.ordinary.rank,signature.ordinary.j.key,signature.c._coordinator,*signature.c.keys.values()})==14+len(signature.c.keys),'distinct signature mover custody')
  self.s=signature;self.b=signature.ordinary;self.j=self.b.j;self.c=self.b.c;self.visual=visual_key;self.binding=binding_key;self.review=o;self.review_sha=h(review_raw)
  with self.j.txn():self.j.db.execute('CREATE TABLE IF NOT EXISTS corrected_signature_native_move_v1(nonce TEXT PRIMARY KEY,plan BLOB NOT NULL,raw BLOB NOT NULL,tag BLOB NOT NULL,review TEXT NOT NULL)')
  self.b.signature_move=self
 def _check(self,g,raw,tag):
  o=auth(self.s.request,OBS,raw,tag);p=g.owner_plan;m=g.body['move'];need(set(o)=={'scope','planSha','owner','session','serial','fingerprint','visualProfile','observed','registrySnapshotSha','titleReceipt','affinity'}and o['scope']==self.s.review['scope']and o['planSha']==p.intent and o['owner']==p.owner and o['session']==p.session and o['serial']==g.serial and o['fingerprint']==g.title_fingerprint and o['visualProfile']==g.body['loadedVisualProfile']==self.s.visual_profile and o['observed']==p.observed and self.review['issued']<=p.observed<=p.expires<=self.review['expires'],'exact actual native signature move request')
  title=self.j.settled_title(g.serial);need(title is not None and title[0]==p.owner and title[2]==m['epoch']and title[3]==g.title_fingerprint and title[4]==APPEARANCE and title[7]==4,'exact settled pilot signature title')
  genesis=self.j.settled_receipt(title[-1]);need(genesis is not None and genesis.receipt_sha==o['titleReceipt']and genesis.plan.body['loadedVisualProfile']==self.s.visual_profile,'exact signature genesis custody')
  r=RULES.get(genesis.plan.body['craft']['recipe']);need(r is not None and (r.item,r.grade,r.slot)==(title[1],title[5],title[6])and ((m['slot']=='FEET'and r.family=='F028')or(m['slot']=='RELIC'and r.family=='F075')),'exact pilot move slot')
  a=o['affinity']
  if m['equip']:
   need(sh(o['registrySnapshotSha'])and type(a)is dict and set(a)=={'specimen','family','species','role','level','profileSha','profileRevision'}and (a['family'],a['species'],a['role'])==(r.family,r.species,'HUNTER')and type(a['level'])is int and r.level<=a['level']<=10 and sh(a['profileSha'])and type(a['profileRevision'])is int and a['profileRevision']>=1,'actual current native affinity and reviewed visual seat required')
   from corrected_owner_fence import uid
   need(uid(a['specimen']) and a['specimen'] not in (p.owner,p.session,p.world,p.deployment,p.nonce,g.serial),'exact actual native specimen')
  else:need(o['registrySnapshotSha']=='none' and a is None,'removing signature needs no active affinity or visual modifier')
  return o
 def admit(self,plan,plan_tag,raw,tag,now):
  g=parse_plan(plan);p=g.owner_plan;need(p.lane=='GEAR' and tick(now)and p.observed<=now<=p.expires and now-p.observed<=5,'bounded signature move request');self._check(g,raw,tag)
  with self.j.txn():
   old=self.j.db.execute('SELECT plan,raw,tag,review FROM corrected_signature_native_move_v1 WHERE nonce=?',(p.nonce,)).fetchone();need(old is None or old==(plan,raw,tag,self.review_sha),'changed native signature move')
   if old is None:self.j.db.execute('INSERT INTO corrected_signature_native_move_v1 VALUES(?,?,?,?,?)',(p.nonce,plan,raw,tag,self.review_sha))
  return self.b.reserve(plan,plan_tag,now)
 def authorized_move(self,g):
  try:
   p=g.owner_plan;row=self.j.db.execute('SELECT plan,raw,tag,review FROM corrected_signature_native_move_v1 WHERE nonce=?',(p.nonce,)).fetchone();return p.lane=='GEAR' and row is not None and row[0]==g.raw and row[3]==self.review_sha and self._check(g,row[1],row[2]) is not None
  except (ValueError,TypeError,KeyError):return False
 def visual_proof(self,g,now):
  if not g.body['move']['equip']:return None
  p=g.owner_plan;need(self.authorized_move(g)and p.observed<=now<=p.expires and self.j._row(g)[5]=='reserved','exact pending signature equip visual authority');row=self.j.db.execute('SELECT raw,tag FROM corrected_signature_native_move_v1 WHERE nonce=?',(p.nonce,)).fetchone();o=self._check(g,*row)
  body=dict(g.body['scope'],schema=SCHEMA,kind=VISUAL,intent=p.intent,titleFingerprint=g.title_fingerprint,sourceSha=h(canonical(dict(nativeMove=h(row[0]),titleReceipt=o['titleReceipt'],review=self.review_sha))),loadedProfileSha=self.s.visual_profile,resourceSha=RESOURCE,dataSha=DATA,registrySnapshotSha=o['registrySnapshotSha'],loadedProfileReviewed=True)
  raw=canonical(body);return Signed(raw,digest(self.visual,(SCHEMA+'\0'+VISUAL+'\0').encode()+raw,'sha256'))

 def binding_frame(self,raw,tag,serial,slot,now):
  from corrected_signature_binding import sign_binding
  o=auth(self.s.request,b'origins/corrected-signature-offer-observation/1\0',raw,tag);need(self.review['issued']<=now<=self.review['expires'] and now<=o['observed']+8,'exact bounded signature binding review')
  end=min(o['observed']+8,self.review['expires']);proofs=[]
  for t in range(now,end+1):
   v=sign_binding(self.s,raw,tag,self.binding,slot,serial,t);proofs.append(dict(raw=v.raw.hex(),tag=v.tag.hex()))
  body=canonical(dict(scope=self.s.review['scope'],owner=o['owner'],session=o['session'],serial=serial,slot=slot,issued=now,expires=end,proofs=proofs));return Signed(body,digest(self.binding,b'origins/corrected-signature-binding-frame/1\0'+body,'sha256'))
