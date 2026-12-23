"""Corrected Woodland paid Meltwater Salve use with exact future native tick.
No legacy tool alias or stock item credit. Chalk field use remains held until
the corrected issued Ashford Pick custody path is independently bound.
"""
from dataclasses import dataclass,asdict,replace
from pathlib import Path
from zipfile import ZipFile
from io import BytesIO
from hmac import digest,compare_digest
from contextlib import contextmanager
from corrected_owner_fence import CorrectedOwnerFenceJournal,Plan,Settlement,canonical,need,uid,WOODLAND
from corrected_profession_sources import CorrectedSources
from corrected_food_source import Book as FoodBook
import corrected_alchemy_paid as alchemy
import stage33_alchemy_use as pure
from stage33_alchemy_use import Snapshot,Progress,Effect,Wire,effects_sha,inventory_digest,h,sh,stable,Cell
from stage33_alchemy_paid import PINS
import os,sqlite3,json
SCHEMA='origins/corrected-woodland-salve-use/1'
WIRE='origins/corrected-woodland-native-salve-use/1'
DOMAIN=(WIRE+'\0').encode()
GRADES=((1,1),(1,2),(3,2))
class Book:
 def __init__(self,stage,terrain,providers):
  need(stage==WOODLAND,'exact corrected Woodland Salve use only')
  self.sources=CorrectedSources(stage,terrain,providers);self.food=FoodBook(stage,terrain,providers)
  with ZipFile(BytesIO(providers)) as z:self.pure=pure.Book({name:z.read('REVIEW_ONLY/Providers/'+name) for name,_ in PINS.values()})
  self.stage=stage;self.geometry=self.sources.geometry;self.packset=self.sources.packset
  self.identity=h(canonical(dict(schema=SCHEMA,stage=stage,geometry=self.geometry,packset=self.packset,craft=self.sources.identity,food=self.food.identity,site='lower-meltwater-pocket',provider=PINS[1][1],qualities=[1,2],futureDue=True,offhand=True,zeroXp=True)))
@dataclass(frozen=True)
class Request:
 owner:str;world:str;session:str;nonce:str;tick:int;due:int;realm:int;quality:int;site:str;observed_active:int;active_ticks:int;leave_count:int
@dataclass(frozen=True)
class Gate:
 request:Request;custody_sha:str;station_sha:str;profile_sha:str;authenticated:bool;old_writers_off:bool;earned_native_source:bool
@dataclass(frozen=True)
class Transition:
 request:Request;recipe:object;gate:Gate;before:Snapshot;after:Snapshot;duration:int
def project(book,r,b,g):
 need(type(book)is Book and type(r)is Request and type(b)is Snapshot and type(g)is Gate and g.request==r and r.realm==1 and type(r.quality)is int and r.quality in (1,2) and type(r.tick)is int and type(r.due)is int and 0<=r.tick<2**63-1241 and r.tick+6<=r.due<=r.tick+40 and type(r.observed_active)is int and b.progress.last_active<=r.observed_active and type(r.active_ticks)is int and r.active_ticks==r.observed_active+r.due-r.tick and r.active_ticks<=2147482447,'exact observed/future native Salve due and active clock')
 need(b.effects==() and b.progress.chalk_due_world==0 and b.progress.chalk_session is None and b.progress.chalk_leave==0,'corrected Salve field use requires no changing prior native effects; Chalk authority not installed')
 legacy=pure.Request(r.owner,r.world,r.session,r.nonce,r.due,1,r.quality,r.site,r.active_ticks,r.leave_count,None)
 gate=pure.Gate(legacy,g.custody_sha,g.station_sha,g.profile_sha,g.authenticated,g.old_writers_off,g.earned_native_source);t=pure.project(book.pure,legacy,b,gate)
 return Transition(r,t.recipe,g,b,t.after,t.duration)
def payload(t):return canonical(asdict(t))
def intent(book,t):return h(canonical(dict(schema=SCHEMA,source=book.identity,transition=asdict(t))))
def fields(book,t,p,tick):
 r=t.request;need(type(p)is Plan and p.valid() and p.lane=='ALCHEMY_USE' and (p.stage,p.geometry,p.packset)==(book.stage,book.geometry,book.packset) and (p.owner,p.world,p.session,p.nonce)==(r.owner,r.world,r.session,r.nonce) and p.intent==intent(book,t) and p.observed==r.tick and type(tick)is int and tick==r.due<=p.expires,'exact common future native Salve use plan')
 return dict(schema=WIRE,stage=book.stage,geometry=book.geometry,packset=book.packset,correctedSource=book.identity,source=t.recipe.source,owner=r.owner,world=r.world,deployment=p.deployment,session=r.session,nonce=r.nonce,requestTick=r.tick,tick=tick,realm=1,quality=r.quality,site=r.site,observedActive=r.observed_active,activeTicks=r.active_ticks,leaveCount=r.leave_count,revision=t.after.revision,priorNonce=t.before.last_nonce or '',selected=t.before.selected,slot=40,sharedRevision=p.revision,fencePlanSha=h(canonical(p.body())),intent=p.intent,gateSha=h(canonical(asdict(t.gate))),beforeSha=inventory_digest(t.before.cells),afterSha=inventory_digest(t.after.cells),beforeProgress=asdict(t.before.progress),afterProgress=asdict(t.after.progress),duration=t.duration,effectsBefore=effects_sha(t.before.effects),effectsAfter=effects_sha(t.after.effects))
def verify(book,t,p,tick,wire,key):
 need(type(wire)is Wire and type(wire.raw)is bytes and 1<=len(wire.raw)<=8192 and type(wire.tag)is bytes and len(wire.tag)==32 and compare_digest(wire.tag,digest(key,DOMAIN+wire.raw,'sha256')),'exact independent native same-file Salve proof')
 d=json.loads(wire.raw);need(type(d)is dict and canonical(d)==wire.raw,'noncanonical Salve proof');file=d.pop('nativeFileSha',None);need(sh(file) and d==json.loads(canonical(fields(book,t,p,tick))), 'wrong exact native Salve debit/effect/clock');return Settlement(p,h(wire.raw),file,tick)
def snapshot(d):return Snapshot(**{**d,'cells':tuple(None if c is None else Cell(**c) for c in d['cells']),'progress':Progress(**d['progress']),'effects':tuple(Effect(**e) for e in d['effects'])})
def decode(book,raw):
 d=json.loads(raw);r=Request(**d['request']);g=Gate(**{**d['gate'],'request':r});t=project(book,r,snapshot(d['before']),g);need(payload(t)==raw,'changed immutable native Salve order');return t
@dataclass(frozen=True)
class Credit:
 units:tuple;evidence_sha:str
 def count(self,realm,quality):return self.units[GRADES.index((realm,quality))]
class OutputCredit:
 def __init__(self,craft,use):
  need(type(craft)is alchemy.CorrectedAlchemyJournal and type(use)is Journal and craft.shared is use.shared and craft.book.identity==use.book.sources.identity and craft.food_credit is not None and craft.material_budget is not None and use.key!=craft.key,'exact independently paid produced Salve source')
  b=craft.material_budget;f=craft.food_credit
  need(use.key not in (craft.key,f.cook.key,f.food.key,f.food.hit_key,f.food.marker_journal.key,f.food.marker_journal.native,b.h.issue.key,b.h.native_key,b.h.hit_key,b.p.key,b.r.craft_key,b.r.repair_key,b.w._key),'independent Salve native receipt key cannot alias earned source keys')
  self.craft,self.use,self.shared=craft,use,use.shared
 def calculate(self,owner):
  def outer():return self.shared.db.execute("SELECT nonce,revision,lane FROM owner_operation WHERE owner=? AND lane IN ('ALCHEMY','ALCHEMY_USE') AND state='settled' ORDER BY revision",(owner,)).fetchall()
  edges=outer()
  if self.craft.current(owner) is not None:self.craft.level(owner)
  sources={}
  for j,lane in ((self.craft,'ALCHEMY'),(self.use,'ALCHEMY_USE')):
   for raw, in j.db.execute("SELECT scope FROM orders WHERE owner=? AND phase='COMMITTED'",(owner,)):
    d=json.loads(raw);d.pop('schema');p=Plan(**d);need(p.valid() and p.owner==owner and p.lane==lane and canonical(p.body())==raw and p.nonce not in sources,'exact immutable produced Salve plan')
    value=j.durable(p);permit=self.shared.release_permit(p)
    if permit is None:
     held=self.shared.outstanding(owner);need(held is not None and held[0]==p and held[1] in ('started','quarantined'),'unreleased Salve source outside exact native owner fence');continue
    need(permit.payload==canonical(dict(plan=p.body(),phase='SETTLED',tick=value.settled_tick,receipt=value.receipt)),'wrong exact released Salve source')
    sources[p.nonce]=(p,value,j.row(p)[1])
  need(len(edges)==len(sources),'missing exact produced Salve source')
  units=[0]*3;trace=[]
  def evidence():return h(canonical(dict(schema='origins/corrected-produced-salve-credit/1',source=self.use.book.identity,world=self.shared.world,deployment=self.shared.deployment,owner=owner,grades=GRADES,units=units,trace=trace)))
  for nonce,revision,lane in edges:
   need(nonce in sources,'missing exact common produced Salve order');p,value,t=sources[nonce];need(p.revision==revision and p.lane==lane,'changed produced Salve chronology')
   grade=(t.recipe.realm,t.recipe.quality);need(grade in GRADES,'foreign alchemical product')
   if lane=='ALCHEMY':
    need(t.after.cells[t.slot]==Cell(t.recipe.output,1,None,None),'native Alchemy output not exact');delta=1
   else:
    need(t.gate.custody_sha==evidence() and grade[0]==1 and t.before.cells[40]==Cell(t.recipe.output,1,None,None) and t.after.cells[40] is None,'native Salve use not exact prior paid product');delta=-1
   i=GRADES.index(grade);units[i]+=delta;need(units[i]>=0,'produced Salve spent twice');trace.append((nonce,revision,value.receipt,lane,*grade,delta))
  need(edges==outer(),'changed paid Salve source during replay');return Credit(tuple(units),evidence())
 def require(self,t):
  c=self.calculate(t.request.owner);need(c.count(1,t.recipe.quality)>0 and c.evidence_sha==t.gate.custody_sha,'insufficient or stale independently paid Salve output');return c
class Journal:
 def __init__(self,path,book,shared,key,craft,*,create=False):
  need(type(book)is Book and type(shared)is CorrectedOwnerFenceJournal and (book.stage,book.geometry,book.packset)==(shared.stage,shared.geometry,shared.packset) and type(key)is bytes and len(key)==32 and any(key) and key not in (*shared.keys.values(),shared._coordinator),'exact independent corrected Salve native key')
  self.book=book;self.shared=shared;self.key=key;self.credit=OutputCredit(craft,self);p=Path(path).absolute();need(not p.is_symlink(),'no Salve journal symlink')
  if create:fd=os.open(p,os.O_CREAT|os.O_EXCL|os.O_WRONLY,0o600);os.close(fd)
  need(p.is_file() and p.stat().st_nlink==1 and p.stat().st_mode&0o077==0,'private exact Salve journal');self.db=sqlite3.connect(p.as_uri()+'?mode=rw',uri=True,isolation_level=None,timeout=5)
  try:
   self.db.execute('PRAGMA journal_mode=DELETE');self.db.execute('PRAGMA synchronous=EXTRA')
   if create:
    with self.tx():
     self.db.execute('CREATE TABLE meta(schema,world,deployment,stage,geometry,packset,source)');self.db.execute('INSERT INTO meta VALUES(?,?,?,?,?,?,?)',(SCHEMA,shared.world,shared.deployment,book.stage,book.geometry,book.packset,book.identity))
     self.db.execute('CREATE TABLE owners(owner PRIMARY KEY,revision,nonce,progress)')
     self.db.execute("CREATE TABLE orders(nonce PRIMARY KEY,owner,phase CHECK(phase IN ('PREPARED','STARTED','COMMITTED')),payload,scope,started,saved,raw,tag,file UNIQUE,receipt UNIQUE)");self.db.execute("CREATE UNIQUE INDEX pending_owner ON orders(owner) WHERE phase!='COMMITTED'")
    fd=os.open(p.parent,os.O_DIRECTORY);os.fsync(fd);os.close(fd)
   need(self.db.execute('SELECT * FROM meta').fetchall()==[(SCHEMA,shared.world,shared.deployment,book.stage,book.geometry,book.packset,book.identity)],'foreign historical Salve use journal')
  except BaseException:self.db.close();raise
 @contextmanager
 def tx(self):
  self.db.execute('BEGIN IMMEDIATE')
  try:yield;self.db.execute('COMMIT')
  except BaseException:self.db.execute('ROLLBACK');raise
 def close(self):self.db.close()
 def current(self,owner):
  r=self.db.execute('SELECT revision,nonce,progress FROM owners WHERE owner=?',(owner,)).fetchone()
  if r is None:return None
  p=Progress(**json.loads(r[2]));need(p.valid() and canonical(asdict(p))==r[2],'damaged Salve progress');return r[0],r[1],p
 def enroll(self,host,owner):
  b=stable(host.salve_snapshot,owner);need(type(b)is Snapshot and (b.owner,b.world,b.revision,b.last_nonce,b.progress)==(owner,self.shared.world,0,None,Progress()) and stable(host.exact_fresh_salve_enrollment,owner,b,self.book.identity) is True,'exact fresh native Salve account')
  with self.tx():need(self.current(owner) is None,'duplicate Salve enrollment');self.db.execute('INSERT INTO owners VALUES(?,0,NULL,?)',(owner,canonical(asdict(Progress()))))
 def prepare(self,host,r,p,g):
  t=project(self.book,r,stable(host.salve_snapshot,r.owner),g);fields(self.book,t,p,r.due);self.credit.require(t)
  need(p.deployment==self.shared.deployment and stable(host.exact_native_salve_gate,t,self.book.identity) is True,'independently verified actual native Salve field gate')
  with self.tx():
   need(self.current(r.owner)==(t.before.revision,t.before.last_nonce,t.before.progress) and self.shared.outstanding(r.owner) is None and self.db.execute("SELECT 1 FROM orders WHERE nonce=? OR (owner=? AND phase!='COMMITTED')",(r.nonce,r.owner)).fetchone() is None,'another native Salve order')
   self.db.execute("INSERT INTO orders VALUES(?,?,'PREPARED',?,?,NULL,NULL,NULL,NULL,NULL,NULL)",(r.nonce,r.owner,payload(t),canonical(p.body())))
  return t
 def row(self,p):
  r=self.db.execute('SELECT phase,payload,scope,started,saved,raw,tag,file,receipt FROM orders WHERE nonce=?',(p.nonce,)).fetchone();need(r is not None and r[2]==canonical(p.body()),'missing immutable Salve order');t=decode(self.book,r[1]);fields(self.book,t,p,t.request.due);return r,t
 def start(self,host,p):
  r,t=self.row(p);held=self.shared.outstanding(p.owner);self.credit.require(t)
  need(r[0]=='PREPARED' and held is not None and held[:2]==(p,'started') and held[2]<t.request.due and stable(host.salve_snapshot,p.owner)==t.before and stable(host.exact_native_salve_gate,t,self.book.identity) is True and stable(host.exact_salve_frozen,t,p) is True,'exact shared STARTED before fixed future Salve use')
  with self.tx():
   need(self.row(p)==(r,t) and self.current(p.owner)==(t.before.revision,t.before.last_nonce,t.before.progress) and self.shared.outstanding(p.owner)==held,'changed native Salve source');self.db.execute("UPDATE orders SET phase='STARTED',started=? WHERE nonce=?",(held[2],p.nonce))
  return t
 def durable(self,p):
  r,t=self.row(p);need(r[0]=='COMMITTED' and type(r[3])is int and r[3]<t.request.due and r[4]==t.request.due,'missing exact future native Salve payment');v=verify(self.book,t,p,r[4],Wire(r[5],r[6]),self.key);need((v.native_file,v.receipt)==r[7:9],'changed durable Salve receipt');return v
 def recover(self,host,p):
  r,t=self.row(p)
  if r[0]=='COMMITTED':return self.durable(p)
  held=self.shared.outstanding(p.owner);self.credit.require(t);need(r[0]=='STARTED' and held is not None and held[0]==p and held[1] in ('started','quarantined') and held[2]==r[3],'missing exact native Salve dispatch')
  tick=stable(host.native_salve_tick,t);wire=stable(host.native_salve_wire,t);v=verify(self.book,t,p,tick,wire,self.key)
  need(stable(host.salve_snapshot,p.owner)==t.after and stable(host.exact_salve_same_file,t,p,v.native_file) is True,'actual native Salve inventory/effects not saved')
  with self.tx():
   need(self.row(p)==(r,t) and self.current(p.owner)==(t.before.revision,t.before.last_nonce,t.before.progress) and self.shared.outstanding(p.owner)==held,'changed native Salve head');self.db.execute('UPDATE owners SET revision=?,nonce=?,progress=? WHERE owner=?',(t.after.revision,p.nonce,canonical(asdict(t.after.progress)),p.owner));self.db.execute("UPDATE orders SET phase='COMMITTED',saved=?,raw=?,tag=?,file=?,receipt=? WHERE nonce=?",(tick,wire.raw,wire.tag,v.native_file,v.receipt,p.nonce))
  return v
 def released(self,owner):
  head=self.current(owner);need(head is not None,'unknown native Salve owner');self.credit.calculate(owner);prior=released=Progress();rev=0;nonce=None;seen=set()
  for raw, in self.db.execute("SELECT scope FROM orders WHERE owner=? AND phase='COMMITTED' ORDER BY rowid",(owner,)):
   d=json.loads(raw);d.pop('schema');p=Plan(**d);_,t=self.row(p);value=self.durable(p)
   need((t.before.revision,t.before.last_nonce,t.before.progress)==(rev,nonce,prior),'changed exact Salve use history');rev=t.after.revision;nonce=p.nonce;prior=t.after.progress;permit=self.shared.release_permit(p)
   if permit is None:need(self.shared.outstanding(owner) is not None and self.shared.outstanding(owner)[0]==p and rev==head[0],'unreleased Salve outside native owner fence')
   else:need(permit.payload==canonical(dict(plan=p.body(),phase='SETTLED',tick=value.settled_tick,receipt=value.receipt)),'wrong common Salve release');released=prior;seen.add(nonce)
  need((rev,nonce,prior)==head and seen=={n for n, in self.shared.db.execute("SELECT nonce FROM owner_operation WHERE owner=? AND lane='ALCHEMY_USE' AND state='settled'",(owner,))},'missing exact released Salve native receipt');return released
