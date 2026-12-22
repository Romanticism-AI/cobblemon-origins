"""Fresh OFF Stage33 gathering XP + issued-tool continuity under shared owner fence.
No old 02c/31db authority, no guessed wear refill or new tool grant.
"""
from dataclasses import dataclass,asdict,replace
from hashlib import sha256
from hmac import digest,compare_digest
from pathlib import Path
from contextlib import contextmanager
import sqlite3,os,json,sys
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from final_gather_profession_progress import Book,Progress,PaidGather,Mark,Wear,GEOMETRY,canon,need,uid,hv,plan,level
from final_gather_xp_wire import native_mark
from final_gather_xp_journal import progress_doc,mark_doc,stable
import workshop_native_cas as workshop
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'runtime'))
from stage33_owner_fence import OwnerFenceJournal,Plan as SharedPlan,Settlement,canonical
SCHEMA='origins/stage33-gather-wear-continuity/1'
WIRE='origins/stage33-native-gather-wear-continuity/1';DOMAIN=(WIRE+'\0').encode('ascii')
STAGE='591330e68676e97ac9180e520cd548e8dcd0670d282e059b9e38258c5c44ed4a'
ISSUER='795be15eb27267a04643477bc9e2ec7cc8a58947a6b1ab7de711dad9311d25d3'
STARTER='2ad20a63f9260dd0392a03e91e9aae5b30f42a73c4d7f4bc279c6dfd540c1b0d'
WORKSHOP='b9c1df9182f192d02b43df32c75c3016b14e4ece3faea0adceb45bd0da442630'
TOOLS={
 'owze_dur':('articuno','frostiron_brace','{components:{"minecraft:custom_data":{stillwing:{tool:1b}},"minecraft:custom_model_data":423210,"minecraft:custom_name":\'"Stillwing Hand Axe"\',"minecraft:unbreakable":{}},count:1,id:"minecraft:wooden_axe"}'),
 'owrh_uses2':('zapdos','stormfern_wrap','{components:{"minecraft:custom_data":{origins_realm_harvest:{realm:2,tier:1,tool:1b}},"minecraft:custom_model_data":423230,"minecraft:custom_name":\'"Stormkeeper Shears"\'},count:1,id:"minecraft:shears"}'),
 'owrh_uses3':('moltres','cistern_fitting','{components:{"minecraft:custom_data":{origins_realm_harvest:{realm:3,tier:1,tool:1b}},"minecraft:custom_model_data":423232,"minecraft:custom_name":\'"Ashford Pick"\'},count:1,id:"minecraft:wooden_pickaxe"}')}
def h(raw):return sha256(raw).hexdigest()
def sh(x):return hv(x) and x!='0'*64
def tool_digest(key):return h(b'origins/iceglass-native-unit/1\n'+TOOLS[key][2].encode())
def part_digest(key,grade):
 name,model,base={'frostiron_brace':('Frostiron Brace',423240,'iron_ingot'),'stormfern_wrap':('Stormfern Wrap',423241,'paper'),'cistern_fitting':('Cistern Fitting',423244,'copper_ingot')}[key]
 text='{components:{"minecraft:custom_data":{origins_craft:{key:"'+key+'",quality:'+str(grade)+'}},"minecraft:custom_model_data":'+str(model)+',"minecraft:custom_name":\'"'+name+' Q'+str(grade)+'"\'},count:1,id:"minecraft:'+base+'"}'
 return h(b'origins/iceglass-native-unit/1\n'+text.encode())
@dataclass(frozen=True)
class Head:
 owner:str;world:str;revision:int;last_event:str|None;xp:Progress;wear:tuple
 def valid(self):
  return uid(self.owner) and uid(self.world) and type(self.revision) is int and 0<=self.revision<=2**63-1 and (self.last_event is None if self.revision==0 else uid(self.last_event)) and type(self.xp) is Progress and self.xp.valid() and (self.xp.owner,self.xp.world)==(self.owner,self.world) and vector(self.wear,self.owner,self.world) and self.xp.revision<=self.revision
 def digest(self):
  need(self.valid(),'valid immutable wear/XP head');return h(b'origins/stage33-gather-wear-head/1\0'+canon(asdict(self)))
def vector(v,owner,world):
 return type(v) is tuple and len(v)<=3 and all(type(x) is Wear and x.valid() and sh(x.issuer_sha) and (x.owner,x.world)==(owner,world) and x.native_unit_sha==tool_digest(x.key) for x in v) and tuple(x.key for x in v)==tuple(sorted(set(x.key for x in v))) and len({x.serial for x in v})==len(v)
@dataclass(frozen=True)
class Service:
 nonce:str;owner:str;world:str;session:str;realm:str;tick:int;kind:str;key:str;selected:int;output_slot:int;serial:str;issuer_sha:str;part:str|None;grade:int;residual:bool;inventory_before:str;inventory_after:str;source:str
@dataclass(frozen=True)
class Transition:
 before:Head;after:Head;gather:Mark|None;service:Service|None
 def nonce(self):return self.after.last_event
 def lane(self):return 'HARVEST' if self.gather else 'TOOL_ISSUE' if self.service.kind=='ISSUE_STARTER' else 'FIELD_USE'
 def tick(self):return self.gather.paid.tick if self.gather else self.service.tick

def gather_plan(book,before,paid):
 need(type(before) is Head and before.valid() and before.revision<2**63-1 and type(paid) is PaidGather and before.wear==paid.wear_before_vector and paid.event!=before.last_event,'gather requires exact latest native issued/service/gather wear head')
 m=plan(book,paid,before.xp);after=replace(before,revision=before.revision+1,last_event=paid.event,xp=m.after,wear=paid.wear_after_vector);need(after.valid(),'invalid current gather state')
 return Transition(before,after,m,None)
def service_plan(before,q):
 need(type(before) is Head and before.valid() and before.revision<2**63-1 and type(q) is Service and all(uid(x) for x in (q.nonce,q.owner,q.world,q.session,q.serial)) and len({q.nonce,q.owner,q.world,q.session,q.serial})==5 and q.nonce!=before.last_event and (q.owner,q.world)==(before.owner,before.world) and type(q.tick) is int and 0<=q.tick<=2**63-41 and type(q.selected) is int and 0<=q.selected<9 and type(q.output_slot) is int and 0<=q.output_slot<41 and type(q.grade) is int and type(q.residual) is bool and sh(q.issuer_sha) and sh(q.inventory_before) and sh(q.inventory_after) and q.inventory_before!=q.inventory_after and q.key in TOOLS and q.realm==TOOLS[q.key][0],'exact current physical wear transition required')
 if q.kind=='ISSUE_STARTER':
  # Existing exact canonical provider issues one starter tool per account.
  # Other tiers/replacements need their own independently reviewed issuer.
  need(not before.wear and q.source==ISSUER and q.output_slot<36 and q.part is None and q.grade==0 and q.residual is False,'duplicate starter issue or unapproved new tool authority')
  afterwear=(Wear(q.key,q.owner,q.world,q.serial,tool_digest(q.key),q.issuer_sha,12),)
 elif q.kind in ('PAID_REPAIR','FIRST_SERVICE'):
  first=q.kind=='FIRST_SERVICE'
  need(q.source==(STARTER if first else WORKSHOP) and q.output_slot==40 and ((first and q.key=='owze_dur' and q.part=='stillwing_repair_kit' and q.grade==0) or (q.part==TOOLS[q.key][1] and 1<=q.grade<=3)) and (not first or not q.residual),'exact canonical paid repair part and offhand required')
  found=[v for v in before.wear if (v.key,v.serial,v.issuer_sha)==(q.key,q.serial,q.issuer_sha)]
  need(len(found)==1,'wrong exact previously issued tool serial')
  old=found[0];uses=old.uses
  if q.key=='owze_dur':
   gain=9 if first else 2+2*q.grade
   need(not q.residual and uses<=12-gain,'Articuno repair overcap');restored=uses+gain
  elif q.key=='owrh_uses2':need(not q.residual and uses<=12-(6+2*q.grade),'wrap repair overcap');restored=uses+6+2*q.grade
  else:
   if q.residual:need(q.grade>=2 and 1<=uses<=2,'no residual fitting eligibility');restored=12
   else:gain=10 if q.grade==1 else 12;need(uses<=12-gain,'fitting repair overcap');restored=uses+gain
  afterwear=tuple(replace(v,uses=restored) if v==old else v for v in before.wear)
 else:raise ValueError('unapproved additional tool or wear mutation source')
 after=replace(before,revision=before.revision+1,last_event=q.nonce,wear=afterwear);need(after.valid(),'invalid service wear head')
 return Transition(before,after,None,q)
def head_doc(d):return Head(d['owner'],d['world'],d['revision'],d['last_event'],progress_doc(d['xp']),tuple(Wear(**v) for v in d['wear']))
def decode(book,raw):
 d=json.loads(raw);b=head_doc(d['before'])
 if d['gather'] is not None:
  m=mark_doc(canon(d['gather']));t=gather_plan(book,b,m.paid)
 else:t=service_plan(b,Service(**d['service']))
 need(canon(asdict(t))==raw,'changed durable exact gathering/wear plan');return t
@dataclass(frozen=True)
class Wire:
 raw:bytes;tag:bytes
def body(t,scope,tick):
 raw=canon(asdict(t));q=t.gather.paid if t.gather else t.service
 need(type(scope) is SharedPlan and scope.valid() and scope.lane==t.lane() and scope.intent==h(raw) and (scope.owner,scope.world,scope.session,scope.nonce)==(q.owner,q.world,q.session,t.nonce()) and type(tick) is int and scope.observed<=t.tick()<=tick<=scope.expires+40,'wrong shared wear/gather intent')
 return dict(schema=WIRE,geometry=GEOMETRY,stage=STAGE,owner=q.owner,world=q.world,deployment=scope.deployment,session=q.session,nonce=t.nonce(),sharedRevision=scope.revision,fencePlanSha=h(canonical(scope.body())),intent=scope.intent,tick=tick,wearRevision=t.after.revision,priorEvent=t.before.last_event or '',wearHeadBefore=t.before.digest(),wearHeadAfter=t.after.digest(),beforeWear=[asdict(v) for v in t.before.wear],afterWear=[asdict(v) for v in t.after.wear],xpBefore=asdict(t.before.xp),xpAfter=asdict(t.after.xp),
             gather=native_mark(t.gather) if t.gather else None,service=asdict(t.service) if t.service else None)
def verify(t,scope,tick,wire,key):
 need(type(wire) is Wire and type(wire.raw) is bytes and len(wire.raw)<=16384 and type(wire.tag) is bytes and len(wire.tag)==32 and compare_digest(wire.tag,digest(key,DOMAIN+wire.raw,'sha256')),'exact authenticated native wear continuity receipt required')
 d=json.loads(wire.raw);need(type(d) is dict and canon(d)==wire.raw,'noncanonical native wear evidence');file=d.pop('nativeFileSha',None)
 need(sh(file) and canon(d)==canon(body(t,scope,tick)),'changed current actual wear/native inventory proof')
 return Settlement(scope,h(wire.raw),file,tick)
class Journal:
 def __init__(self,path,book,shared,gather_key,service_key,*,create=False):
  need(type(book) is Book and type(shared) is OwnerFenceJournal and all(type(k) is bytes and len(k)==32 and any(k) for k in (gather_key,service_key)) and len(set((gather_key,service_key,*shared.keys.values(),shared._coordinator)))==len(shared.keys)+3,'exact final gather source and distinct native receipt keys required')
  self.book=book;self.shared=shared;self._keys={'HARVEST':gather_key,'TOOL_ISSUE':service_key,'FIELD_USE':service_key};p=Path(path).absolute();need(not p.is_symlink(),'no journal symlink')
  if create:fd=os.open(p,os.O_CREAT|os.O_EXCL|os.O_WRONLY,0o600);os.close(fd)
  need(p.is_file() and p.stat().st_nlink==1 and p.stat().st_mode&0o077==0,'private exact gathering ledger required')
  self.db=sqlite3.connect(p.as_uri()+'?mode=rw',uri=True,isolation_level=None,timeout=5)
  try:
   self.db.execute('PRAGMA journal_mode=DELETE');self.db.execute('PRAGMA synchronous=EXTRA')
   if create:
    with self.tx():
     self.db.execute('CREATE TABLE meta(schema TEXT,world TEXT,deployment TEXT,stage TEXT)');self.db.execute('INSERT INTO meta VALUES(?,?,?,?)',(SCHEMA,shared.world,shared.deployment,GEOMETRY))
     self.db.execute('CREATE TABLE owners(owner TEXT PRIMARY KEY,head BLOB NOT NULL)')
     self.db.execute("CREATE TABLE orders(nonce TEXT PRIMARY KEY,owner TEXT NOT NULL,phase TEXT NOT NULL CHECK(phase IN ('PREPARED','STARTED','COMMITTED')),payload BLOB NOT NULL,scope BLOB NOT NULL,raw BLOB,tag BLOB,receipt TEXT UNIQUE,file TEXT UNIQUE,started INTEGER,saved INTEGER)")
     self.db.execute("CREATE UNIQUE INDEX one_pending ON orders(owner) WHERE phase!='COMMITTED'")
     self.db.execute('CREATE TABLE first_service(owner TEXT PRIMARY KEY,nonce TEXT NOT NULL UNIQUE)')
     self.db.execute('CREATE TABLE issued(serial TEXT PRIMARY KEY,owner TEXT NOT NULL,nonce TEXT NOT NULL UNIQUE,issuer TEXT NOT NULL UNIQUE)')
    fd=os.open(p.parent,os.O_RDONLY|os.O_DIRECTORY)
    try:os.fsync(fd)
    finally:os.close(fd)
   need(self.db.execute('SELECT * FROM meta').fetchall()==[(SCHEMA,shared.world,shared.deployment,GEOMETRY)],'foreign or historical gathering wearable ledger')
  except BaseException:self.db.close();raise
 @contextmanager
 def tx(self):
  self.db.execute('BEGIN IMMEDIATE')
  try:yield;self.db.execute('COMMIT')
  except BaseException:self.db.execute('ROLLBACK');raise
 def close(self):self.db.close()
 def current(self,owner):
  row=self.db.execute('SELECT head FROM owners WHERE owner=?',(owner,)).fetchone()
  if not row:return None
  v=head_doc(json.loads(row[0]));need(v.valid() and canon(asdict(v))==row[0],'invalid durable wear/XP head');return v
 def enroll(self,host,owner):
  p=stable(host.progress,owner);v=Head(owner,self.shared.world,0,None,p,())
  need(v.valid() and p.revision==0 and p.last_event is None and p.xp==(0,0,0) and stable(host.current_wear,owner)==() and stable(host.fresh_enrollment_authorized,owner,p) is True,'fresh stage33 profile before legitimate native tool issue only')
  with self.tx():
   need(self.current(owner) is None,'already enrolled');self.db.execute('INSERT INTO owners VALUES(?,?)',(owner,canon(asdict(v))))
 def prepare(self,host,scope,*,service=None):
  before=self.current(scope.owner);need(before is not None and stable(host.progress,scope.owner)==before.xp and stable(host.current_wear,scope.owner)==before.wear,'native wear/XP differs from durable authority')
  if service is None:t=gather_plan(self.book,before,stable(host.paid_final_hit,scope.owner,scope.nonce));need(stable(host.exact_native_gather_source,t) is True,'actual independent shared node/harvest source absent')
  else:t=service_plan(before,service);need(stable(host.exact_native_service_custody,t) is True,'actual independent paid part or starter issuer source absent')
  body(t,scope,t.tick());need((scope.world,scope.deployment)==(self.shared.world,self.shared.deployment),'foreign shared scope')
  with self.tx():
   need(self.current(scope.owner)==before and self.shared.outstanding(scope.owner) is None and not self.db.execute("SELECT 1 FROM orders WHERE nonce=? OR (owner=? AND phase!='COMMITTED')",(scope.nonce,scope.owner)).fetchone(),'old/pending shared wear source')
   if service is not None and service.kind=='ISSUE_STARTER':
    need(self.db.execute('SELECT 1 FROM issued WHERE serial=? OR issuer=?',(service.serial,service.issuer_sha)).fetchone() is None,'tool serial or issuer proof already used')
    self.db.execute('INSERT INTO issued VALUES(?,?,?,?)',(service.serial,scope.owner,scope.nonce,service.issuer_sha))
   if service is not None and service.kind=='FIRST_SERVICE':
    need(self.db.execute('SELECT 1 FROM first_service WHERE owner=?',(scope.owner,)).fetchone() is None,'one exact first service only')
    self.db.execute('INSERT INTO first_service VALUES(?,?)',(scope.owner,scope.nonce))
   self.db.execute("INSERT INTO orders VALUES(?,?,'PREPARED',?,?,NULL,NULL,NULL,NULL,NULL,NULL)",(scope.nonce,scope.owner,canon(asdict(t)),canonical(scope.body())))
  return t
 def _row(self,scope):
  r=self.db.execute('SELECT phase,payload,scope,raw,tag,receipt,file,started,saved FROM orders WHERE nonce=?',(scope.nonce,)).fetchone();need(r is not None and r[2]==canonical(scope.body()),'no exact immutable shared wear order');t=decode(self.book,r[1]);body(t,scope,t.tick())
  if t.service is not None and t.service.kind=='ISSUE_STARTER':
   q=t.service;need(self.db.execute('SELECT owner,nonce,issuer FROM issued WHERE serial=?',(q.serial,)).fetchone()==(scope.owner,scope.nonce,q.issuer_sha),'issued native serial custody missing')
  if t.service is not None and t.service.kind=='FIRST_SERVICE':
   need(self.db.execute('SELECT nonce FROM first_service WHERE owner=?',(scope.owner,)).fetchone()==(scope.nonce,),'exact one-time first service custody missing')
  return r,t
 def start(self,host,scope):
  r,t=self._row(scope);held=self.shared.outstanding(scope.owner);need(r[0]=='PREPARED' and held is not None and held[0]==scope and held[1]=='started' and stable(host.progress,scope.owner)==t.before.xp and stable(host.current_wear,scope.owner)==t.before.wear and stable(host.exact_wear_started,t,scope) is True,'exact shared wear/harvest STARTED absent')
  with self.tx():
   need(self._row(scope)==(r,t) and self.current(scope.owner)==t.before and self.shared.outstanding(scope.owner)==held,'wear owner changed before dispatch');self.db.execute("UPDATE orders SET phase='STARTED',started=? WHERE nonce=?",(held[2],scope.nonce))
  return t
 def durable(self,scope):
  r,t=self._row(scope);need(r[0]=='COMMITTED' and type(r[7]) is int and type(r[8]) is int and r[7]<=r[8]<=min(r[7]+40,scope.expires+40),'no exact committed wear/XP proof')
  s=verify(t,scope,r[8],Wire(r[3],r[4]),self._keys[scope.lane]);need((s.receipt,s.native_file)==r[5:7],'changed durable wear proof');return s
 def recover(self,host,scope):
  r,t=self._row(scope)
  if r[0]=='COMMITTED':return self.durable(scope)
  held=self.shared.outstanding(scope.owner);need(r[0]=='STARTED' and held is not None and held[0]==scope and held[1] in ('started','quarantined') and held[2]==r[7],'shared wear dispatch unresolved')
  tick=stable(host.native_wear_saved_tick,t);need(type(tick) is int and r[7]<=tick<=min(r[7]+40,scope.expires+40),'wrong actual native wear save tick')
  wire=stable(host.native_wear_wire,t);s=verify(t,scope,tick,wire,self._keys[scope.lane])
  need(stable(host.native_wear_same_file_frozen,t,s.native_file) is True and stable(host.progress,scope.owner)==t.after.xp and stable(host.current_wear,scope.owner)==t.after.wear,'native same-file wear/XP readback differs')
  with self.tx():
   need(self._row(scope)==(r,t) and self.current(scope.owner)==t.before and self.shared.outstanding(scope.owner)==held,'wear owner changed before exact commit')
   self.db.execute('UPDATE owners SET head=? WHERE owner=?',(canon(asdict(t.after)),scope.owner));self.db.execute("UPDATE orders SET phase='COMMITTED',raw=?,tag=?,receipt=?,file=?,saved=? WHERE nonce=?",(wire.raw,wire.tag,s.receipt,s.native_file,tick,scope.nonce))
  return s

 def levels(self,owner):
  current=self.current(owner);need(current is not None,'unknown current gathering profile')
  previous=Head(owner,self.shared.world,0,None,Progress(owner,self.shared.world,GEOMETRY,0,None,(0,0,0)),());released=previous
  for raw, in self.db.execute("SELECT scope FROM orders WHERE owner=? AND phase='COMMITTED' ORDER BY rowid",(owner,)):
   d=json.loads(raw);d.pop('schema');d.pop('stage');scope=SharedPlan(**d)
   need(scope.valid() and canonical(scope.body())==raw,'changed exact gathering shared operation')
   r,t=self._row(scope);need(previous==t.before,'changed contiguous wear continuity chain');s=self.durable(scope);previous=t.after
   permit=self.shared.release_permit(scope)
   if permit is None:need(self.shared.outstanding(owner) is not None and self.shared.outstanding(owner)[0]==scope and current==previous,'nonterminal unresolved wear head')
   else:
    need(permit.payload==canonical(dict(plan=scope.body(),phase='SETTLED',tick=s.settled_tick,receipt=s.receipt)),'wrong shared gathering release');released=t.after
  need(previous==current,'durable gathering profile differs from verified events')
  return released.xp.xp,tuple(level(v) for v in released.xp.xp),released.wear
