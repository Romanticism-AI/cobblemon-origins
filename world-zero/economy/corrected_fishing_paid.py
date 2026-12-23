"""OFF corrected Woodland Fishing progression for exact Lower Meltwater F005 native spawn.
A rod, particles, reel/discard alone, or unmounted legacy host never earns XP.
The 8 XP award is a new review candidate, not historical design authority.
"""
from dataclasses import dataclass,asdict,replace
from pathlib import Path
from contextlib import contextmanager
from hmac import digest,compare_digest
from hashlib import sha256
from bisect import bisect_right
import json,sqlite3,os,sys
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'runtime'))
from corrected_owner_fence import CorrectedOwnerFenceJournal as OwnerFenceJournal,Plan,Settlement,canonical,uid,WOODLAND as STAGE,GEOMETRY as SCOPES,PACKSET
from stage33_cook_paid import h,sh
from corrected_fishing_source import Book
GEOMETRY=SCOPES[STAGE]
from final_gather_node_coordinator import Cell,inventory_digest,need
from final_gather_xp_journal import stable
from final_gather_profession_progress import CURVE
CATALOG='4c547803542a6755e661988d5627c7a778b4af85e32e0339c338b653432484b2'
PHYSICAL='d4ea8f5e7a7a29fe83082c081128861c05a25300dd643fb6bc82984abd1d9c58'
SCHEMA='origins/corrected-woodland-fishing-paid/1';WIRE='origins/corrected-woodland-native-fishing-xp/1';READY='origins/corrected-woodland-native-fishing-ready/1';SPAWN='origins/corrected-woodland-native-fishing-spawn/1';ENTITY='origins/corrected-woodland-native-fishing-entity-save/1';EMPTY='origins/corrected-woodland-native-fishing-known-empty/1'
SITE='lower-meltwater-pocket';ROOT='F005';SPECIES='cobblemon:psyduck';AWARD=8;COOLDOWN=600
@dataclass(frozen=True)
class Wire:
 raw:bytes;tag:bytes
def signed_fields(schema,fields,key,wire):
 need(type(wire) is Wire and type(wire.raw) is bytes and 1<=len(wire.raw)<=16384 and type(wire.tag) is bytes and len(wire.tag)==32 and compare_digest(wire.tag,digest(key,(schema+'\0').encode()+wire.raw,'sha256')) and canonical(fields)==wire.raw,'wrong independent actual native Fishing proof')
 return h(wire.raw)
@dataclass(frozen=True)
class Progress:
 xp:int=0;landings:int=0
 def valid(self):return type(self.xp) is int and type(self.landings) is int and 0<=self.landings<=2**63-1 and self.xp==min(CURVE[-1],AWARD*self.landings)
@dataclass(frozen=True)
class Snapshot:
 owner:str;world:str;session:str;revision:int;last_nonce:str|None;selected:int;cells:tuple;progress:Progress
@dataclass(frozen=True)
class Ready:
 owner:str;world:str;deployment:str;session:str;nonce:str;bobber:str;world_tick:int;callback_tick:int;rod_digest:str;lease_sha:str;cue_sha:str
 def fields(self):return dict(schema=READY,stage=STAGE,geometry=GEOMETRY,packset=PACKSET,site=SITE,source=PHYSICAL,root=ROOT,**asdict(self))
 def valid(self):
  return all(uid(x) for x in (self.owner,self.world,self.deployment,self.session,self.nonce,self.bobber)) and len({self.owner,self.world,self.deployment,self.session,self.nonce,self.bobber})==6 and type(self.world_tick) is int and 0<=self.world_tick<=2**63-681 and type(self.callback_tick) is int and 0<=self.callback_tick<=2147483647 and all(sh(x) for x in (self.rod_digest,self.lease_sha,self.cue_sha))
@dataclass(frozen=True)
class Order:
 ready:Ready;before:Snapshot;ready_sha:str
@dataclass(frozen=True)
class Spawn:
 owner:str;world:str;deployment:str;session:str;nonce:str;bobber:str;ready_sha:str;lease_sha:str;entity:str;pokemon:str;world_tick:int;callback_tick:int;ordinary_discard:bool;native_inserted:bool
 def fields(self):return dict(schema=SPAWN,stage=STAGE,geometry=GEOMETRY,site=SITE,source=PHYSICAL,root=ROOT,species=SPECIES,form='standard',level=3,mode='FISHING_WILD_REVIEW_NO_CAPTURE',**asdict(self))
@dataclass(frozen=True)
class EntitySave:
 owner:str;world:str;deployment:str;session:str;nonce:str;bobber:str;entity:str;pokemon:str;spawn_sha:str;flush_tick:int;entity_file_sha:str;entity_nbt_sha:str;presence_verified:bool
 def fields(self):return dict(schema=ENTITY,stage=STAGE,geometry=GEOMETRY,site=SITE,source=PHYSICAL,species=SPECIES,form='standard',level=3,**asdict(self))
@dataclass(frozen=True)
class Empty:
 owner:str;world:str;deployment:str;session:str;nonce:str;bobber:str;ready_sha:str;lease_sha:str;world_tick:int;callback_tick:int;original_discard:bool;durable_empty_site:bool;definitely_no_live_specimen:bool;terminal_sha:str
 def fields(self):return dict(schema=EMPTY,stage=STAGE,geometry=GEOMETRY,site=SITE,source=PHYSICAL,**asdict(self))
@dataclass(frozen=True)
class Outcome:
 order:Order;spawn:Spawn|None;saved:EntitySave|None;empty:Empty|None;spawn_sha:str|None;entity_proof_sha:str|None;empty_sha:str|None;after:Snapshot;award:int
def order(book,r,b,wire,key):
 need(type(book) is Book and book.source==PHYSICAL and type(r) is Ready and r.valid() and type(b) is Snapshot and (r.owner,r.world,r.session)==(b.owner,b.world,b.session) and type(b.revision) is int and 0<=b.revision<2**63-1 and (b.last_nonce is None if b.revision==0 else uid(b.last_nonce)) and b.last_nonce!=r.nonce and type(b.selected) is int and 0<=b.selected<9 and type(b.progress) is Progress and b.progress.valid(),'exact current native ready Fishing owner scope')
 inventory_digest(b.cells);rod=b.cells[b.selected];need(type(rod) is Cell and rod.digest==r.rod_digest and rod.count==1 and rod.key is None and rod.grade is None,'actual same selected native rod inventory required')
 return Order(r,b,signed_fields(READY,r.fields(),key,wire))
def exact_identity(v,r):return (v.owner,v.world,v.deployment,v.session,v.nonce,v.bobber)==(r.owner,r.world,r.deployment,r.session,r.nonce,r.bobber)
def successful(o,sp,sw,es,ew,spawn_key,entity_key):
 r=o.ready;need(type(sp) is Spawn and exact_identity(sp,r) and sp.ready_sha==o.ready_sha and sp.lease_sha==r.lease_sha and all(uid(x) for x in (sp.entity,sp.pokemon)) and len({r.owner,r.world,r.deployment,r.session,r.nonce,r.bobber,sp.entity,sp.pokemon})==8 and type(sp.world_tick) is int and r.world_tick<=sp.world_tick<=r.world_tick+40 and type(sp.callback_tick) is int and r.callback_tick<=sp.callback_tick<=r.callback_tick+40 and sp.world_tick-r.world_tick==sp.callback_tick-r.callback_tick and sp.ordinary_discard is True and sp.native_inserted is True,'exact original actual native specimen insertion required')
 sp_sha=signed_fields(SPAWN,sp.fields(),spawn_key,sw)
 need(type(es) is EntitySave and exact_identity(es,r) and (es.entity,es.pokemon,es.spawn_sha)==(sp.entity,sp.pokemon,sp_sha) and type(es.flush_tick) is int and sp.world_tick<=es.flush_tick<=r.world_tick+80 and sh(es.entity_file_sha) and sh(es.entity_nbt_sha) and es.presence_verified is True,'exact same entity flush and native saved Pokémon identity required')
 ep=signed_fields(ENTITY,es.fields(),entity_key,ew)
 before=o.before.progress;need(before.landings<2**63-1,'Fishing progression count cap');n=Progress(min(CURVE[-1],before.xp+AWARD),before.landings+1);after=replace(o.before,revision=o.before.revision+1,last_nonce=r.nonce,progress=n)
 return Outcome(o,sp,es,None,sp_sha,ep,None,after,n.xp-before.xp)
def known_empty(o,e,wire,key):
 r=o.ready;need(type(e) is Empty and exact_identity(e,r) and e.ready_sha==o.ready_sha and e.lease_sha==r.lease_sha and type(e.world_tick) is int and r.world_tick<=e.world_tick<=r.world_tick+40 and type(e.callback_tick) is int and r.callback_tick<=e.callback_tick<=r.callback_tick+40 and e.world_tick-r.world_tick==e.callback_tick-r.callback_tick and e.original_discard is True and e.durable_empty_site is True and e.definitely_no_live_specimen is True and sh(e.terminal_sha),'no exact known-empty native terminal; quarantine unresolved original')
 ep=signed_fields(EMPTY,e.fields(),key,wire);after=replace(o.before,revision=o.before.revision+1,last_nonce=r.nonce)
 return Outcome(o,None,None,e,None,None,ep,after,0)
def scope(o,s,tick):
 r=o.ready;need(type(s) is Plan and s.valid() and s.lane=='FISHING' and (s.stage,s.geometry,s.packset)==(STAGE,GEOMETRY,PACKSET) and s.intent==h(canonical(asdict(o))) and (s.owner,s.world,s.deployment,s.session,s.nonce)==(r.owner,r.world,r.deployment,r.session,r.nonce) and s.observed<=r.world_tick<=tick<=min(r.world_tick+80,s.expires+40),'exact same shared FISHING opportunity')
def fields(t,s,tick):
 o=t.order;r=o.ready;scope(o,s,tick)
 need(t.saved is None or t.saved.flush_tick<=tick,'Fishing XP cannot precede actual native entity save')
 return dict(schema=WIRE,stage=STAGE,geometry=GEOMETRY,packset=PACKSET,source=PHYSICAL,site=SITE,root=ROOT,owner=r.owner,world=r.world,deployment=r.deployment,session=r.session,nonce=r.nonce,bobber=r.bobber,readySha=o.ready_sha,leaseSha=r.lease_sha,rodDigest=r.rod_digest,sharedRevision=s.revision,fencePlanSha=h(canonical(s.body())),intent=s.intent,tick=tick,readyWorldTick=r.world_tick,readyCallbackTick=r.callback_tick,revision=t.after.revision,priorNonce=o.before.last_nonce or '',selected=o.before.selected,inventorySha=inventory_digest(o.before.cells),beforeProgress=asdict(o.before.progress),afterProgress=asdict(t.after.progress),award=t.award,outcome='SPAWNED' if t.spawn else 'KNOWN_EMPTY',entity=t.spawn.entity if t.spawn else '',pokemon=t.spawn.pokemon if t.spawn else '',spawnSha=t.spawn_sha or '',entityProofSha=t.entity_proof_sha or '',entityFileSha=t.saved.entity_file_sha if t.saved else '',emptySha=t.empty_sha or '')
def verify(t,s,tick,wire,key):
 need(type(wire) is Wire and type(wire.raw) is bytes and 1<=len(wire.raw)<=16384 and type(wire.tag) is bytes and len(wire.tag)==32 and compare_digest(wire.tag,digest(key,(WIRE+'\0').encode()+wire.raw,'sha256')),'exact same-file native Fishing XP wire required')
 d=json.loads(wire.raw);need(type(d) is dict and canonical(d)==wire.raw,'noncanonical native Fishing XP proof');file=d.pop('nativeFileSha',None);need(sh(file) and canonical(d)==canonical(fields(t,s,tick)),'wrong same-file untouched inventory or earned fishing XP');return Settlement(s,h(wire.raw),file,tick)
def snapshot(d):return Snapshot(**{**d,'cells':tuple(None if c is None else Cell(**c) for c in d['cells']),'progress':Progress(**d['progress'])})
def wire_doc(w):return dict(raw=w.raw.decode('ascii'),tag=w.tag.hex())
def wire_parse(d):return Wire(d['raw'].encode('ascii'),bytes.fromhex(d['tag']))
class Journal:
 def __init__(self,path,book,shared,ready_key,spawn_key,entity_key,empty_key,xp_key,*,create=False):
  keys=(ready_key,spawn_key,entity_key,empty_key,xp_key)
  need(type(book) is Book and book.source==PHYSICAL and type(shared) is OwnerFenceJournal and (shared.stage,shared.geometry,shared.packset)==(STAGE,GEOMETRY,PACKSET) and all(type(k) is bytes and len(k)==32 and any(k) for k in keys) and len(set((*keys,*shared.keys.values(),shared._coordinator)))==len(shared.keys)+6,'distinct exact five native Fishing authorities')
  self.book=book;self.shared=shared;self.keys=keys;p=Path(path).absolute();need(not p.is_symlink(),'no native Fishing journal symlink')
  if create:fd=os.open(p,os.O_CREAT|os.O_EXCL|os.O_WRONLY,0o600);os.close(fd)
  need(p.is_file() and p.stat().st_nlink==1 and p.stat().st_mode&0o077==0,'private native Fishing ledger');self.db=sqlite3.connect(p.as_uri()+'?mode=rw',uri=True,isolation_level=None,timeout=5)
  try:
   self.db.execute('PRAGMA journal_mode=DELETE');self.db.execute('PRAGMA synchronous=EXTRA')
   if create:
    with self.tx():
     self.db.execute('CREATE TABLE meta(schema TEXT,world TEXT,deployment TEXT,stage TEXT,geometry TEXT,packset TEXT,source TEXT,next_due INTEGER)');self.db.execute('INSERT INTO meta VALUES(?,?,?,?,?,?,?,0)',(SCHEMA,shared.world,shared.deployment,STAGE,GEOMETRY,PACKSET,PHYSICAL));self.db.execute('CREATE TABLE owners(owner TEXT PRIMARY KEY,revision INTEGER,nonce TEXT,progress BLOB)')
     self.db.execute("CREATE TABLE orders(nonce TEXT PRIMARY KEY,owner TEXT,phase TEXT CHECK(phase IN ('PREPARED','STARTED','OUTCOME','COMMITTED','EXPIRED')),bobber TEXT UNIQUE NOT NULL,payload BLOB,ready_wire BLOB,scope BLOB,started INTEGER,outcome BLOB,spawn_w BLOB,entity_w BLOB,empty_w BLOB,entity TEXT UNIQUE,pokemon TEXT UNIQUE,saved INTEGER,raw BLOB,tag BLOB,file TEXT UNIQUE,receipt TEXT UNIQUE)")
     self.db.execute("CREATE UNIQUE INDEX pending_owner ON orders(owner) WHERE phase NOT IN ('COMMITTED','EXPIRED')")
     self.db.execute("CREATE UNIQUE INDEX pending_site ON orders((1)) WHERE phase NOT IN ('COMMITTED','EXPIRED')")
     self.db.execute("CREATE TABLE identities(id TEXT PRIMARY KEY,kind TEXT,nonce TEXT)")
     self.db.execute("CREATE TABLE refs(id TEXT PRIMARY KEY,kind TEXT,owner TEXT)")
    fd=os.open(p.parent,os.O_RDONLY|os.O_DIRECTORY)
    try:os.fsync(fd)
    finally:os.close(fd)
   need(self.db.execute('SELECT schema,world,deployment,stage,geometry,packset,source FROM meta').fetchall()==[(SCHEMA,shared.world,shared.deployment,STAGE,GEOMETRY,PACKSET,PHYSICAL)],'foreign or historical Fishing journal')
  except BaseException:self.db.close();raise
 @contextmanager
 def tx(self):
  self.db.execute('BEGIN IMMEDIATE')
  try:yield;self.db.execute('COMMIT')
  except BaseException:self.db.execute('ROLLBACK');raise
 def close(self):self.db.close()
 def next_due(self):
  v=self.db.execute('SELECT next_due FROM meta').fetchall();need(len(v)==1 and type(v[0][0])is int and 0<=v[0][0] <=2**63-1,'exact durable Fishing site cadence')
  # Reconstruct from prior durable native receipts, not a mutable side balance.
  expected=0
  for raw, in self.db.execute("SELECT scope FROM orders WHERE phase='COMMITTED' ORDER BY rowid"):
   d=json.loads(raw);d.pop('schema');p=Plan(**d);r,o,t=self.row(p);v0=self.durable(p)
   need(o.ready.world_tick>=expected and v0.settled_tick<=2**63-601,'exact committed fishing site cadence')
   expected=v0.settled_tick+COOLDOWN
  need(v[0][0]==expected,'changed Fishing site due clock');return expected
 def site_released(self):
  for raw, in self.db.execute("SELECT scope FROM orders WHERE phase='COMMITTED' ORDER BY rowid"):
   d=json.loads(raw);d.pop('schema');p=Plan(**d);v=self.durable(p);permit=self.shared.release_permit(p)
   need(permit is not None and permit.payload==canonical(dict(plan=p.body(),phase='SETTLED',tick=v.settled_tick,receipt=v.receipt)),'prior native Fishing payment is not independently released')
  return True
 def _refs(self,r):
  for k,v,owner in (('WORLD',r.world,''),('DEPLOYMENT',r.deployment,''),('OWNER',r.owner,r.owner),('SESSION',r.session,r.owner)):
   need(self.db.execute('SELECT 1 FROM identities WHERE id=?',(v,)).fetchone() is None,'native Fishing identity aliases a scope reference')
   seen=self.db.execute('SELECT kind,owner FROM refs WHERE id=?',(v,)).fetchone()
   if seen is None:self.db.execute('INSERT INTO refs VALUES(?,?,?)',(v,k,owner))
   else:need(seen==(k,owner),'native Fishing reference reused across identities')
 def _burn(self,v,kind,nonce):
  need(self.db.execute('SELECT 1 FROM refs WHERE id=?',(v,)).fetchone() is None and self.db.execute('SELECT 1 FROM identities WHERE id=?',(v,)).fetchone() is None,'fresh exact native Fishing identity required')
  self.db.execute('INSERT INTO identities VALUES(?,?,?)',(v,kind,nonce))
 def _retained(self,o,t=None):
  r=o.ready
  for k,v,owner in (('WORLD',r.world,''),('DEPLOYMENT',r.deployment,''),('OWNER',r.owner,r.owner),('SESSION',r.session,r.owner)):
   need(self.db.execute('SELECT kind,owner FROM refs WHERE id=?',(v,)).fetchone()==(k,owner),'changed exact immutable Fishing reference')
  for v,k in [(r.nonce,'NONCE'),(r.bobber,'BOBBER')]+([] if t is None or t.spawn is None else [(t.spawn.entity,'ENTITY'),(t.spawn.pokemon,'POKEMON')]):
   need(self.db.execute('SELECT kind,nonce FROM identities WHERE id=?',(v,)).fetchone()==(k,r.nonce),'lost exact immutable native Fishing identity burn')
 def current(self,owner):
  r=self.db.execute('SELECT revision,nonce,progress FROM owners WHERE owner=?',(owner,)).fetchone()
  if r is None:return None
  p=Progress(**json.loads(r[2]));need(p.valid() and canonical(asdict(p))==r[2],'changed durable Fishing progress');return r[0],r[1],p
 def enroll(self,host,owner):
  b=stable(host.snapshot,owner);need(type(b) is Snapshot and (b.owner,b.world,b.revision,b.last_nonce,b.progress)==(owner,self.shared.world,0,None,Progress()) and stable(host.fresh_enrollment_authorized,owner,b) is True,'exact fresh Fishing profile')
  with self.tx():need(self.current(owner) is None,'duplicate Fishing account');self.db.execute('INSERT INTO owners VALUES(?,0,NULL,?)',(owner,canonical(asdict(Progress()))))
 def prepare(self,host,r,s,ready_wire):
  o=order(self.book,r,stable(host.snapshot,r.owner),ready_wire,self.keys[0]);scope(o,s,r.world_tick);need((s.world,s.deployment)==(self.shared.world,self.shared.deployment) and stable(host.exact_ready_and_reserved_site,o) is True,'actual fresh independently held original fishing READY and site stock required')
  with self.tx():
   need(self.current(r.owner)==(o.before.revision,o.before.last_nonce,o.before.progress) and self.shared.outstanding(r.owner) is None and self.db.execute("SELECT 1 FROM orders WHERE nonce=? OR bobber=? OR phase NOT IN ('COMMITTED','EXPIRED')",(r.nonce,r.bobber)).fetchone() is None and r.world_tick>=self.next_due() and self.site_released(),'site cooldown, bobber replay or one outstanding site action')
   self._refs(r);self._burn(r.nonce,'NONCE',r.nonce);self._burn(r.bobber,'BOBBER',r.nonce)
   self.db.execute("INSERT INTO orders(nonce,owner,phase,bobber,payload,ready_wire,scope) VALUES(?,?,'PREPARED',?,?,?,?)",(r.nonce,r.owner,r.bobber,canonical(asdict(o)),canonical(wire_doc(ready_wire)),canonical(s.body())))
  return o
 def row(self,s):
  r=self.db.execute('SELECT phase,payload,ready_wire,scope,started,outcome,spawn_w,entity_w,empty_w,entity,pokemon,saved,raw,tag,file,receipt FROM orders WHERE nonce=?',(s.nonce,)).fetchone();need(r is not None and r[3]==canonical(s.body()),'missing immutable Fishing order');d=json.loads(r[1]);o=order(self.book,Ready(**d['ready']),snapshot(d['before']),wire_parse(json.loads(r[2])),self.keys[0]);need(canonical(asdict(o))==r[1],'changed exact native READY order');scope(o,s,o.ready.world_tick)
  t=None
  if r[5] is not None:
   d=json.loads(r[5])
   if d['spawn'] is not None:t=successful(o,Spawn(**d['spawn']),wire_parse(json.loads(r[6])),EntitySave(**d['saved']),wire_parse(json.loads(r[7])),self.keys[1],self.keys[2])
   else:t=known_empty(o,Empty(**d['empty']),wire_parse(json.loads(r[8])),self.keys[3])
   need(canonical(asdict(t))==r[5] and (r[9],r[10])==((t.spawn.entity,t.spawn.pokemon) if t.spawn else (None,None)),'changed actual Fishing outcome/unique specimen')
  self._retained(o,t);return r,o,t
 def expire_unstarted(self,s):
  r,o,t=self.row(s);permit=self.shared.release_permit(s)
  need(permit is not None and permit.payload==canonical(dict(plan=s.body(),phase='EXPIRED',tick=s.expires)) and r[0] in ('PREPARED','EXPIRED') and t is None,'only exact independently proved no-dispatch expiry can release fishing site')
  with self.tx():
   need(self.row(s)==(r,o,t),'changed unstarted fishing reservation')
   if r[0]=='PREPARED':self.db.execute("UPDATE orders SET phase='EXPIRED' WHERE nonce=?",(s.nonce,))
  return True
 def start(self,host,s):
  r,o,t=self.row(s);held=self.shared.outstanding(s.owner);need(r[0]=='PREPARED' and held is not None and held[0]==s and held[1]=='started' and stable(host.snapshot,s.owner)==o.before and stable(host.exact_ready_and_reserved_site,o) is True and stable(host.exact_fishing_frozen,o,s) is True,'exact shared FISHING STARTED original ready scope')
  with self.tx():
   need(self.row(s)==(r,o,t) and self.current(s.owner)==(o.before.revision,o.before.last_nonce,o.before.progress) and self.shared.outstanding(s.owner)==held,'changed Fishing before reel dispatch');self.db.execute("UPDATE orders SET phase='STARTED',started=? WHERE nonce=?",(held[2],s.nonce))
  return o
 def attach(self,host,s,spawn=None,saved=None,spawn_wire=None,entity_wire=None,empty=None,empty_wire=None):
  r,o,prior=self.row(s);held=self.shared.outstanding(s.owner);need(r[0]=='STARTED' and prior is None and held is not None and held[0]==s and held[1] in ('started','quarantined') and held[2]==r[4],'exact original native fishing dispatch required')
  if empty is None:t=successful(o,spawn,spawn_wire,saved,entity_wire,self.keys[1],self.keys[2]);need(stable(host.actual_spawn_and_entity_save_settled,t,s) is True,'independent actual native stock and saved specimen not settled')
  else:need(all(v is None for v in (spawn,saved,spawn_wire,entity_wire)),'ambiguous Fishing outcome');t=known_empty(o,empty,empty_wire,self.keys[3]);need(stable(host.actual_known_empty_site_settled,t,s) is True,'no independent native known-empty site settlement')
  with self.tx():
   need(self.row(s)==(r,o,prior) and self.current(s.owner)==(o.before.revision,o.before.last_nonce,o.before.progress) and self.shared.outstanding(s.owner)==held,'Fishing owner/stock changed before outcome')
   if t.spawn is not None:self._burn(t.spawn.entity,'ENTITY',s.nonce);self._burn(t.spawn.pokemon,'POKEMON',s.nonce)
   self.db.execute("UPDATE orders SET phase='OUTCOME',outcome=?,spawn_w=?,entity_w=?,empty_w=?,entity=?,pokemon=? WHERE nonce=?",(canonical(asdict(t)),None if spawn_wire is None else canonical(wire_doc(spawn_wire)),None if entity_wire is None else canonical(wire_doc(entity_wire)),None if empty_wire is None else canonical(wire_doc(empty_wire)),None if t.spawn is None else t.spawn.entity,None if t.spawn is None else t.spawn.pokemon,s.nonce))
  return t
 def durable(self,s):
  r,o,t=self.row(s);need(r[0]=='COMMITTED' and t is not None and type(r[11]) is int and r[4]<=r[11]<=min(r[4]+80,s.expires+40),'missing exact committed Fishing native proof')
  v=verify(t,s,r[11],Wire(r[12],r[13]),self.keys[4]);need((v.native_file,v.receipt)==r[14:16],'changed durable Fishing receipt');return v
 def recover(self,host,s):
  r,o,t=self.row(s)
  if r[0]=='COMMITTED':return self.durable(s)
  held=self.shared.outstanding(s.owner);need(r[0]=='OUTCOME' and t is not None and held is not None and held[0]==s and held[1] in ('started','quarantined') and held[2]==r[4],'no verified actual native fishing outcome')
  tick=stable(host.native_fishing_save_tick,t);need(type(tick) is int and r[4]<=tick<=min(r[4]+80,s.expires+40),'wrong native Fishing XP save tick');wire=stable(host.native_fishing_xp_wire,t);v=verify(t,s,tick,wire,self.keys[4]);need(stable(host.actual_fishing_same_file_frozen,t,s,v.native_file) is True and stable(host.snapshot,s.owner)==t.after and tick<=2**63-601,'Fishing XP native same-file inventory/marker differs')
  with self.tx():
   need(self.row(s)==(r,o,t) and self.current(s.owner)==(o.before.revision,o.before.last_nonce,o.before.progress) and self.shared.outstanding(s.owner)==held and o.ready.world_tick>=self.next_due(),'changed exact Fishing settlement');self.db.execute('UPDATE meta SET next_due=?',(tick+COOLDOWN,));self.db.execute('UPDATE owners SET revision=?,nonce=?,progress=? WHERE owner=?',(t.after.revision,s.nonce,canonical(asdict(t.after.progress)),s.owner));self.db.execute("UPDATE orders SET phase='COMMITTED',saved=?,raw=?,tag=?,file=?,receipt=? WHERE nonce=?",(tick,wire.raw,wire.tag,v.native_file,v.receipt,s.nonce))
  return v
 def level(self,owner):
  current=self.current(owner);need(current is not None,'unknown Fishing owner');released=prior=Progress();rev=0;nonce=None;seen=set()
  for raw, in self.db.execute("SELECT scope FROM orders WHERE owner=? AND phase='COMMITTED' ORDER BY rowid",(owner,)):
   d=json.loads(raw);d.pop('schema');s=Plan(**d);r,o,t=self.row(s);v=self.durable(s);need((o.before.revision,o.before.last_nonce,o.before.progress)==(rev,nonce,prior),'changed exact native Fishing history');rev=t.after.revision;nonce=s.nonce;prior=t.after.progress;permit=self.shared.release_permit(s)
   if permit is None:need(self.shared.outstanding(owner) is not None and self.shared.outstanding(owner)[0]==s and rev==current[0],'unreleased Fishing outside exact current fence')
   else:need(permit.payload==canonical(dict(plan=s.body(),phase='SETTLED',tick=v.settled_tick,receipt=v.receipt)),'wrong exact Fishing release');released=prior;seen.add(nonce)
  need((rev,nonce,prior)==current and seen=={n for n, in self.shared.db.execute("SELECT nonce FROM owner_operation WHERE owner=? AND lane='FISHING' AND state='settled'",(owner,))},'missing exact independent paid Fishing receipt')
  return released.xp,bisect_right(CURVE,released.xp),released.landings
