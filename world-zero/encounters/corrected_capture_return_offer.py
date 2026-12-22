"""Actual native missed returned item preflight joins exact durable original
paid stock throw before separate CAPTURE_STOCK pickup permit. No item grant."""
from dataclasses import replace,asdict
from uuid import UUID,uuid5
import json,hmac
from corrected_capture_population import *
from corrected_capture_miss_return import Journal as ReturnJournal,Request,project,intent,PRE
from corrected_owner_fence import Plan
import corrected_capture_stock as stock
DROP='ORIGINS-STAGE33-CORRECTED-MISSED-NATIVE-DROP-OFFER-V1'
ACK='ORIGINS-STAGE33-CORRECTED-MISSED-RETURN-RESERVED-V1'
READY='ORIGINS-STAGE33-CORRECTED-MISSED-RETURN-READY-V1'
EXPIRED='ORIGINS-STAGE33-CORRECTED-MISSED-RETURN-OFFER-EXPIRED-V1'
EXTRA={'species','family','realm','level','region','populationWitness','projectile','returnedItemEntity','throwTick','dropTick','observed','selected','receivedSlot','modeBefore','modeAfter','paidDebitProofSha','outcome'}
class Journal:
 def __init__(self,pop,drop_key,*,explicit=False):
  need(explicit is True and type(pop)is CorrectedCapturePopulation and type(pop.returns)is ReturnJournal and getattr(pop,'return_offers',None) is None,'actual independent corrected returned-item source')
  independent=[drop_key,*pop.keys.values(),*pop.j.keys.values(),pop.j.deploy_key,pop.physical._key,*pop.stock.shared.keys.values(),pop.stock.shared._coordinator,*(v for k,v in pop.stock.keys.items() if k!='debit'),pop.returns.pre_key,pop.returns.save_key]
  need(all(type(k)is bytes and len(k)==32 and any(k) for k in independent) and len(set(independent))==len(independent),'independent native returned item drop signer')
  self.pop,self.key=pop,drop_key;pop.return_offers=self
  pop.j.db.executescript("""CREATE TABLE IF NOT EXISTS corrected_capture_drop_offer(serial TEXT PRIMARY KEY,slot TEXT NOT NULL,generation INTEGER NOT NULL,raw BLOB NOT NULL,mac TEXT NOT NULL);
CREATE TABLE IF NOT EXISTS corrected_capture_return_offer(slot TEXT NOT NULL,generation INTEGER NOT NULL,offer_sha TEXT NOT NULL,plan BLOB NOT NULL,lane_tag BLOB NOT NULL,ack BLOB,ack_mac TEXT,PRIMARY KEY(slot,generation));
CREATE TABLE IF NOT EXISTS corrected_capture_return_offer_expired(nonce TEXT PRIMARY KEY,slot TEXT NOT NULL,generation INTEGER NOT NULL,raw BLOB NOT NULL,mac TEXT NOT NULL);""")
 def _offer(self,raw,tag,now):
  v=auth(raw,tag,self.key,DROP);need(set(v)==SEAT|EXTRA and v['scope']==self.pop.scope and v['outcome']=='NATIVE_MISSED_RETURN_AVAILABLE' and ticks(v['throwTick'])<=ticks(v['dropTick'])<=ticks(v['observed'])<=now<=v['observed']+40 and v['observed']-v['throwTick']<=1200 and type(v['selected'])is int and 0<=v['selected']<=8 and type(v['receivedSlot'])is int and 0<=v['receivedSlot']<36 and hashid(v['modeBefore'])!=hashid(v['modeAfter']),'actual exact native missed item offer')
  with self.pop.j.txn():
   self.pop._gate(now);r,p=self.pop._row(v['slot'],v['generation']);seat=self.pop._seat(r,p);self.pop._site_terminal(v,p)
   need(r[0]=='debited' and all(v[k]==seat[k] for k in SEAT),'actual paid capture seat not in returned item phase')
   debit,paid=self.pop._paid(r,p);prior=self.pop._stock_plan(r,p)
   need(v['projectile']==debit['projectile'] and v['throwTick']==debit['throwTick'] and v['paidDebitProofSha']==digest(r[9]) and hexid(v['returnedItemEntity']) not in {v[k] for k in ('entity','pokemon','actor','session','ballReservation','projectile')},'wrong actual same missed projectile/debit')
  return v,seat,prior,paid
 def prepare(self,raw,tag,host,now):
  v,seat,prior,paid=self._offer(raw,tag,now);slot,gen=v['slot'],v['generation'];s=self.pop.stock
  need(stable(host.current_native_return_drop,v,now) is True,'same actual native returned ItemEntity and current projected native inventory missing')
  with self.pop.j.txn():
   self.pop._gate(now);old=self.pop.j.db.execute('SELECT offer_sha,plan,lane_tag,ack,ack_mac FROM corrected_capture_return_offer WHERE slot=? AND generation=?',(slot,gen)).fetchone()
   found=self.pop.j.db.execute('SELECT raw,mac FROM corrected_capture_drop_offer WHERE serial=?',(digest(raw),)).fetchone()
   if found is None:self.pop.j.db.execute('INSERT INTO corrected_capture_drop_offer VALUES(?,?,?,?,?)',(digest(raw),slot,gen,raw,macstr(tag)))
   else:need(found==(raw,macstr(tag)),'different exact native drop offer')
  if old is not None:
   p=json.loads(old[1]);p.pop('schema');p=Plan(**p);lane_tag=old[2]
   if now>p.expires:
    self.cancel_expired(slot,gen,now);raise ValueError('prior true missed return unstarted expiry archived; native owner release must reconcile before new offer')
   original=self.pop.j.db.execute('SELECT raw,mac FROM corrected_capture_drop_offer WHERE serial=?',(old[0],)).fetchone();origin=auth(*original,self.key,DROP)
   need(all(origin[k]==v[k] for k in SEAT|EXTRA-{'observed'}),'changed actual pending returned item projection')
   if old[3] is not None:return old[3:]
   v=origin
  else:
   need(s.shared.outstanding(prior.owner) is None,'prior actual stock debit common release missing')
   before=stable(host.snapshot,prior.owner);head=s.shared.db.execute('SELECT revision,tick FROM owner_head WHERE owner=?',(prior.owner,)).fetchone();need(head is not None,'durable owner stock head missing')
   nonce=str(uuid5(UUID(prior.nonce),'origins-corrected-return/'+v['returnedItemEntity']+'/'+digest(raw)));request=Request(prior.nonce,v['returnedItemEntity'],v['projectile'],v['dropTick'],v['observed'],v['selected'],v['receivedSlot'],v['modeBefore'],v['modeAfter'],v['populationWitness'],v['species'],v['family'],v['realm'],v['level'],v['region'])
   provisional=Plan(prior.stage,prior.geometry,prior.packset,prior.world,prior.deployment,prior.owner,prior.session,nonce,'CAPTURE_STOCK',head[0]+1,v['observed'],v['observed']+80,'1'*64)
   o=project(s,request,provisional,before,paid);p=replace(provisional,intent=intent(s,o))
   lane_tag=stable(host.authorize_capture_return_plan,p,o,raw);s.shared._auth(p,lane_tag)
   with self.pop.j.txn():
    self.pop._gate(now);self.pop.j.db.execute('INSERT INTO corrected_capture_return_offer VALUES(?,?,?,?,?,NULL,NULL)',(slot,gen,digest(raw),canonical(p.body()),lane_tag))
  s.shared._auth(p,lane_tag);need(now<=p.expires,'actual return preflight expired without native pickup')
  found=s.db.execute('SELECT 1 FROM corrected_miss_return WHERE nonce=?',(p.nonce,)).fetchone()
  if found is None:
   if old is not None:
    request=Request(prior.nonce,v['returnedItemEntity'],v['projectile'],v['dropTick'],v['observed'],v['selected'],v['receivedSlot'],v['modeBefore'],v['modeAfter'],v['populationWitness'],v['species'],v['family'],v['realm'],v['level'],v['region'])
    o=project(s,request,p,stable(host.snapshot,prior.owner),paid);need(intent(s,o)==p.intent,'changed actual return preflight')
   # Separate independently provisioned preflight signer covers actual native
   # offer + complete independently durable native stock snapshot projection.
   pre,pt=stock.sign(PRE,self.pop.returns.preflight_fields(p,o),self.pop.returns.pre_key)
   self.pop.returns.prepare(host,p,prior,o.request,pre,pt)
  rr,o,prior2=self.pop.returns.row(p);need(rr[0]=='PREPARED' and prior2==prior,'wrong actual return stock order')
  held=s.shared.outstanding(p.owner);permit=s.shared.reserve(p,lane_tag,now) if held is None else s.shared.recovery_permit(p)
  held=s.shared.outstanding(p.owner);need(held is not None and held[:2]==(p,'reserved') and permit is not None,'wrong actual native return RESERVED')
  a=dict(scope=self.pop.scope,seat=seat,plan=p.body(),priorReceipt=o.priorReceipt,returnedItemEntity=o.request.returnedItemEntity,dropOfferSha=old[0] if old is not None else digest(raw),modeBefore=o.request.modeBefore,modeAfter=o.request.modeAfter,receivedSlot=o.request.receivedSlot,selected=o.request.selected,commonPermit=dict(raw=permit.payload.hex(),tag=permit.tag.hex()),observed=now,expires=p.expires)
  ack,at=wrap(ACK,a,self.pop.keys['witness'])
  with self.pop.j.txn():self.pop._gate(now);self.pop.j.db.execute('UPDATE corrected_capture_return_offer SET ack=?,ack_mac=? WHERE slot=? AND generation=?',(ack,at,slot,gen))
  return ack,at
 def _order(self,slot,gen,now):
  with self.pop.j.txn():
   self.pop._gate(now);r,pop=self.pop._row(slot,gen);seat=self.pop._seat(r,pop);row=self.pop.j.db.execute('SELECT offer_sha,plan,lane_tag,ack,ack_mac FROM corrected_capture_return_offer WHERE slot=? AND generation=?',(slot,gen)).fetchone()
   need(r[0]=='debited' and row is not None and row[3] is not None,'actual missed return offer reservation unavailable')
   p=json.loads(row[1]);p.pop('schema');p=Plan(**p);a=auth(row[3],row[4],self.pop.keys['witness'],ACK)
   need(a['seat']==seat and a['plan']==p.body() and a['dropOfferSha']==row[0] and now<=p.expires,'changed or expired actual missed return reservation')
  self.pop.stock.shared._auth(p,row[2]);return p,a,row[2]
 def start(self,slot,gen,now,host):
  p,a,tag=self._order(slot,gen,now);s=self.pop.stock;held=s.shared.outstanding(p.owner)
  need(held is not None and held[0]==p and held[1] in ('reserved','started'),'actual native return common reservation missing')
  if held[1]=='reserved':
   need(stable(host.exact_corrected_stock_reserved,p,now) is True,'actual native return RESERVED install not acknowledged')
   return s.shared.start(p,tag,now)
  return s.shared.recovery_permit(p)
 def confirm(self,slot,gen,host,now):
  p,a,tag=self._order(slot,gen,now);r,o,prior=self.pop.returns.row(p);held=self.pop.stock.shared.outstanding(p.owner);need(held is not None and held[:2]==(p,'started'),'actual native return STARTED not installed')
  if r[0]=='PREPARED':self.pop.returns.start(host,p)
  r,o,prior=self.pop.returns.row(p);need(r[0]=='STARTED','actual native return pickup already used')
  a=dict(a);a.pop('commonPermit');a.update(observed=now,expires=min(p.expires,now+20));return wrap(READY,a,self.pop.keys['witness'])

 def pending_acks(self,now):
  out=[]
  for slot,gen,offer_sha,praw,tag,raw,mac in self.pop.j.db.execute('SELECT slot,generation,offer_sha,plan,lane_tag,ack,ack_mac FROM corrected_capture_return_offer WHERE ack IS NOT NULL'):
   a=auth(raw,mac,self.pop.keys['witness'],ACK)
   if now>a['expires']:continue
   p=json.loads(praw);p.pop('schema');p=Plan(**p);self.pop.stock.shared._auth(p,tag)
   held=self.pop.stock.shared.outstanding(p.owner)
   if held is None or held[:2]!=(p,'reserved'):continue
   r,o,prior=self.pop.returns.row(p);need(r[0]=='PREPARED' and a['plan']==p.body() and a['dropOfferSha']==offer_sha and a['priorReceipt']==o.priorReceipt,'wrong actual pending returned item authorization')
   out.append((raw,mac));need(len(out)<=100,'too many pending native returned item permits')
  return tuple(out)
 def settle_pickup(self,raw,tag,host,now):
  """Actual MissToken and native same-file returned inventory receipt must
  both persist before separate logical credit and physical retirement."""
  v=auth(raw,tag,self.pop.keys['miss'],MISS);slot,gen=v['slot'],v['generation']
  with self.pop.j.txn():
   self.pop._gate(now);r,pop=self.pop._row(slot,gen);row=self.pop.j.db.execute('SELECT plan FROM corrected_capture_return_offer WHERE slot=? AND generation=?',(slot,gen)).fetchone()
   need(row is not None and r[16]==raw and r[17]==macstr(tag),'actual retained native missed pickup missing')
   p=json.loads(row[0]);p.pop('schema');p=Plan(**p)
  class ActualMiss:
   def actual_corrected_native_miss_pickup(self,plan,o):
    need(plan==p,'different actual native miss pickup order');return raw,bytes.fromhex(macstr(tag))
   def __getattr__(self,k):return getattr(host,k)
  receipt=self.pop.returns.recover(ActualMiss(),p);shared=self.pop.stock.shared;release=shared.release_permit(p)
  if release is None:
   lane_tag=stable(host.authorize_capture_return_settlement,receipt);shared.settle(receipt,lane_tag);release=shared.release_permit(p)
  need(release is not None and shared.release_permit(p)==release,'actual returned stock common release missing')
  return release,self.pop.miss_permit(slot,gen,p,now)

 def cancel_expired(self,slot,gen,now):
  from corrected_capture_return_expiry import cancel_unstarted
  with self.pop.j.txn():
   self.pop._gate(now);r,pop=self.pop._row(slot,gen);row=self.pop.j.db.execute('SELECT offer_sha,plan,lane_tag,ack,ack_mac FROM corrected_capture_return_offer WHERE slot=? AND generation=?',(slot,gen)).fetchone();need(row is not None and r[0]=='debited','no undispatched actual returned item offer')
   p=json.loads(row[1]);p.pop('schema');p=Plan(**p)
  shared=self.pop.stock.shared;shared._auth(p,row[2]);need(now>p.expires,'actual native return reservation still current')
  release=shared.release_permit(p)
  if release is None:need(shared.expire(p,now),'actual returned item native no-dispatch expiry not independently proved');release=shared.release_permit(p)
  release2=cancel_unstarted(self.pop.returns,p,now);need(release==release2,'changed exact returned stock expiry permit')
  v=dict(scope=self.pop.scope,slot=slot,generation=gen,offerSha=row[0],plan=p.body(),laneTag=row[2].hex(),ack=None if row[3] is None else dict(raw=row[3].hex(),tag=row[4]),expiryPermit=dict(raw=release.payload.hex(),tag=release.tag.hex()),observed=now)
  raw,tag=wrap(EXPIRED,v,self.pop.keys['witness'])
  with self.pop.j.txn():
   self.pop._gate(now);need(self.pop._row(slot,gen)==(r,pop) and self.pop.j.db.execute('SELECT offer_sha,plan,lane_tag,ack,ack_mac FROM corrected_capture_return_offer WHERE slot=? AND generation=?',(slot,gen)).fetchone()==row,'changed exact genuine missed return expiry')
   self.pop.j.db.execute('INSERT INTO corrected_capture_return_offer_expired VALUES(?,?,?,?,?)',(p.nonce,slot,gen,raw,tag));self.pop.j.db.execute('DELETE FROM corrected_capture_return_offer WHERE slot=? AND generation=?',(slot,gen))
  return release
 def expired_ack(self,nonce,now):
  with self.pop.j.txn():
   self.pop._gate(now);row=self.pop.j.db.execute('SELECT raw,mac FROM corrected_capture_return_offer_expired WHERE nonce=?',(nonce,)).fetchone();need(row is not None,'no independently expired return offer archive')
   v=auth(row[0],row[1],self.pop.keys['witness'],EXPIRED);p=dict(v['plan']);p.pop('schema');p=Plan(**p)
  release=self.pop.stock.shared.release_permit(p);need(release is not None and v['expiryPermit']==dict(raw=release.payload.hex(),tag=release.tag.hex()),'changed actual common no-dispatch expiry');return release
