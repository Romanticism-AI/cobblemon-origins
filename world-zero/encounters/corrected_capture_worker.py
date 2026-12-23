"""Private actual corrected native callback transport. No automatic activation.
The same native bytes are authenticated by the typed reducer, and worker
receipt publication is not a capture, stock refund or native insertion ACK."""
import json,hmac,os,stat,re
from pathlib import Path
from uuid import UUID
from corrected_capture_population import *
from corrected_owner_fence import Plan
from corrected_capture_saved_artifact import CorrectedCaptureSavedArtifact
from saved_absence import read
DOMAIN='ORIGINS-STAGE33-CORRECTED-CAPTURE-NATIVE-TRANSPORT-V1'
ACK='ORIGINS-STAGE33-CORRECTED-CAPTURE-NATIVE-TRANSPORT-ACK-V1'
CONTROL='ORIGINS-STAGE33-CORRECTED-CAPTURE-NATIVE-CONTROL-V1'
THROW_READY='ORIGINS-STAGE33-CORRECTED-CAPTURE-THROW-READY-V1'
WRITE_PROJECTION='ORIGINS-STAGE33-CORRECTED-CAPTURE-WRITE-PROJECTION-V1'
KEY={'REQUEST':'request','PREPARED':'prepared','BOUND':'generation','DEBIT':'debit','TERMINAL':'outcome','DROP_OFFER':'miss-drop','MISS':'miss','REMOVAL':'removal','STORE':'store','FLUSH':'flush','CUSTODY_CLEAR_STORE':'custody-clear-store'}
ORDER={k:i for i,k in enumerate(KEY)}
class Worker:
 def __init__(self,population,root,host,*,insertion_lead=8,projection_key=None,projection_key_pin=None,explicit=False):
  need(explicit is True and type(insertion_lead)is int and 2<=insertion_lead<=20 and type(population)is CorrectedCapturePopulation and type(root)is type(Path()) and root.is_absolute() and root.resolve(strict=True)==root,'exact private corrected worker')
  independent=[*population.keys.values(),*population.j.keys.values(),population.j.deploy_key,population.physical._key,*population.stock.keys.values(),*population.stock.shared.keys.values(),population.stock.shared._coordinator]
  need(type(projection_key)is bytes and len(projection_key)==32 and any(projection_key) and projection_key not in independent and projection_key_pin==digest(projection_key),'independent exact capture worker projection signer')
  st=root.stat();need(stat.S_ISDIR(st.st_mode) and stat.S_IMODE(st.st_mode)==0o700 and st.st_uid==os.geteuid(),'private corrected native receipt spool')
  self.pop,self.root,self.host=population,root,host;self.root_pin=(st.st_dev,st.st_ino);self.cursor=None;self.insertion_lead=insertion_lead;self.projection_key=projection_key;self.projection_key_pin=projection_key_pin
  population.j.db.execute('CREATE TABLE IF NOT EXISTS corrected_capture_transport(serial TEXT PRIMARY KEY,kind TEXT NOT NULL,raw BLOB NOT NULL,mac TEXT NOT NULL,accepted INTEGER NOT NULL,ack BLOB NOT NULL,ack_mac TEXT NOT NULL)')
 def _root(self):
  st=self.root.stat();need(self.root.resolve(strict=True)==self.root and (st.st_dev,st.st_ino)==self.root_pin and stat.S_IMODE(st.st_mode)==0o700 and st.st_uid==os.geteuid(),'changed actual native transport root')
 def read(self,serial):
  self._root();hashid(serial);p=self.root/(serial+'.receipt');need(stat.S_IMODE(p.lstat().st_mode)==0o600,'private native receipt mode')
  envelope=read(self.root,p.name,8192);x=json.loads(envelope);need(type(x)is list and len(x)==2 and x[0]==DOMAIN and canonical(x)==envelope,'wrong corrected native transport envelope')
  v=x[1];need(type(v)is dict and set(v)=={'kind','serial','raw','tag'} and v['serial']==serial and v['kind'] in KEY and type(v['raw'])is str and 0<len(v['raw'])<=7000 and re.fullmatch('[0-9a-f]+',v['raw']) and len(v['raw'])%2==0 and hashid(v['tag']),'wrong exact native receipt')
  raw=bytes.fromhex(v['raw']);need(digest(raw)==serial,'wrong native serial');key=self.pop.keys.get(KEY[v['kind']]);
  if v['kind']=='REQUEST':
   need(getattr(self.pop,'requests',None) is not None,'actual native capture player request source not attached');key=self.pop.requests.key
  if v['kind']=='DROP_OFFER':
   need(getattr(self.pop,'return_offers',None) is not None,'actual native missed return source not attached');key=self.pop.return_offers.key
  if v['kind']=='CUSTODY_CLEAR_STORE':
   need(self.pop.custody is not None,'explicit corrected custody clear source not attached');key=self.pop.custody.store_key
  value=raw_auth(raw,v['tag'],key)
  if v['kind']=='TERMINAL':need(type(value)is list and len(value)==4 and value[0]==OUTCOME,'wrong native terminal wire');fields=value[3]
  elif v['kind'] in ('REMOVAL','STORE','CUSTODY_CLEAR_STORE'):need(type(value)is dict,'wrong native raw object');fields=value
  else:need(type(value)is list and len(value)==2 and value[0]==dict(REQUEST='ORIGINS-STAGE33-CORRECTED-CAPTURE-PLAYER-REQUEST-V1',PREPARED=PREPARED,BOUND=GEN,DEBIT=DEBIT,DROP_OFFER='ORIGINS-STAGE33-CORRECTED-MISSED-NATIVE-DROP-OFFER-V1',MISS=MISS,FLUSH=FLUSH)[v['kind']],'wrong exact native event domain');fields=value[1]
  need(type(fields)is dict and fields['scope']==self.pop.scope and type(fields['generation'])is int and fields['generation']>0 and fields['slot'] in self.pop.sites,'wrong corrected event scope')
  return v['kind'],raw,v['tag'],fields
 def _plan(self,fields):
  raw=self.pop.stock.db.execute('SELECT plan FROM orders WHERE nonce=?',(str(UUID(hex=fields['ballReservation'])),)).fetchone()
  need(raw is not None,'actual paid stock plan missing');v=json.loads(raw[0]);v.pop('schema');p=Plan(**v);need(p.valid() and canonical(p.body())==raw[0] and UUID(p.owner).hex==fields['actor'] and UUID(p.session).hex==fields['session'] and p.intent==fields['paidBallProofSha'],'wrong exact native stock plan')
  return p
 def _retained(self,slot,gen,now):
  with self.pop.j.txn():
   self.pop._gate(now);exists=self.pop.j.db.execute('SELECT 1 FROM corrected_capture_generation WHERE slot=? AND generation=?',(slot,gen)).fetchone()
   return self.pop._row(slot,gen) if exists else (None,None)
 def ingest(self,serial,now):
  k,raw,tag,v=self.read(serial);slot,gen=v['slot'],v['generation'];ticks(now)
  with self.pop.j.txn():
   self.pop._gate(now);past=self.pop.j.db.execute('SELECT kind,raw,mac,ack,ack_mac FROM corrected_capture_transport WHERE serial=?',(serial,)).fetchone()
   if past is not None:
    need(past[:3]==(k,raw,tag),'changed immutable actual receipt');a=auth(past[3],past[4],self.pop.keys['witness'],ACK);need(a['serial']==serial and a['kind']==k and a['slot']==slot and a['generation']==gen,'wrong retained worker ACK');return past[3:]
  if k=='REQUEST':
   need(getattr(self.pop,'requests',None) is not None,'actual native capture request source unavailable')
   owner=str(UUID(hex=v['actor']))
   if self.pop.stock.head(owner) is None:
    need(stable(self.host.current_capture_request,v,now) is True,'actual native first capture request required');self.pop.stock.enroll(self.host,owner)
   issued,issued_mac=self.pop.requests.ingest(raw,tag,self.host,now)
   ack,mac=wrap(ACK,dict(scope=self.pop.scope,serial=serial,kind=k,slot=slot,generation=gen,entity=None,pokemon=None,state='reserved-stock',accepted=now,requestAckSha=digest(issued)),self.pop.keys['witness'])
   with self.pop.j.txn():
    self.pop._gate(now);self.pop.j.db.execute('INSERT INTO corrected_capture_transport VALUES(?,?,?,?,?,?,?)',(serial,k,raw,tag,now,ack,mac))
   return ack,mac
  r,p=self._retained(slot,gen,now)
  # Each crash-recovery shortcut rechecks the retained signed raw proof.
  if k=='PREPARED':
   if r is None:self.pop.prepare(raw,tag,self._plan(v),self.host,now)
   else:need((r[2],r[3])==(raw,tag),'different retained actual prepare')
   r,p=self._retained(slot,gen,now)
   if r[0]=='prepared':self.schedule_insertion(slot,gen,serial,now,lead=self.insertion_lead)
  elif k=='BOUND':
   need(r is not None,'actual prepared seat not yet durable')
   if r[5] is None:self.pop.bound(raw,tag,self.host,now)
   else:need((r[5],r[6])==(raw,tag),'different retained actual B')
   r,p=self._retained(slot,gen,now)
   if r[7] is None:self.pop.bind_seat(slot,gen,self.host,now)
  elif k=='DEBIT':
   need(r is not None and r[7] is not None,'actual durable native seat missing')
   plan=self.pop._stock_plan(r,p);stockrow,_=self.pop.stock._row(plan)
   if stockrow[8] is None:self.pop.stock.debit(plan,raw,bytes.fromhex(tag))
   else:need((stockrow[8],macstr(stockrow[9]))==(raw,tag),'different independently retained native debit')
   self.pop.paid_debit(raw,tag,now)
  elif k=='TERMINAL':self.pop.terminal(raw,tag,now)
  elif k=='DROP_OFFER':
   need(getattr(self.pop,'return_offers',None) is not None,'actual native missed return offer authority unavailable');self.pop.return_offers.prepare(raw,tag,self.host,now)
  elif k=='MISS':
   self.pop.missed(raw,tag,now)
   if getattr(self.pop,'return_offers',None) is not None:self.pop.return_offers.settle_pickup(raw,tag,self.host,now)
  elif k=='REMOVAL':self.pop.removed(raw,tag,now)
  elif k=='STORE':self.pop.storage(raw,tag,now)
  elif k=='CUSTODY_CLEAR_STORE':
   need(self.pop.custody is not None,'explicit corrected custody clear source not attached');self.pop.custody.store(raw,tag,now)
  elif k=='FLUSH':
   prior=None if r is None or r[20] is None else digest(r[20])
   self.pop.flush(raw,tag,now,previous_sha=prior)
  r,p=self._retained(slot,gen,now);need(r is not None,'no actual retained capture result')
  ack,mac=wrap(ACK,dict(scope=self.pop.scope,serial=serial,kind=k,slot=slot,generation=gen,entity=p['entity'],pokemon=p['pokemon'],state=r[0],accepted=now),self.pop.keys['witness'])
  with self.pop.j.txn():
   self.pop._gate(now);self.pop.j.db.execute('INSERT INTO corrected_capture_transport VALUES(?,?,?,?,?,?,?)',(serial,k,raw,tag,now,ack,mac))
  return ack,mac
 def start_throw(self,slot,gen,now):
  """Actual seated target first. Independently signed CAPTURE_STOCK
  STARTED permit follows actual native RESERVED freeze. No debit yet."""
  with self.pop.j.txn():
   self.pop._gate(now);r,p=self.pop._row(slot,gen);need(r[0]=='seated','actual native seated target required');seat=self.pop._seat(r,p);plan=self.pop._stock_plan(r,p)
  stock=self.pop.stock;sr,o=stock._row(plan);held=stock.shared.outstanding(plan.owner);need(sr[0] in ('PREPARED','STARTED') and sr[5] is not None and json.loads(sr[5])==seat and held is not None and held[0]==plan and held[1] in ('reserved','started') and now<=plan.expires,'exact actual paid seat/common stock reservation')
  if held[1]=='started':return stock.shared.recovery_permit(plan)
  need(stable(self.host.exact_corrected_stock_reserved,plan,now) is True,'actual native capture RESERVED install not acknowledged')
  tag=self.pop.requests.plan_tag(plan) if getattr(self.pop,'requests',None) is not None else stable(self.host.retained_capture_stock_plan_tag,plan);need(type(tag)is bytes and len(tag)==32,'independent actual stock plan signer')
  return stock.shared.start(plan,tag,now)
 def confirm_throw(self,slot,gen,now):
  """Read actual native STARTED install through stock Host and then commit
  same exact inventory preflight; only then expose immutable throw plan."""
  with self.pop.j.txn():
   self.pop._gate(now);r,p=self.pop._row(slot,gen);need(r[0]=='seated','actual seated capture target required');seat=self.pop._seat(r,p);plan=self.pop._stock_plan(r,p)
  stock=self.pop.stock;sr,o=stock._row(plan);held=stock.shared.outstanding(plan.owner);need(held is not None and held[0]==plan and held[1]=='started' and sr[5] is not None and json.loads(sr[5])==seat and now<=plan.expires,'actual STARTED common stock handoff')
  if sr[0]=='PREPARED':stock.start(self.host,plan)
  sr,o=stock._row(plan);need(sr[0]=='STARTED' and sr[8] is None and stock.shared.outstanding(plan.owner)==held,'native paid throw already used or no exact start')
  return wrap(THROW_READY,dict(scope=self.pop.scope,seat=seat,plan=plan.body(),observed=now,expires=min(now+20,plan.expires)),self.pop.keys['witness'])
 def recover_throw(self,slot,gen,now):
  with self.pop.j.txn():
   self.pop._gate(now);r,p=self.pop._row(slot,gen);need(r[0] not in ('prepared','inserting','bound','seated') and r[9] is not None,'actual selected native debit not yet observed');plan=self.pop._stock_plan(r,p);seat=self.pop._seat(r,p)
  stock=self.pop.stock;shared=stock.shared;receipt=stock.recover(self.host,plan);release=shared.release_permit(plan)
  if release is None:
   tag=stable(self.host.authorize_capture_stock_settlement,receipt);shared.settle(receipt,tag);release=shared.release_permit(plan)
  need(release is not None and stock.paid_use(plan)['seat']==seat,'actual independently durable paid throw common release')
  return release
 def write_projection(self,slot,gen,now,*,returned=False):
  """Independent immutable inventory/credit projection before native debit
  or pickup. Native callback adds actual projectile/debit or MissToken
  fields and same actual tick; never waits for worker before native save."""
  from dataclasses import asdict
  from corrected_capture_stock import inventory_digest,ITEMS
  with self.pop.j.txn():
   self.pop._gate(now);r,p=self.pop._row(slot,gen);seat=self.pop._seat(r,p);prior=self.pop._stock_plan(r,p)
  if returned:
   need(r[0]=='debited' and getattr(self.pop,'return_offers',None) is not None,'actual missed return projection unavailable')
   plan,a,tag=self.pop.return_offers._order(slot,gen,now);row,o,actual_prior=self.pop.returns.row(plan);need(actual_prior==prior and row[0]=='STARTED','actual native return not yet started')
   extra=dict(priorReceipt=o.priorReceipt,priorFile=o.priorFile,paidDebit=o.paidDebit,projectile=o.request.projectile,returnedItem=o.request.returnedItemEntity,received=o.request.receivedSlot,modeBefore=o.request.modeBefore,modeAfter=o.request.modeAfter);selected=o.request.selected
  else:
   need(r[0]=='seated','actual native throw projection unavailable');plan=prior;row,o=self.pop.stock._row(plan);need(row[0]=='STARTED' and row[8] is None and json.loads(row[5])==seat,'actual native selected stock not independently started')
   extra=None;selected=o.selected
  held=self.pop.stock.shared.outstanding(plan.owner);need(held is not None and held[:2]==(plan,'started') and plan.observed<=now<=plan.expires,'exact independently durable common STARTED stock projection')
  return wrap(WRITE_PROJECTION,dict(scope=self.pop.scope,seat=seat,plan=plan.body(),action='miss_return' if returned else 'ball_throw',realm=o.before.realm,revision=o.after.revision,priorNonce=o.before.last_nonce,selected=selected,beforeCells=[None if x is None else asdict(x) for x in o.before.cells],beforeInventory=inventory_digest(o.before),afterInventory=inventory_digest(o.after),creditsBefore=list(o.before.credits),creditsAfter=list(o.after.credits),stockDigests=[self.pop.stock.units[x] for x in ITEMS],extra=extra,observed=now,expires=min(plan.expires,now+20)),self.projection_key)
 def control(self,now):
  """Exact signed worker snapshot; native reads only in-memory immutable
  verified frame, no synchronous SQLite or future-tick mutation from polling."""
  with self.pop.j.txn():
   self.pop._gate(now);rows=[];available=[]
   for slot in sorted(self.pop.sites):
    physical=self.pop.physical.latest_locked(slot)
    if physical is None:available.append(dict(slot=slot,generation=1))
    elif physical['state']=='retired' and physical['readyAt']<=now:available.append(dict(slot=slot,generation=physical['generation']+1))
    found=self.pop.j.db.execute('SELECT generation FROM corrected_capture_generation WHERE slot=? ORDER BY generation DESC LIMIT 1',(slot,)).fetchone()
    if found is None:continue
    gen=found[0];r,p=self.pop._row(slot,gen);row=dict(slot=slot,generation=gen,state=r[0],entity=p['entity'],pokemon=p['pokemon'],actor=p['actor'],session=p['session'],preparedSha=digest(r[2]),boundSha=None if r[5] is None else digest(r[5]),retirementSha=None if r[22] is None else digest(r[22]),insertion=None,seat=None)
    ip=self.pop.j.db.execute('SELECT raw,mac FROM corrected_capture_insertion WHERE slot=? AND generation=?',(slot,gen)).fetchone()
    if r[0]=='inserting' and ip is not None:
     v=auth(ip[0],ip[1],self.pop.keys['witness'],INSERTION)
     if now<=v['insertTick']:row['insertion']=dict(raw=ip[0].hex(),tag=ip[1])
    if r[7] is not None and r[0]!='retired':
     self.pop._seat(r,p);row['seat']=dict(raw=r[7].hex(),tag=r[8])
    rows.append(row)
  return wrap(CONTROL,dict(scope=self.pop.scope,observed=now,expires=now+20,available=available,rows=rows),self.pop.keys['witness'])
 def schedule_insertion(self,slot,generation,prepared_sha,now,lead=8):
  need(type(lead)is int and 2<=lead<=20,'bounded independent native insertion lead')
  return self.pop.insertion_permit(slot,generation,prepared_sha,now+lead,self.host,now)
 def drain(self,now,*,limit=16):
  need(type(limit)is int and 1<=limit<=64,'bounded corrected native worker');self._root();candidates=[]
  for p in sorted(self.root.iterdir()):
   if p.name.startswith('.origins-receipt-work-') and p.name.endswith('.tmp'):continue
   need(re.fullmatch('[0-9a-f]{64}\\.receipt',p.name) is not None,'foreign corrected native receipt spool file')
   serial=p.stem
   if self.pop.j.db.execute('SELECT 1 FROM corrected_capture_transport WHERE serial=?',(serial,)).fetchone():continue
   try:
    k,raw,tag,fields=self.read(serial);tick=fields.get('eventTick',fields.get('throwTick',fields.get('pickupTick',fields.get('observed',fields.get('flushTick',fields.get('queuedTick',fields.get('observedTick',0)))))))
    candidates.append((ORDER[k],ticks(tick),serial))
   except (OSError,ValueError,KeyError,TypeError):continue # immutable invalid source held; no ACK
   need(len(candidates)<=4096,'actual pending native callback roster unbounded')
  out=[]
  # At most limit attempted, but one held late stock outcome must not block unrelated sites.
  ordered=sorted(candidates)
  if self.cursor is not None:ordered=[x for x in ordered if x>self.cursor]+[x for x in ordered if x<=self.cursor]
  for item in ordered[:limit]:
   _,_,s=item;self.cursor=item
   try:out.append((s,'accepted',self.ingest(s,now)))
   except (OSError,ValueError,KeyError,TypeError) as e:out.append((s,'held',str(e)))
  return tuple(out)
