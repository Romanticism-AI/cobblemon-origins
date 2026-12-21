"""OFF protected-world capture supply durable acquisition/refinement/assembly entitlement ledger.
Plain vanilla/Cobblemon stock alone cannot be spent; every material credit is a proved shared node receipt.
No native writer, ore/plant placement, ordinary crafting suppression producer or capture host is mounted.
"""
from dataclasses import dataclass,asdict,replace
from pathlib import Path
from contextlib import contextmanager
from hashlib import md5
from uuid import UUID
import sqlite3,os,json
from capture_ball_economy_review import Review,StockRegistry,Snapshot,Cell,Request,Plan,plan,GEOMETRY,APR,RAW,ITEMS,REFILL,HITS,HIT_CADENCE,h,hv,u,need,canon
SCHEMA='origins/capture-supply-ledger/2/cb094'
@dataclass(frozen=True)
class Hit:
 nonce:str;owner:str;world:str;realm:str;session:str;node:str;marker:str;tick:int;direct:bool;authenticated:bool;loaded:bool;grounded:bool
@dataclass(frozen=True)
class HarvestPlan:
 hit:Hit;before:Snapshot;after:Snapshot;slot:int;item:str;prior_due:int;next_due:int
@dataclass(frozen=True)
class Saved:
 nonce:str;plan_sha:str;after:Snapshot;native_file_sha:str;same_file:bool;independently_verified:bool;durable:bool

def event_id(owner,node,marker,tick):return str(UUID(bytes=md5(f'origins/capture-stock-hit/1/{GEOMETRY}/{owner}/{node}/{marker}/{tick}'.encode('ascii')).digest(),version=3))
def stable(fn,*args):
 a=fn(*args);need(a==fn(*args),'independent native custody changed');return a
def snapshot(d):return Snapshot(d['owner'],d['world'],d['realm'],d['level'],d['artisan'],d['blacksmith'],d['revision'],d['last_nonce'],tuple(None if v is None else Cell(**v) for v in d['cells']),tuple(d['credits']))
def unpack(kind,raw):
 d=json.loads(raw)
 if kind=='HARVEST':return HarvestPlan(Hit(**d['hit']),snapshot(d['before']),snapshot(d['after']),d['slot'],d['item'],d['prior_due'],d['next_due'])
 return Plan(Request(**d['request']),snapshot(d['before']),snapshot(d['after']),tuple(tuple(v) for v in d['debits']),tuple(tuple(v) for v in d['outputs']),d['work_ticks'])
def nonce(p):return p.hit.nonce if type(p) is HarvestPlan else p.request.nonce
def harvest_projection(registry,hit,s,item,due):
 digest=registry.get(item);need(item in (APR,RAW) and hv(digest) and hit.tick>=due>=0,'exact native harvest material/due');cells=list(s.cells);slot=next((i for i,c in enumerate(cells[:36]) if c is not None and c.plain_stock and (c.item,c.digest)==(item,digest) and c.count<64),None)
 if slot is None:slot=next((i for i,c in enumerate(cells[:36]) if c is None),None)
 need(slot is not None,'stock inventory full; no output/credit/cooldown spent');old=cells[slot];cells[slot]=Cell(item,digest,1 if old is None else old.count+1,True);credits=list(s.credits);credits[ITEMS.index(item)]+=1;need(credits[ITEMS.index(item)]<=2**31-1,'credit cap');after=replace(s,revision=s.revision+1,last_nonce=hit.nonce,cells=tuple(cells),credits=tuple(credits));return HarvestPlan(hit,s,after,slot,item,due,hit.tick+REFILL)
class Journal:
 _schema=SCHEMA
 def _extra_init(self):pass
 def __init__(self,path,review,registry,*,create=False):
  need(type(review) is Review and type(registry) is StockRegistry and registry.valid(),'exact actual native stock registry and reviewed regional source');self.review=review;self.registry=registry;p=Path(path).absolute();need(not p.is_symlink(),'no capture ledger symlink')
  if create:fd=os.open(p,os.O_CREAT|os.O_EXCL|os.O_WRONLY,0o600);os.close(fd)
  need(p.is_file() and p.stat().st_nlink==1 and p.stat().st_mode&0o077==0,'private exact capture supply ledger');self.db=sqlite3.connect(p.as_uri()+'?mode=rw',uri=True,isolation_level=None,timeout=5)
  try:
   self.db.execute('PRAGMA journal_mode=DELETE');self.db.execute('PRAGMA synchronous=EXTRA')
   if create:
    with self.tx():
     self.db.execute('CREATE TABLE meta(schema TEXT,world TEXT,survey TEXT,recipe TEXT,registry BLOB,tick INTEGER)');self.db.execute('INSERT INTO meta VALUES(?,?,?,?,?,0)',(self._schema,registry.world,review.survey_sha,review.recipe_sha,canon(asdict(registry))));self.db.execute('CREATE TABLE owners(owner TEXT PRIMARY KEY,realm TEXT,revision INTEGER,last_nonce TEXT,credits BLOB)');self.db.execute('CREATE TABLE nodes(node TEXT PRIMARY KEY,due INTEGER,holder TEXT,session TEXT,marker TEXT,hits INTEGER,last_tick INTEGER)');self.db.executemany('INSERT INTO nodes VALUES(?,0,NULL,NULL,NULL,0,0)',[(n,) for n in review.nodes]);self.db.execute('CREATE TABLE strikes(nonce TEXT PRIMARY KEY)');self.db.execute('CREATE TABLE orders(nonce TEXT PRIMARY KEY,owner TEXT,kind TEXT,node TEXT,phase TEXT,payload BLOB,file_sha TEXT)');self.db.execute('CREATE UNIQUE INDEX one_owner ON orders(owner) WHERE phase IN ("PREPARED","STARTED")');self.db.execute('CREATE UNIQUE INDEX one_node ON orders(node) WHERE node IS NOT NULL AND phase IN ("PREPARED","STARTED")');self._extra_init()
    fd=os.open(p.parent,os.O_RDONLY|os.O_DIRECTORY)
    try:os.fsync(fd)
    finally:os.close(fd)
   need(self.db.execute('SELECT schema,world,survey,recipe,registry FROM meta').fetchall()==[(self._schema,registry.world,review.survey_sha,review.recipe_sha,canon(asdict(registry)))],'foreign world or exact stock registry')
  except BaseException:self.db.close();raise
 @contextmanager
 def tx(self):
  self.db.execute('BEGIN IMMEDIATE')
  try:yield;self.db.execute('COMMIT')
  except BaseException:self.db.execute('ROLLBACK');raise
 def close(self):self.db.close()
 def owner(self,owner):
  r=self.db.execute('SELECT realm,revision,last_nonce,credits FROM owners WHERE owner=?',(owner,)).fetchone();return (r[0],r[1],r[2],tuple(json.loads(r[3]))) if r else None
 def matches(self,s):return type(s) is Snapshot and s.valid() and s.world==self.registry.world and self.owner(s.owner)==(s.realm,s.revision,s.last_nonce,s.credits)
 def enroll(self,host,owner):
  s=stable(host.snapshot,owner);need(type(s) is Snapshot and s.valid() and (s.owner,s.world,s.revision,s.last_nonce,s.credits)==(owner,self.registry.world,0,None,(0,0,0,0)) and stable(host.fresh_authorized,owner,s) is True,'fresh zero credits only; no inherited vanilla stock')
  with self.tx():need(self.owner(owner) is None,'already enrolled');self.db.execute('INSERT INTO owners VALUES(?,?,?,?,?)',(owner,s.realm,0,None,canon(s.credits)))
 def free(self,owner,event):return not self.db.execute('SELECT 1 FROM orders WHERE nonce=? OR (owner=? AND phase IN ("PREPARED","STARTED"))',(event,owner)).fetchone() and not self.db.execute('SELECT 1 FROM strikes WHERE nonce=?',(event,)).fetchone()
 def harvest(self,host,owner,event):
  hit=stable(host.native_hit,owner,event);need(type(hit) is Hit and (hit.owner,hit.nonce,hit.world)==(owner,event,self.registry.world) and all(u(v) for v in (event,owner,hit.session,hit.marker)) and type(hit.tick) is int and 0<=hit.tick<=2**63-1201 and all(v is True for v in (hit.direct,hit.authenticated,hit.loaded,hit.grounded)),'actual native protected harvest hit required');node=self.review.nodes.get(hit.node);need(node is not None and node['realm']==hit.realm and event==event_id(owner,hit.node,hit.marker,hit.tick),'foreign exact regional host hit')
  s=stable(host.snapshot,owner);need(type(s) is Snapshot and s.owner==owner and s.realm==hit.realm and stable(host.verified_native_node_scope,hit,s,node) is True,'native protected resource authority absent')
  with self.tx():
   need(self.matches(s) and self.free(owner,event) and not self.db.execute('SELECT 1 FROM orders WHERE node=? AND phase IN ("PREPARED","STARTED")',(hit.node,)).fetchone() and self.db.execute('SELECT tick FROM meta').fetchone()[0]<=hit.tick,'unresolved/replayed owner or stock/world scope')
   due,holder,session,marker,count,last=self.db.execute('SELECT due,holder,session,marker,hits,last_tick FROM nodes WHERE node=?',(hit.node,)).fetchone();need(hit.tick>=due,'shared regional stock recovering')
   if holder is not None and hit.tick-last>=100:holder=None;count=0
   if holder is not None:need((holder,session,marker)==(owner,hit.session,hit.marker) and hit.tick-last>=HIT_CADENCE,'first native harvest lease/cadence held')
   else:holder,session,marker=owner,hit.session,hit.marker
   count+=1;need(1<=count<=HITS,'invalid hit state');self.db.execute('INSERT INTO strikes VALUES(?)',(event,));self.db.execute('UPDATE meta SET tick=?',(hit.tick,))
   if count<HITS:self.db.execute('UPDATE nodes SET holder=?,session=?,marker=?,hits=?,last_tick=? WHERE node=?',(holder,session,marker,count,hit.tick,hit.node));return None
   p=harvest_projection(self.registry,hit,s,node['resource'],due);self.db.execute('INSERT INTO orders VALUES(?,?,"HARVEST",?,"PREPARED",?,NULL)',(event,owner,hit.node,canon(asdict(p))));return p
 def prepare_craft(self,host,request):
  s=stable(host.snapshot,request.owner);need(stable(host.exact_craft_scope,request,s) is True,'independent native paid craft permission');p=plan(self.registry,request,s)
  with self.tx():need(self.matches(s) and self.free(s.owner,request.nonce) and request.tick>=self.db.execute('SELECT tick FROM meta').fetchone()[0],'replayed/unresolved capture craft, stale time or credits changed');self.db.execute('UPDATE meta SET tick=?',(request.tick,));self.db.execute('INSERT INTO orders VALUES(?,?,"CRAFT",NULL,"PREPARED",?,NULL)',(request.nonce,s.owner,canon(asdict(p))))
  return p
 def start(self,host,event):
  row=self.db.execute('SELECT kind,phase,payload FROM orders WHERE nonce=?',(event,)).fetchone();need(row is not None and row[1]=='PREPARED','one STARTED native stock order only');p=unpack(row[0],row[2]);now=stable(host.saved_world_tick,p);ready=p.hit.tick if type(p) is HarvestPlan else p.request.tick+p.work_ticks;need(type(now) is int and ready<=now<=ready+40 and stable(host.exclusive_started,p) is True and stable(host.snapshot,p.before.owner)==p.before,'exact processing duration and independent actual native inventory/freeze required')
  with self.tx():need(self.db.execute('SELECT kind,phase,payload FROM orders WHERE nonce=?',(event,)).fetchone()==row and self.matches(p.before) and now>=self.db.execute('SELECT tick FROM meta').fetchone()[0],'owner/order/clock changed before STARTED');self.db.execute('UPDATE meta SET tick=?',(now,));self.db.execute('UPDATE orders SET phase="STARTED" WHERE nonce=?',(event,))
  return p
 def cancel_prepared(self,host,event):
  row=self.db.execute('SELECT kind,phase,payload FROM orders WHERE nonce=?',(event,)).fetchone();need(row is not None and row[1]=='PREPARED','only known unstarted order can cancel');p=unpack(row[0],row[2]);need(stable(host.confirmed_no_native_attempt,p) is True,'independent no native attempt required')
  with self.tx():need(self.db.execute('SELECT kind,phase,payload FROM orders WHERE nonce=?',(event,)).fetchone()==row and self.matches(p.before),'order/owner changed before cancellation');self.db.execute('UPDATE orders SET phase="CANCELLED" WHERE nonce=?',(event,))
  return self.owner(p.before.owner)
 def recover(self,host,event):
  row=self.db.execute('SELECT kind,node,phase,payload,file_sha FROM orders WHERE nonce=?',(event,)).fetchone();need(row is not None and row[2] in ('STARTED','COMMITTED'),'no actual STARTED stock order');p=unpack(row[0],row[3]);need(nonce(p)==event and (type(p) is HarvestPlan and self.review.nodes.get(p.hit.node,{}).get("resource")==p.item and harvest_projection(self.registry,p.hit,p.before,p.item,p.prior_due)==p or type(p) is Plan and plan(self.registry,p.request,p.before)==p),'persisted exact order identity changed')
  if row[2]=='COMMITTED':need(hv(row[4]),'missing prior committed native receipt');return self.owner(p.before.owner)
  saved=stable(host.saved_same_file,p);need(type(saved) is Saved and saved.nonce==event and saved.plan_sha==h(row[3]) and saved.after==p.after and hv(saved.native_file_sha) and all(v is True for v in (saved.same_file,saved.independently_verified,saved.durable)) and stable(host.exact_still_frozen,p,saved) is True,'unresolved native stock/credit receipt; retain fence')
  with self.tx():
   need(self.db.execute('SELECT kind,node,phase,payload,file_sha FROM orders WHERE nonce=?',(event,)).fetchone()==row and self.matches(p.before),'owner/order changed before durable settlement');self.db.execute('UPDATE owners SET revision=?,last_nonce=?,credits=? WHERE owner=?',(p.after.revision,event,canon(p.after.credits),p.before.owner));
   if row[0]=='HARVEST':self.db.execute('UPDATE nodes SET due=?,holder=NULL,session=NULL,marker=NULL,hits=0,last_tick=0 WHERE node=?',(p.next_due,row[1]));
   self.db.execute('UPDATE orders SET phase="COMMITTED",file_sha=? WHERE nonce=?',(saved.native_file_sha,event))
  return self.owner(p.before.owner)
