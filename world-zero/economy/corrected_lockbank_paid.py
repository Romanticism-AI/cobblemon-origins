"""OFF corrected native Lockbank paid native HARVEST: one clay, exact owned pick wear,
shared 3-hit stock, no old lifecycle score or unearned Miner profile.
"""
from dataclasses import dataclass,asdict,replace
from pathlib import Path
from zipfile import ZipFile
from io import BytesIO
from uuid import UUID
from hashlib import md5
from hmac import digest,compare_digest
from contextlib import contextmanager
from bisect import bisect_right
import json,sqlite3,os,sys
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'runtime'))
from corrected_owner_fence import CorrectedOwnerFenceJournal as OwnerFenceJournal,Plan,Settlement,canonical,uid,GEOMETRY as SCOPES,PACKSET
from stage33_cook_paid import h,sh,fingerprint
from corrected_lockbank_source import Book,TAG
from corrected_lockbank_marker_journal import Journal as MarkerJournal,Seat as MarkerSeat,seal as marker_seal
from final_gather_node_coordinator import Cell,inventory_digest,need
from final_gather_profession_progress import CURVE
from final_gather_xp_journal import stable
SCHEMA='origins/corrected-lockbank-paid-harvest/1';HIT='origins/corrected-native-lockbank-hit/1';WIRE='origins/corrected-native-lockbank-paid/1';AWARD=6
TOOL='origins_tool.zapdos/lockbank_prospector_pick/t1'
def uuid_nbt(x):
 v=UUID(x).int;nums=[(v>>s)&0xffffffff for s in (96,64,32,0)];return '[I;'+','.join(str(n if n<2**31 else n-2**32) for n in nums)+']'
def tool_text(owner,serial,uses):return '{components:{"minecraft:custom_data":{origins_lockbank_tool:{key:"'+TOOL+'",owner:'+uuid_nbt(owner)+',realm:2,schema:1,serial:'+uuid_nbt(serial)+',tier:1,uses:'+str(uses)+'}},"minecraft:custom_name":'+chr(39)+'"Lockbank Prospector Pick"'+chr(39)+'},count:1,id:"minecraft:wooden_pickaxe"}'
def clay_text(q):return '{components:{"minecraft:custom_data":{origins_sparse:{quality:'+str(q)+',realm:2,source:"lockbank_silt_clay",tier:1}},"minecraft:custom_model_data":423250,"minecraft:custom_name":'+chr(39)+'"Lockbank Silt Clay Q'+str(q)+'"'+chr(39)+'},count:1,id:"minecraft:clay_ball"}'
@dataclass(frozen=True)
class Hit:
 stage:str;geometry:str;packset:str;source:str;markerProof:str;owner:str;world:str;deployment:str;session:str;marker:str;serial:str;event:str;tick:int;leave_count:int;level:int;selected:int;uses:int;tool_digest:str;paid_tool_proof:str;earned_discovery_proof:str;practical_proof:str
 def fields(self):return dict(schema=HIT,**asdict(self))
 def valid(self):
  return self.stage in SCOPES and SCOPES[self.stage]==self.geometry and self.packset==PACKSET and all(sh(v) for v in (self.source,self.markerProof)) and all(uid(x) for x in (self.owner,self.world,self.deployment,self.session,self.marker,self.serial,self.event)) and len({self.owner,self.world,self.deployment,self.session,self.marker,self.serial,self.event})==7 and type(self.tick) is int and 0<=self.tick<=2**63-651 and type(self.leave_count) is int and 0<=self.leave_count<=2147483000 and type(self.level) is int and 3<=self.level<=10 and type(self.selected) is int and 0<=self.selected<9 and type(self.uses) is int and 3<=self.uses<=12 and self.tool_digest==fingerprint(tool_text(self.owner,self.serial,self.uses)) and all(sh(x) for x in (self.paid_tool_proof,self.earned_discovery_proof,self.practical_proof)) and self.event==event_id(self)
def event_id(q):return str(UUID(bytes=md5(f'origins/corrected-lockbank-hit/1/{q.stage}/{q.geometry}/{q.owner}/{q.marker}/{q.serial}/{q.tick}'.encode()).digest(),version=3))
@dataclass(frozen=True)
class Wire:raw:bytes;tag:bytes
def signed(schema,doc,w,key):
 need(type(w) is Wire and type(w.raw) is bytes and len(w.raw)<=8192 and type(w.tag) is bytes and len(w.tag)==32 and canonical(doc)==w.raw and compare_digest(w.tag,digest(key,(schema+'\0').encode()+w.raw,'sha256')),'exact independently signed native Lockbank witness');return h(w.raw)
@dataclass(frozen=True)
class Head:
 owner:str;serial:str;issuer:str;practical:str;discovery:str;uses:int;xp:int=0;harvests:int=0;revision:int=0;last_nonce:str|None=None
 def valid(self):
  return uid(self.owner) and uid(self.serial) and self.owner!=self.serial and all(sh(x) for x in (self.issuer,self.practical,self.discovery)) and type(self.uses) is int and 0<=self.uses<=12 and type(self.harvests) is int and 0<=self.harvests<=4 and self.uses==12-3*self.harvests and type(self.xp) is int and self.xp==AWARD*self.harvests and type(self.revision) is int and self.revision==self.harvests and (uid(self.last_nonce) if self.revision else self.last_nonce is None)
@dataclass(frozen=True)
class Node:
 due:int=0;holder:str|None=None;session:str|None=None;marker:str|None=None;serial:str|None=None;leave:int=0;hits:tuple=();last:int=0;lease:int=0;quality:int=1
@dataclass(frozen=True)
class Order:
 hit:Hit;beforeHead:Head;afterHead:Head;beforeNode:Node;afterNode:Node;grade:int;slot:int;beforeCells:tuple;afterCells:tuple;hit_sha:str
def transition(node,head,q,hit_sha,cells):
 need(type(node) is Node and type(head) is Head and head.valid() and type(q) is Hit and q.valid() and sh(hit_sha) and q.tick>=node.due and (q.owner,q.serial,q.paid_tool_proof,q.practical_proof,q.earned_discovery_proof,q.uses)==(head.owner,head.serial,head.issuer,head.practical,head.discovery,head.uses),'native actual current paid tool/practical/owner and shared clay stock required')
 inventory_digest(cells);need(cells[q.selected]==Cell(q.tool_digest,1,None,None),'exact current selected native Prospector Pick required')
 if node.holder is not None and q.tick>=node.lease:node=Node(node.due)
 if node.holder==q.owner and (node.session,node.marker,node.serial,node.leave)!=(q.session,q.marker,q.serial,q.leave_count):node=Node(node.due)
 if node.holder is None:return Node(node.due,q.owner,q.session,q.marker,q.serial,q.leave_count,(q.event,),q.tick,q.tick+100,1)
 need((node.holder,node.session,node.marker,node.serial,node.leave)==(q.owner,q.session,q.marker,q.serial,q.leave_count) and len(node.hits) in (1,2) and q.event not in node.hits and node.last+6<=q.tick<node.lease,'other holder, stale marker or early native clay hit')
 quality=node.quality+(8<=q.tick-node.last<=14)
 if len(node.hits)==1:return replace(node,hits=(*node.hits,q.event),last=q.tick,lease=q.tick+100,quality=quality)
 slots=[i for i,c in enumerate(cells[:36]) if c is None];need(slots,'source exact free main slot required, no clay or wear spent')
 a=list(cells);a[q.selected]=Cell(fingerprint(tool_text(q.owner,q.serial,q.uses-3)),1,None,None);a[slots[0]]=Cell(fingerprint(clay_text(quality)),1,None,None)
 return Order(q,head,replace(head,uses=head.uses-3,xp=head.xp+AWARD,harvests=head.harvests+1,revision=head.revision+1,last_nonce=q.event),node,Node(q.tick+650),quality,slots[0],cells,tuple(a),hit_sha)
def fields(t,s,tick):
 q=t.hit;need(type(s) is Plan and s.valid() and s.lane=='HARVEST' and (s.stage,s.geometry,s.packset)==(q.stage,q.geometry,q.packset) and s.intent==h(canonical(asdict(t))) and (s.owner,s.world,s.deployment,s.session,s.nonce)==(q.owner,q.world,q.deployment,q.session,q.event) and s.observed<=q.tick<=tick<=min(q.tick+40,s.expires+40),'exact shared native HARVEST Lockbank scope')
 return dict(schema=WIRE,geometry=q.geometry,stage=q.stage,packset=q.packset,correctedSource=q.source,markerProof=q.markerProof,owner=q.owner,world=q.world,deployment=q.deployment,session=q.session,nonce=q.event,marker=q.marker,serial=q.serial,hitSha=t.hit_sha,paidToolProof=q.paid_tool_proof,practicalProof=q.practical_proof,discoveryProof=q.earned_discovery_proof,tick=tick,hitTick=q.tick,sharedRevision=s.revision,fencePlanSha=h(canonical(s.body())),intent=s.intent,grade=t.grade,slot=t.slot,selected=q.selected,priorDue=t.beforeNode.due,nextDue=t.afterNode.due,revision=t.afterHead.revision,priorNonce=t.beforeHead.last_nonce or '',usesBefore=t.beforeHead.uses,usesAfter=t.afterHead.uses,xpBefore=t.beforeHead.xp,xpAfter=t.afterHead.xp,toolBefore=q.tool_digest,toolAfter=t.afterCells[q.selected].digest,inventoryBefore=inventory_digest(t.beforeCells),inventoryAfter=inventory_digest(t.afterCells),award=AWARD)
def verify(t,s,tick,w,key):
 need(type(w) is Wire and type(w.raw) is bytes and len(w.raw)<=8192 and type(w.tag) is bytes and len(w.tag)==32 and compare_digest(w.tag,digest(key,(WIRE+'\0').encode()+w.raw,'sha256')),'exact native Lockbank same-file receipt HMAC');d=json.loads(w.raw);need(canonical(d)==w.raw,'noncanonical Lockbank receipt');file=d.pop('nativeFileSha',None);need(sh(file) and canonical(d)==canonical(fields(t,s,tick)),'wrong native Lockbank tool/stock/XP same-file result');return Settlement(s,h(w.raw),file,tick)
def decode_node(d):return Node(**{**d,'hits':tuple(d['hits'])})
def decode_order(raw):
 d=json.loads(raw);q=Hit(**d['hit']);b=Head(**d['beforeHead']);node=decode_node(d['beforeNode']);cells=tuple(None if c is None else Cell(**c) for c in d['beforeCells']);t=transition(node,b,q,d['hit_sha'],cells);need(type(t) is Order and canonical(asdict(t))==raw,'immutable Lockbank source changed');return t
class Journal:
 def __init__(self,path,book,shared,marker_journal,marker_seat,hit_key,native_key,*,create=False):
  need(type(book) is Book and type(shared) is OwnerFenceJournal and type(marker_journal) is MarkerJournal and type(marker_seat) is MarkerSeat and marker_journal.book.identity==book.identity and (shared.stage,shared.geometry,shared.packset,shared.world,shared.deployment)==(marker_seat.stage,marker_seat.geometry,marker_seat.packset,marker_seat.world,marker_seat.deployment) and marker_seat.valid(book) and all(type(k) is bytes and len(k)==32 and any(k) for k in (hit_key,native_key)) and len(set((hit_key,native_key,marker_journal.key,marker_journal.native,*shared.keys.values(),shared._coordinator)))==len(shared.keys)+5,'independent lockbank hit and native keys');self.book=book;self.shared=shared;self.marker_journal=marker_journal;self.marker_seat=marker_seat;self.marker_tag=marker_seal(marker_seat,marker_journal.key);self.hit_key=hit_key;self.native_key=native_key;p=Path(path).absolute();need(not p.is_symlink(),'no Lockbank ledger symlink')
  if create:fd=os.open(p,os.O_CREAT|os.O_EXCL|os.O_WRONLY,0o600);os.close(fd)
  need(p.is_file() and p.stat().st_nlink==1 and p.stat().st_mode&0o077==0,'private Lockbank ledger')
  self.db=sqlite3.connect(p.as_uri()+'?mode=rw',uri=True,isolation_level=None,timeout=5)
  try:
   self.db.execute('PRAGMA journal_mode=DELETE');self.db.execute('PRAGMA synchronous=EXTRA')
   if create:
    with self.tx():
     self.db.execute('CREATE TABLE meta(schema TEXT,world TEXT,deployment TEXT,provider TEXT,clock INTEGER,node BLOB)');self.db.execute('INSERT INTO meta VALUES(?,?,?,?,0,?)',(SCHEMA,shared.world,shared.deployment,book.identity,canonical(asdict(Node()))))
     self.db.execute('CREATE TABLE owners(owner TEXT PRIMARY KEY,serial TEXT UNIQUE,issuer TEXT UNIQUE,practical TEXT UNIQUE,head BLOB NOT NULL)');self.db.execute('CREATE TABLE events(event TEXT PRIMARY KEY,raw BLOB,tag BLOB)')
     self.db.execute("CREATE TABLE orders(nonce TEXT PRIMARY KEY,owner TEXT,phase TEXT CHECK(phase IN ('PREPARED','STARTED','COMMITTED','RELEASED')),payload BLOB,scope BLOB,started INTEGER,saved INTEGER,raw BLOB,tag BLOB,file TEXT UNIQUE,receipt TEXT UNIQUE)")
     self.db.execute("CREATE UNIQUE INDEX pending_stock ON orders((1)) WHERE phase!='RELEASED'")
    fd=os.open(p.parent,os.O_RDONLY|os.O_DIRECTORY)
    try:os.fsync(fd)
    finally:os.close(fd)
   need(self.db.execute('SELECT schema,world,deployment,provider FROM meta').fetchall()==[(SCHEMA,shared.world,shared.deployment,book.identity)],'foreign or historical Lockbank ledger')
  except BaseException:self.db.close();raise
 @contextmanager
 def tx(self):
  self.db.execute('BEGIN IMMEDIATE')
  try:yield;self.db.execute('COMMIT')
  except BaseException:self.db.execute('ROLLBACK');raise
 def close(self):self.db.close()
 def node(self):
  raw=self.db.execute('SELECT node FROM meta').fetchone()[0];n=decode_node(json.loads(raw));need(canonical(asdict(n))==raw,'changed actual clay node');return n
 def current(self,owner):
  r=self.db.execute('SELECT head FROM owners WHERE owner=?',(owner,)).fetchone()
  if r is None:return None
  d=Head(**json.loads(r[0]));need(d.valid() and canonical(asdict(d))==r[0],'changed exact owner Lockbank head');return d
 def enroll(self,host,owner):
  q=stable(host.exact_current_corrected_paid_pick_and_practical,owner);need(type(q) is Head and q.valid() and q.owner==owner and q.uses==12 and q.revision==0 and stable(host.exact_current_corrected_pick_issuer_and_discovery,q,self.book.identity) is True,'no exact independently paid current tool and separately earned practical/discovery; no automatic issuance')
  with self.tx():need(self.current(owner) is None,'Lockbank owner already enrolled');self.db.execute('INSERT INTO owners VALUES(?,?,?,?,?)',(q.owner,q.serial,q.issuer,q.practical,canonical(asdict(q))))
 def preview(self,host,q,w):
  need(type(q) is Hit and q.valid() and (q.world,q.deployment,q.stage,q.geometry,q.packset,q.source,q.marker,q.markerProof)==(self.shared.world,self.shared.deployment,self.shared.stage,self.shared.geometry,self.shared.packset,self.book.identity,self.marker_seat.marker,self.marker_journal.durable(self.marker_seat,self.marker_tag)) and stable(host.actual_current_corrected_lockbank_hit,q) is True,'exact current native direct Lockbank hit required')
  hit_sha=signed(HIT,q.fields(),w,self.hit_key);cells=stable(host.native_corrected_lockbank_inventory,q.owner,q.session);return transition(self.node(),self.current(q.owner),q,hit_sha,cells)
 def observe(self,host,q,w,s=None):
  before=self.node();t=self.preview(host,q,w)
  if type(t) is Order:fields(t,s,q.tick)
  else:need(s is None,'partial hit cannot acquire payout lease')
  with self.tx():
   clock=self.db.execute('SELECT clock FROM meta').fetchone()[0];need(clock<=q.tick and self.node()==before and self.shared.outstanding(q.owner) is None and self.db.execute("SELECT 1 FROM orders WHERE phase!='RELEASED'").fetchone() is None and self.db.execute('SELECT 1 FROM events WHERE event=?',(q.event,)).fetchone() is None,'stale, replayed or outstanding native clay lease')
   self.db.execute('INSERT INTO events VALUES(?,?,?)',(q.event,w.raw,w.tag));self.db.execute('UPDATE meta SET clock=?',(q.tick,))
   if type(t) is Node:self.db.execute('UPDATE meta SET node=?',(canonical(asdict(t)),))
   else:self.db.execute("INSERT INTO orders VALUES(?,?,'PREPARED',?,?,NULL,NULL,NULL,NULL,NULL,NULL)",(q.event,q.owner,canonical(asdict(t)),canonical(s.body())))
  return t
 def row(self,s):
  r=self.db.execute('SELECT phase,payload,scope,started,saved,raw,tag,file,receipt FROM orders WHERE nonce=?',(s.nonce,)).fetchone();need(r is not None and r[2]==canonical(s.body()),'immutable Lockbank order absent');t=decode_order(r[1]);fields(t,s,t.hit.tick);need((t.hit.source,t.hit.marker,t.hit.markerProof)==(self.book.identity,self.marker_seat.marker,self.marker_journal.durable(self.marker_seat,self.marker_tag)),'exact corrected durable marker no substitution')
  hits=[]
  for event in (*t.beforeNode.hits,t.hit.event):
   native=self.db.execute('SELECT raw,tag FROM events WHERE event=?',(event,)).fetchone();need(native is not None,'missing native partial clay hit proof');d=json.loads(native[0]);d.pop('schema');q=Hit(**d);need(q.valid() and q.event==event and (q.stage,q.geometry,q.packset,q.source,q.markerProof)==(t.hit.stage,t.hit.geometry,t.hit.packset,t.hit.source,t.hit.markerProof) and (q.owner,q.world,q.deployment,q.marker,q.serial,q.session,q.uses,q.leave_count,q.selected,q.tool_digest,q.paid_tool_proof,q.practical_proof,q.earned_discovery_proof)==(t.hit.owner,t.hit.world,t.hit.deployment,t.hit.marker,t.hit.serial,t.hit.session,t.hit.uses,t.hit.leave_count,t.hit.selected,t.hit.tool_digest,t.hit.paid_tool_proof,t.hit.practical_proof,t.hit.earned_discovery_proof),'wrong native partial clay hit');sha=signed(HIT,q.fields(),Wire(*native),self.hit_key);hits.append(q)
  need(len(hits)==3 and hits[-1]==t.hit and sha==t.hit_sha and all(6<=b.tick-a.tick<100 for a,b in zip(hits,hits[1:])) and t.beforeNode.last==hits[1].tick and t.beforeNode.lease==hits[1].tick+100 and t.beforeNode.quality==1+(8<=hits[1].tick-hits[0].tick<=14) and t.grade==1+sum(8<=b.tick-a.tick<=14 for a,b in zip(hits,hits[1:])),'exact three authenticated clay rhythm chain changed')
  return r,t
 def start(self,host,s):
  r,t=self.row(s);held=self.shared.outstanding(s.owner);need(r[0]=='PREPARED' and held is not None and held[0]==s and held[1]=='started' and stable(host.actual_current_corrected_lockbank_hit,t.hit) is True and stable(host.exact_corrected_lockbank_frozen,t,s) is True and stable(host.native_corrected_lockbank_inventory,s.owner,s.session)==t.beforeCells,'exact current shared HARVEST STARTED')
  with self.tx():
   need(self.row(s)==(r,t) and self.node()==t.beforeNode and self.current(s.owner)==t.beforeHead and self.shared.outstanding(s.owner)==held,'changed exact clay source before dispatch');self.db.execute("UPDATE orders SET phase='STARTED',started=? WHERE nonce=?",(held[2],s.nonce))
  return t
 def durable(self,s):
  r,t=self.row(s);need(r[0] in ('COMMITTED','RELEASED') and type(r[3]) is int and type(r[4]) is int and r[3]<=r[4]<=min(r[3]+40,s.expires+40),'durable exact Lockbank proof absent');v=verify(t,s,r[4],Wire(r[5],r[6]),self.native_key);need((v.native_file,v.receipt)==r[7:9],'changed durable Lockbank same-file');return v
 def recover(self,host,s):
  r,t=self.row(s)
  if r[0] in ('COMMITTED','RELEASED'):return self.durable(s)
  held=self.shared.outstanding(s.owner);need(r[0]=='STARTED' and held is not None and held[0]==s and held[1] in ('started','quarantined') and held[2]==r[3],'actual native Lockbank dispatch missing')
  tick=stable(host.native_corrected_lockbank_saved_tick,t);need(type(tick) is int and r[3]<=tick<=min(r[3]+40,s.expires+40),'wrong saved native clay tick');w=stable(host.native_corrected_lockbank_wire,t);v=verify(t,s,tick,w,self.native_key);need(stable(host.native_corrected_lockbank_inventory,s.owner,s.session)==t.afterCells and stable(host.exact_corrected_lockbank_same_file_frozen,t,s,v.native_file) is True,'native clay, wear and XP must share exact saved file')
  with self.tx():
   need(self.row(s)==(r,t) and self.node()==t.beforeNode and self.current(s.owner)==t.beforeHead and self.shared.outstanding(s.owner)==held,'changed source before clay settlement');self.db.execute('UPDATE meta SET node=?',(canonical(asdict(t.afterNode)),));self.db.execute('UPDATE owners SET head=? WHERE owner=?',(canonical(asdict(t.afterHead)),s.owner));self.db.execute("UPDATE orders SET phase='COMMITTED',saved=?,raw=?,tag=?,file=?,receipt=? WHERE nonce=?",(tick,w.raw,w.tag,v.native_file,v.receipt,s.nonce))
  return v
 def release(self,s):
  r,t=self.row(s);v=self.durable(s);permit=self.shared.release_permit(s);need(permit is not None and permit.payload==canonical(dict(plan=s.body(),phase='SETTLED',tick=v.settled_tick,receipt=v.receipt)),'exact shared HARVEST clay release required')
  with self.tx():need(self.row(s)==(r,t),'changed clay release');self.db.execute("UPDATE orders SET phase='RELEASED' WHERE nonce=?",(s.nonce,))
  return v
 def xp(self,owner):
  head=self.current(owner);need(head is not None,'unknown current Lockbank pick');prior=replace(head,uses=12,xp=0,harvests=0,revision=0,last_nonce=None);released=prior
  for raw, in self.db.execute("SELECT scope FROM orders WHERE owner=? AND phase IN ('COMMITTED','RELEASED') ORDER BY rowid",(owner,)):
   d=json.loads(raw);d.pop('schema');s=Plan(**d);r,t=self.row(s);v=self.durable(s);need(t.beforeHead==prior,'changed exact paid Lockbank progression');prior=t.afterHead;permit=self.shared.release_permit(s)
   if permit is None:need(self.shared.outstanding(owner) is not None and self.shared.outstanding(owner)[0]==s and prior==head,'unsettled clay outside exact owner fence')
   else:need(permit.payload==canonical(dict(plan=s.body(),phase='SETTLED',tick=v.settled_tick,receipt=v.receipt)),'wrong Lockbank shared release');released=prior
  need(prior==head,'changed Lockbank head without native source');return released.xp
