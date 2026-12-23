"""Fresh corrected Woodland paid stock journal; no migration or startup registration.
Pure historical cell/digest types only. Every paid stock change uses the corrected
global owner fence and independently signed full inventory readback.
"""
from dataclasses import asdict,dataclass,replace
from pathlib import Path
from uuid import UUID
from hashlib import sha256,md5
from hmac import digest
from contextlib import contextmanager
import json,sqlite3,os,re
from capture_ball_economy_review import Cell,Snapshot,ITEMS,APR,RAW,METAL,BALL
from capture_stock_native_wire import inventory_digest
from capture_supply_journal import snapshot,stable
from corrected_capture_stock_source import Book
from corrected_owner_fence import CorrectedOwnerFenceJournal,Plan,Settlement,canonical,need,uid,sh
from corrected_origin_journal import auth,POLICY,BASIS,PAIR,SOLO,hexuid
SCHEMA='origins/corrected-capture-stock/1'
NATIVE='ORIGINS-STAGE33-CORRECTED-CAPTURE-STOCK-SAVE-V1'
REGISTRY='ORIGINS-STAGE33-CORRECTED-CAPTURE-STOCK-REGISTRY-V1'
HIT='ORIGINS-STAGE33-CORRECTED-CAPTURE-STOCK-HIT-V1'
RESERVATION='ORIGINS-STAGE33-CORRECTED-CAPTURE-PAID-RESERVATION-V1'
DEBIT='ORIGINS-STAGE33-CORRECTED-CAPTURE-PAID-NATIVE-DEBIT-V1'
MODE_POLICY='bd48999fcb94d4facdf429224ebeffe89bc9424d9ddebf72443a43496d9c8e74'
MODE_UNIT='000b351d1d7b0acd3c4f4159873bcbf2039cc572b4fcd9cf0de4bf3de79ec567'
def h(x):return sha256(x).hexdigest()
def hit_event(geometry,actor,session,node,marker,tick):
 return str(UUID(bytes=md5(f"origins/corrected-capture-stock-hit/1/{geometry}/{actor}/{session}/{node}/{marker}/{tick}".encode("ascii")).digest(),version=3))
def sign(domain,m,key):
 raw=canonical([domain,m]);return raw,digest(key,raw,'sha256')
def mode_scope(s):
 return dict(deployment=UUID(s.deployment).hex,world=UUID(s.world).hex,archive=s.geometry,stage=s.stage,packset=s.packset,policy=POLICY,geometryBasis=BASIS,pairSelection=PAIR,soloSelection=SOLO,modeSchema='corrected-woodland-ordinary-and-capture-v1',populationPolicy=MODE_POLICY)
@dataclass(frozen=True)
class Target:
 slot:str;generation:int;unitFingerprint:str
 def valid(self):
  return type(self.slot)is str and re.fullmatch('[a-z0-9-]+/bed-01',self.slot) is not None and type(self.generation)is int and self.generation>0 and self.unitFingerprint==MODE_UNIT
@dataclass(frozen=True)
class Order:
 action:str;source:str;selected:int;before:Snapshot;after:Snapshot;observed:int;target:Target|None
def projection(s,nonce,action,selected,units):
 need(type(s)is Snapshot and s.valid() and uid(nonce) and nonce!=s.last_nonce and type(selected)is int and 0<=selected<=8,'exact stock input')
 cells=list(s.cells);credits=list(s.credits)
 def debit(item,n,slots):
  j=ITEMS.index(item);need(credits[j]>=n,'unearned stock')
  left=n
  for i in slots:
   c=cells[i]
   if c and c.plain_stock and c.item==item and c.digest==units[item]:
    k=min(c.count,left);cells[i]=None if k==c.count else replace(c,count=c.count-k);left-=k
    if not left:break
  need(left==0,'exact plain native stock missing');credits[j]-=n
 def output(item,n):
  j=ITEMS.index(item);need(credits[j]+n<=2**31-1,'stock cap');left=n
  for i in range(36):
   c=cells[i]
   if c and c.plain_stock and c.item==item and c.digest==units[item] and c.count<64:
    k=min(64-c.count,left);cells[i]=replace(c,count=c.count+k);left-=k
    if not left:break
  if left:
   for i in range(36):
    if cells[i] is None:
     k=min(64,left);cells[i]=Cell(item,units[item],k,True);left-=k
     if not left:break
  need(left==0,'no complete output space');credits[j]+=n
 if action=='harvest_apricorn':output(APR,1)
 elif action=='harvest_raw_copper':output(RAW,1)
 elif action=='blacksmith_refine':debit(RAW,1,range(36));output(METAL,1)
 elif action=='artisan_assemble':debit(APR,4,range(36));debit(METAL,1,range(36));output(BALL,4)
 elif action=='ball_throw':debit(BALL,1,(selected,))
 else:raise ValueError('unknown stock action')
 return replace(s,revision=s.revision+1,last_nonce=nonce,cells=tuple(cells),credits=tuple(credits))
def order(book,s,nonce,action,source,selected,observed,target,units):
 need(sh(source) and type(observed)is int and 0<=observed<=2**63-1201 and ((action=='ball_throw' and type(target)is Target and target.valid()) or (action!='ball_throw' and target is None)),'exact stock source/target')
 return Order(action,source,selected,s,projection(s,nonce,action,selected,units),observed,target)
def intent(book,o):
 return h(canonical(dict(schema=SCHEMA,source=book.identity,order=asdict(o))))
def decode(book,raw,units):
 d=json.loads(raw);s=snapshot(d['before']);a=snapshot(d['after']);t=None if d['target'] is None else Target(**d['target']);o=order(book,s,a.last_nonce,d['action'],d['source'],d['selected'],d['observed'],t,units)
 need(canonical(asdict(o))==raw,'changed stock order');return o
class Journal:
 def __init__(self,path,book,shared,registry_raw,registry_tag,keys,*,create=False):
  need(type(book)is Book and type(shared)is CorrectedOwnerFenceJournal and (book.stage,book.geometry,book.packset)==(shared.stage,shared.geometry,shared.packset),'exact corrected stock scope')
  need(set(keys)=={'registry','hit','native','debit','ball'} and all(type(k)is bytes and len(k)==32 and any(k) for k in keys.values()) and len(set(keys.values())|set(shared.keys.values())|{shared._coordinator})==len(shared.keys)+6,'distinct source keys')
  self.book=book;self.shared=shared;self.keys=dict(keys);self.scope=mode_scope(shared)
  reg=auth(registry_raw,registry_tag,keys['registry'],REGISTRY);need(set(reg)=={'scope','source','units','modeUnit'} and reg['scope']==self.scope and reg['source']==book.identity and reg['modeUnit']==MODE_UNIT and set(reg['units'])==set(ITEMS) and all(sh(x) for x in reg['units'].values()) and len(set(reg['units'].values()))==4,'exact actual full native registry')
  self.units=reg['units'];p=Path(path).absolute();need(not p.is_symlink(),'private stock file')
  if create:fd=os.open(p,os.O_CREAT|os.O_EXCL|os.O_WRONLY,0o600);os.close(fd)
  need(p.is_file() and p.stat().st_nlink==1 and p.stat().st_mode&0o077==0,'private stock journal')
  self.db=sqlite3.connect(p.as_uri()+'?mode=rw',uri=True,isolation_level=None)
  try:
   self.db.execute('PRAGMA synchronous=EXTRA')
   meta=(SCHEMA,shared.world,shared.deployment,book.identity,h(registry_raw))
   if create:
    with self.tx():
     self.db.execute('CREATE TABLE meta(schema,world,deployment,source,registry)');self.db.execute('INSERT INTO meta VALUES(?,?,?,?,?)',meta)
     self.db.execute('CREATE TABLE owners(owner PRIMARY KEY,realm,revision,nonce,credits)')
     self.db.execute('CREATE TABLE nodes(node PRIMARY KEY,due,owner,actorSession,marker,hits,last)')
     self.db.executemany('INSERT INTO nodes VALUES(?,0,NULL,NULL,NULL,0,0)',[(n,) for n in book.nodes])
     self.db.execute('CREATE TABLE hits(event PRIMARY KEY,raw UNIQUE,tag)')
     self.db.execute('CREATE TABLE orders(nonce PRIMARY KEY,owner,phase,plan,orderRaw,node,started,binding,entity UNIQUE,pokemon UNIQUE,debitRaw,debitTag,projectile UNIQUE,saveRaw,saveTag,receipt UNIQUE,nativeFile UNIQUE,saved)')
     self.db.execute("CREATE UNIQUE INDEX pending_owner ON orders(owner) WHERE phase NOT IN ('COMMITTED','EXPIRED')")
     self.db.execute("CREATE UNIQUE INDEX pending_node ON orders(node) WHERE phase NOT IN ('COMMITTED','EXPIRED') AND node IS NOT NULL")
    fd=os.open(p.parent,os.O_RDONLY|os.O_DIRECTORY);os.fsync(fd);os.close(fd)
   need(self.db.execute('SELECT * FROM meta').fetchall()==[meta],'foreign/historical stock journal')
   # Exact same schema lineage, only independent pre-dispatch EXPIRED rows
   # become terminal; old builds fail closed on those rows, never grant stock.
   with self.tx():
    for name,columns,tail in (('pending_owner','owner',''),('pending_node','node',' AND node IS NOT NULL')):
     old=f"CREATE UNIQUE INDEX {name} ON orders({columns}) WHERE phase!='COMMITTED'"+tail
     new=f"CREATE UNIQUE INDEX {name} ON orders({columns}) WHERE phase NOT IN ('COMMITTED','EXPIRED')"+tail
     row=self.db.execute('SELECT sql FROM sqlite_master WHERE type=? AND name=?',('index',name)).fetchone()
     need(row is not None and row[0] in (old,new),'foreign stock pending index')
     if row[0]==old:self.db.execute('DROP INDEX '+name);self.db.execute(new)
    self.db.execute("CREATE TABLE IF NOT EXISTS corrected_procurement_expiry(nonce TEXT PRIMARY KEY,raw BLOB NOT NULL,tag BLOB NOT NULL)")

  except BaseException:self.db.close();raise
 @contextmanager
 def tx(self):
  self.db.execute('BEGIN IMMEDIATE')
  try:yield;self.db.execute('COMMIT')
  except BaseException:self.db.execute('ROLLBACK');raise
 def close(self):self.db.close()
 def head(self,owner):
  r=self.db.execute('SELECT realm,revision,nonce,credits FROM owners WHERE owner=?',(owner,)).fetchone()
  return (*r[:3],tuple(json.loads(r[3]))) if r else None
 def matches(self,s):return s.world==self.shared.world and self.head(s.owner)==(s.realm,s.revision,s.last_nonce,s.credits)
 def enroll(self,host,owner):
  s=stable(host.snapshot,owner);need(type(s)is Snapshot and s.valid() and s.owner==owner and s.world==self.shared.world and s.revision==0 and s.last_nonce is None and s.credits==(0,0,0,0) and stable(host.fresh_corrected_stock,s,self.book.identity) is True,'fresh actual zero stock credits')
  with self.tx():need(self.head(owner) is None,'already enrolled');self.db.execute('INSERT INTO owners VALUES(?,?,0,NULL,?)',(owner,s.realm,canonical(s.credits)))
 def nursery_hit(self,host,raw,tag):
  hit=auth(raw,tag,self.keys['hit'],HIT)
  need(set(hit)=={'scope','source','actor','session','event','node','marker','tick'} and hit['scope']==self.scope and hit['source']==self.book.identity and all(uid(hit[k]) for k in ('actor','session','event','marker')) and hit['node'] in self.book.nodes and type(hit['tick'])is int and 0<=hit['tick']<=2**63-1201,'exact signed native nursery strike')
  need(hit['event']==hit_event(self.book.geometry,hit['actor'],hit['session'],hit['node'],hit['marker'],hit['tick']),'exact one native hit identity')
  s=stable(host.snapshot,hit['actor']);n=self.book.nodes[hit['node']];now=hit['tick']
  need(self.matches(s) and s.realm==n['realm'] and self.shared.outstanding(s.owner) is None and stable(host.exact_corrected_nursery_hit,hit,n,s) is True,'actual installed native crop/source protection missing')
  with self.tx():
   due,actor,session,marker,count,last=self.db.execute('SELECT due,owner,actorSession,marker,hits,last FROM nodes WHERE node=?',(hit['node'],)).fetchone()
   need(now>=due and now>=last and not self.db.execute("SELECT 1 FROM orders WHERE node=? AND phase NOT IN ('COMMITTED','EXPIRED')",(hit['node'],)).fetchone(),'node recovering or unresolved')
   if actor is not None and now-last>=100:actor=None;count=0
   if actor is not None:need((actor,session,marker)==(hit['actor'],hit['session'],hit['marker']) and now-last>=6,'first-hitter lease')
   self.db.execute('INSERT INTO hits VALUES(?,?,?)',(hit['event'],raw,tag));count+=1;need(count<=3,'third strike already pending')
   self.db.execute('UPDATE nodes SET owner=?,actorSession=?,marker=?,hits=?,last=? WHERE node=?',(hit['actor'],hit['session'],hit['marker'],count,now,hit['node']))
  return h(raw) if count==3 else None
 def _scope(self,p,o):
  self.shared._scope(p);need(p.lane=='CAPTURE_STOCK' and p.owner==o.before.owner and p.nonce==o.after.last_nonce and p.observed==o.observed and p.intent==intent(self.book,o),'exact corrected paid stock plan')
 def prepare(self,host,p,o):
  self._scope(p,o);need(o==decode(self.book,canonical(asdict(o)),self.units) and stable(host.snapshot,p.owner)==o.before and self.matches(o.before) and self.shared.outstanding(p.owner) is None and stable(host.exact_corrected_stock_preflight,p,o,self.book.identity) is True,'actual stock gate')
  node=None
  if o.action.startswith('harvest_'):
   row=self.db.execute('SELECT raw,tag FROM hits WHERE event=?',(p.nonce,)).fetchone();need(row is not None and h(row[0])==o.source,'third signed nursery strike missing');hit=auth(row[0],row[1],self.keys['hit'],HIT);node=hit['node']
   need((hit['actor'],hit['session'],hit['event'],hit['tick'])==(p.owner,p.session,p.nonce,p.observed) and self.book.nodes[node]['resource']==(APR if o.action=='harvest_apricorn' else RAW) and self.db.execute('SELECT hits,last FROM nodes WHERE node=?',(node,)).fetchone()==(3,p.observed),'exact third paid strike')
  with self.tx():
   if self.db.execute("SELECT 1 FROM sqlite_master WHERE type='table' AND name='corrected_miss_return'").fetchone():need(not self.db.execute("SELECT 1 FROM corrected_miss_return WHERE owner=? AND phase!='COMMITTED'",(p.owner,)).fetchone(),'native returned ball pickup unresolved')
   self.db.execute("INSERT INTO orders(nonce,owner,phase,plan,orderRaw,node) VALUES(?,?,'PREPARED',?,?,?)",(p.nonce,p.owner,canonical(p.body()),canonical(asdict(o)),node))
  return o
 def _row(self,p):
  self.shared._scope(p);r=self.db.execute('SELECT phase,plan,orderRaw,node,started,binding,entity,pokemon,debitRaw,debitTag,projectile,saveRaw,saveTag,receipt,nativeFile,saved FROM orders WHERE nonce=?',(p.nonce,)).fetchone()
  need(r is not None and r[1]==canonical(p.body()),'unknown stock order');o=decode(self.book,r[2],self.units);self._scope(p,o);return r,o
 def _reservation(self,p,o):
  return dict(scope=self.scope,slot=o.target.slot,generation=o.target.generation,actor=UUID(p.owner).hex,session=UUID(p.session).hex,ballReservation=UUID(p.nonce).hex,paidBallProofSha=p.intent,unitFingerprint=o.target.unitFingerprint,ballItem=BALL,observed=p.observed,expires=p.expires)
 def reservation_wire(self,p):
  r,o=self._row(p);need(o.action=='ball_throw' and r[0]=='PREPARED' and self.shared.outstanding(p.owner)[:2]==(p,'reserved'),'exact unstarted paid stock reservation')
  return sign(RESERVATION,self._reservation(p,o),self.keys['ball'])
 def bind_original(self,host,p,entity,pokemon):
  r,o=self._row(p);need(o.action=='ball_throw' and r[0]=='PREPARED' and r[5] is None and all(hexuid(x) for x in (entity,pokemon)) and entity!=pokemon and self.shared.outstanding(p.owner)[:2]==(p,'reserved'),'exact unstarted native target')
  b=self._reservation(p,o);b.pop('observed');b.pop('expires');b.update(entity=entity,pokemon=pokemon)
  witness=stable(host.exact_corrected_capture_seat,p,b);need(sh(witness),'actual native original/witness missing');b['witness']=witness
  with self.tx():need(self._row(p)==(r,o),'stock binding changed');self.db.execute('UPDATE orders SET binding=?,entity=?,pokemon=? WHERE nonce=?',(canonical(b),entity,pokemon,p.nonce))
  return b
 def start(self,host,p):
  r,o=self._row(p);held=self.shared.outstanding(p.owner)
  need(r[0]=='PREPARED' and held is not None and held[:2]==(p,'started') and (o.action!='ball_throw' or r[5] is not None) and stable(host.snapshot,p.owner)==o.before and stable(host.exact_corrected_stock_started,p,o) is True,'exact native started stock gate')
  with self.tx():need(self._row(p)==(r,o) and self.shared.outstanding(p.owner)==held,'changed stock order');self.db.execute("UPDATE orders SET phase='STARTED',started=? WHERE nonce=?",(held[2],p.nonce))
  return o
 def debit(self,p,raw,tag):
  r,o=self._row(p);m=auth(raw,tag,self.keys['debit'],DEBIT)
  need(o.action=='ball_throw' and r[0]=='STARTED' and r[8] is None,'one actual projectile')
  seat=json.loads(r[5]);before=o.before.cells[o.selected];need(set(m)==set(seat)|{'projectile','throwTick','selected','beforeCount','afterCount'},'wrong native debit shape')
  good=all(m[k]==v for k,v in seat.items()) and hexuid(m['projectile']) and m['projectile'] not in (seat['entity'],seat['pokemon'],seat['actor'],seat['session'],seat['ballReservation']) and type(m['throwTick'])is int and r[4]<=m['throwTick']<=min(r[4]+40,p.expires) and (m['selected'],m['beforeCount'],m['afterCount'])==(o.selected,before.count,before.count-1)
  try:
   with self.tx():need(self._row(p)==(r,o),'debit changed');self.db.execute('UPDATE orders SET debitRaw=?,debitTag=?,projectile=? WHERE nonce=?',(raw,tag,m['projectile'],p.nonce))
  except sqlite3.IntegrityError:self.shared.quarantine(p);raise
  if not good:self.shared.quarantine(p);raise ValueError('genuine conflicting debit permanently held')
  return h(raw)
 def fields(self,p,o,r,tick):
  need(type(tick)is int and r[4]<=tick<=r[4]+40 and (o.action not in ('blacksmith_refine','artisan_assemble') or tick>=o.observed+40),'actual stock duration')
  if o.action=='ball_throw':need(r[8] is not None and r[10] is not None,'missing actual signed projectile debit')
  return dict(scope=self.scope,source=self.book.identity,plan=p.body(),action=o.action,selected=o.selected,revision=o.after.revision,priorNonce=o.before.last_nonce,beforeInventory=inventory_digest(o.before),afterInventory=inventory_digest(o.after),creditsBefore=list(o.before.credits),creditsAfter=list(o.after.credits),stockDigests=[self.units[x] for x in ITEMS],debitProof=h(r[8]) if r[8] else None,projectile=r[10],tick=tick)
 def _verify(self,p,o,r,raw,tag):
  m=auth(raw,tag,self.keys['native'],NATIVE);file=m.pop('nativeFileSha',None);need(sh(file) and m==self.fields(p,o,r,m.get('tick')),'actual same-file exact stock proof')
  if o.action=='ball_throw':
   debit=auth(r[8],r[9],self.keys['debit'],DEBIT);seat=json.loads(r[5]);need(all(debit[k]==v for k,v in seat.items()) and debit['projectile']==r[10] and r[4]<=debit['throwTick']<=min(m['tick'],r[4]+40,p.expires) and debit['selected']==o.selected and debit['beforeCount']==o.before.cells[o.selected].count and debit['afterCount']==debit['beforeCount']-1,'foreign native debit cannot settle')
  return Settlement(p,h(raw),file,m['tick'])
 def durable(self,p):
  r,o=self._row(p);need(r[0]=='COMMITTED','native stock not committed');s=self._verify(p,o,r,r[11],r[12]);need((s.receipt,s.native_file,s.settled_tick)==r[13:16],'changed durable stock');return s
 def recover(self,host,p):
  r,o=self._row(p)
  if r[0]=='COMMITTED':return self.durable(p)
  held=self.shared.outstanding(p.owner);need(r[0]=='STARTED' and held is not None and held[0]==p and held[1] in ('started','quarantined') and held[2]==r[4],'exact started stock')
  raw,tag=stable(host.actual_corrected_stock_receipt,p,o);s=self._verify(p,o,r,raw,tag)
  need(stable(host.snapshot,p.owner)==o.after and stable(host.exact_corrected_stock_same_file,p,o,s.native_file) is True,'actual inventory same-file freeze lost')
  with self.tx():
   need(self._row(p)==(r,o) and self.matches(o.before) and self.shared.outstanding(p.owner)==held,'changed stock head')
   self.db.execute('UPDATE owners SET revision=?,nonce=?,credits=? WHERE owner=?',(o.after.revision,p.nonce,canonical(o.after.credits),p.owner))
   if r[3]:self.db.execute('UPDATE nodes SET due=?,owner=NULL,actorSession=NULL,marker=NULL,hits=0,last=? WHERE node=?',(o.observed+1200,s.settled_tick,r[3]))
   self.db.execute("UPDATE orders SET phase='COMMITTED',saveRaw=?,saveTag=?,receipt=?,nativeFile=?,saved=? WHERE nonce=?",(raw,tag,s.receipt,s.native_file,s.settled_tick,p.nonce))
  return s
 def expire_procurement(self,host,p,raw,tag):
  # Shared owner journal is the sole release authority; this lane cannot
  # cancel a started/quarantined throw/return, inventory or character write.
  release=self.shared.release_permit(p)
  need(release is not None and release.payload==canonical(dict(plan=p.body(),phase='EXPIRED',tick=p.expires)),'exact durable never-started common expiry')
  r,o=self._row(p);need(o.action in ('harvest_apricorn','harvest_raw_copper','blacksmith_refine','artisan_assemble') and type(raw)is bytes and len(raw)>0 and type(tag)is bytes and len(tag)==32 and stable(host.exact_procurement_expiry,p,raw,tag) is True,'exact independently retained procurement expiry proof')
  with self.tx():
   prior=self.db.execute('SELECT raw,tag FROM corrected_procurement_expiry WHERE nonce=?',(p.nonce,)).fetchone()
   if r[0]=='EXPIRED':
    need(prior==(raw,tag) and all(x is None for x in r[4:]),'changed retained expired stock proof');return
   need(r[0]=='PREPARED' and all(x is None for x in r[4:]) and prior is None and self._row(p)==(r,o) and self.matches(o.before),'stock already started or changed')
   if r[3]:
    n=self.db.execute('SELECT owner,actorSession,hits,last FROM nodes WHERE node=?',(r[3],)).fetchone();need(n==(p.owner,p.session,3,p.observed),'changed native third-strike lease')
    self.db.execute('UPDATE nodes SET owner=NULL,actorSession=NULL,marker=NULL,hits=0 WHERE node=?',(r[3],))
   self.db.execute('INSERT INTO corrected_procurement_expiry VALUES(?,?,?)',(p.nonce,raw,tag))
   self.db.execute("UPDATE orders SET phase='EXPIRED' WHERE nonce=?",(p.nonce,))
 def paid_use(self,p):
  r,o=self._row(p);s=self.durable(p);permit=self.shared.release_permit(p)
  need(o.action=='ball_throw' and permit is not None and permit.payload==canonical(dict(plan=p.body(),phase='SETTLED',tick=s.settled_tick,receipt=s.receipt)),'actual released paid stock only')
  m=auth(r[8],r[9],self.keys['debit'],DEBIT)
  return dict(seat=json.loads(r[5]),paidDebitProofSha=h(r[8]),projectile=r[10],throwTick=m['throwTick'],stockReceiptSha=s.receipt,nativeFileSha=s.native_file)
