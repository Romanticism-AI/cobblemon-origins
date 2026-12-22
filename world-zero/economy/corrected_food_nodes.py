"""Nine exact Stage33 edible beds; durable first hitter, rhythm, saved world-time.
OFF shared FOOD_HARVEST native paid receipt; no old scoreboard tick adoption.
"""
from dataclasses import dataclass,asdict,replace
from hashlib import sha256,md5
from uuid import UUID
from hmac import digest,compare_digest
from contextlib import contextmanager
from pathlib import Path
from zipfile import ZipFile
from io import BytesIO
import sqlite3,os,sys,json
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'runtime'))
from corrected_owner_fence import CorrectedOwnerFenceJournal as OwnerFenceJournal,Plan,Settlement,canonical,uid,GEOMETRY as SCOPES,PACKSET
from stage33_cook_paid import h,sh,fingerprint,texts
from stage33_food_nodes import Site
from corrected_food_source import Book
from corrected_resource_marker_journal import Journal as MarkerJournal
from final_gather_node_coordinator import Cell,inventory_digest,need
from final_gather_xp_journal import stable
EXPANSION='2e7bd29f55476ffb1be2e0dedb28e849033a505c1ba3107321ba51b4269447c1'
HIT_SCHEMA='origins/corrected-food-native-direct-hit/1';HIT_DOMAIN=(HIT_SCHEMA+'\0').encode()
SCHEMA='origins/corrected-edible-nodes/1';WIRE='origins/corrected-native-food-harvest/1';DOMAIN=(WIRE+'\0').encode()
@dataclass(frozen=True)
class Hit:
 stage:str;geometry:str;packset:str;source:str;deployment:str;markerProof:str;event:str;owner:str;world:str;session:str;site:str;marker:str;realm:int;tick:int;leave_count:int;native_sha:str;direct:bool;authenticated:bool;loaded:bool;grounded:bool;hand:str
@dataclass(frozen=True)
class Node:
 due:int=0;holder:str|None=None;session:str|None=None;marker:str|None=None;leave_count:int=0;hits:int=0;last:int=0;lease:int=0;quality:int=1;events:tuple=()
@dataclass(frozen=True)
class Order:
 hit:Hit;site:Site;before:Node;after:Node;grade:int;slot:int;selected:int;inventory_before:tuple;inventory_after:tuple;priorEvent:str="";priorSharedRevision:int=0
def event_id(stage,geometry,owner,site,marker,tick):return str(UUID(bytes=md5(f"origins/corrected-food-hit/1/{stage}/{geometry}/{owner}/{site}/{marker}/{tick}".encode("ascii")).digest(),version=3))
def hit_fields(q):return dict(schema=HIT_SCHEMA,stage=q.stage,geometry=q.geometry,packset=q.packset,source=q.source,deployment=q.deployment,markerProof=q.markerProof,owner=q.owner,world=q.world,session=q.session,site=q.site,marker=q.marker,leaveCount=q.leave_count,hand=q.hand,tick=q.tick,event=q.event)
def verify_hit(q,wire,key):
 need(type(wire) is Wire and type(wire.raw) is bytes and len(wire.raw)<=4096 and type(wire.tag) is bytes and len(wire.tag)==32 and compare_digest(wire.tag,digest(key,HIT_DOMAIN+wire.raw,'sha256')) and wire.raw==canonical(hit_fields(q)) and h(wire.raw)==q.native_sha,'exact independently authenticated actual native direct hit required')
 return True
def hitvalid(site,q):
 return type(q) is Hit and q.stage in SCOPES and q.geometry==SCOPES[q.stage] and q.packset==PACKSET and sh(q.source) and sh(q.markerProof) and uid(q.deployment) and all(uid(x) for x in (q.event,q.owner,q.world,q.session,q.marker)) and len({q.event,q.owner,q.world,q.session,q.marker})==5 and (q.site,q.realm)==(site.key,site.realm) and type(q.tick) is int and 0<=q.tick<=2**63-1000 and type(q.leave_count) is int and 0<=q.leave_count<=2147483000 and q.event==event_id(q.stage,q.geometry,q.owner,q.site,q.marker,q.tick) and sh(q.native_sha) and all(v is True for v in (q.direct,q.authenticated,q.loaded,q.grounded)) and q.hand in (('EMPTY','ISSUED_STILLWING_AXE') if site.realm==1 else ('EMPTY',))
def transition(site,node,q,inventory=None,selected=None):
 need(type(site) is Site and type(node) is Node and hitvalid(site,q) and q.tick>=node.due,'exact native edible hit and bed ready required')
 if node.holder is not None and q.tick>=node.lease:node=Node(node.due)
 if node.holder==q.owner and (node.session,node.marker,node.leave_count)!=(q.session,q.marker,q.leave_count):node=Node(node.due)
 if node.holder is None:return Node(node.due,q.owner,q.session,q.marker,q.leave_count,1,q.tick,q.tick+site.lease,1,(q.event,))
 need((node.holder,node.session,node.marker,node.leave_count)==(q.owner,q.session,q.marker,q.leave_count) and 1<=node.hits<site.hits and node.last+site.minimum<=q.tick<node.lease,'other holder, stale marker or early edible hit')
 grade=node.quality+(site.realm!=1 and site.window[0]<=q.tick-node.last<=site.window[1])
 if node.hits+1<site.hits:return replace(node,hits=node.hits+1,last=q.tick,lease=q.tick+site.lease,quality=grade,events=(*node.events,q.event))
 need(type(selected) is int and 0<=selected<=8,'native selected slot required');inventory_digest(inventory)
 slots=[i for i,c in enumerate(inventory[:36]) if c is None];need(slots,'source requires free pre-payment main slot; bed remains ready')
 after=list(inventory);after[slots[0]]=Cell(fingerprint(texts(site.realm,grade)[0]),1,None,None)
 return Order(q,site,node,Node(q.tick+site.regrow),grade,slots[0],selected,inventory,tuple(after))
def fields(o,s,tick):
 q=o.hit;need(type(s) is Plan and s.valid() and type(o.priorSharedRevision) is int and 0<=o.priorSharedRevision<s.revision and (uid(o.priorEvent) if o.priorSharedRevision>0 else o.priorEvent=='') and o.priorEvent!=q.event and s.lane=='FOOD_HARVEST' and (s.stage,s.geometry,s.packset,s.deployment)==(q.stage,q.geometry,q.packset,q.deployment) and s.intent==h(canonical(asdict(o))) and (s.owner,s.world,s.session,s.nonce)==(q.owner,q.world,q.session,q.event) and type(tick) is int and s.observed<=q.tick<=tick<=min(q.tick+40,s.expires+40),'exact private native edible harvest shared owner scope')
 return dict(schema=WIRE,stage=q.stage,geometry=q.geometry,packset=q.packset,correctedSource=q.source,markerProof=q.markerProof,site=o.site.key,realm=o.site.realm,source=o.site.source,grade=o.grade,slot=o.slot,selected=o.selected,owner=q.owner,world=q.world,session=q.session,deployment=s.deployment,nonce=q.event,marker=q.marker,priorEvent=o.priorEvent,priorSharedRevision=o.priorSharedRevision,tick=tick,hitTick=q.tick,nativeHit=q.native_sha,priorDue=o.before.due,nextDue=o.after.due,inventoryBefore=inventory_digest(o.inventory_before),inventoryAfter=inventory_digest(o.inventory_after),sharedRevision=s.revision,fencePlanSha=h(canonical(s.body())),intent=s.intent)
@dataclass(frozen=True)
class Wire:
 raw:bytes;tag:bytes
def verify(o,s,tick,wire,key):
 need(type(wire) is Wire and type(wire.raw) is bytes and 1<=len(wire.raw)<=8192 and type(wire.tag) is bytes and len(wire.tag)==32 and compare_digest(wire.tag,digest(key,DOMAIN+wire.raw,'sha256')),'exact independently signed native edible same-file receipt')
 d=json.loads(wire.raw);need(type(d) is dict and canonical(d)==wire.raw,'noncanonical edible receipt');file=d.pop('nativeFileSha',None);need(sh(file) and canonical(d)==canonical(fields(o,s,tick)),'wrong exact edible native paid proof');return Settlement(s,h(wire.raw),file,tick)
def node_doc(raw):
 d=json.loads(raw);v=Node(**{**d,'events':tuple(d['events'])});need(canonical(asdict(v))==raw,'changed durable edible node');return v
def order_doc(book,raw):
 d=json.loads(raw);q=Hit(**d['hit']);site=book.sites[q.site];b=Node(**{**d['before'],'events':tuple(d['before']['events'])});inv=tuple(None if c is None else Cell(**c) for c in d['inventory_before']);o=replace(transition(site,b,q,inv,d['selected']),priorEvent=d['priorEvent'],priorSharedRevision=d['priorSharedRevision']);need(type(o) is Order and canonical(asdict(o))==raw,'changed exact food node order');return o
class Journal:
 def __init__(self,path,book,shared,key,hit_key,*,marker_journal,create=False):
  need(type(book) is Book and type(shared) is OwnerFenceJournal and (book.sources.stage,book.sources.geometry,book.sources.packset)==(shared.stage,shared.geometry,shared.packset) and all(type(k) is bytes and len(k)==32 and any(k) for k in (key,hit_key)) and type(marker_journal) is MarkerJournal and marker_journal.book.books["FOOD"].identity==book.identity and (marker_journal.scope[0],marker_journal.scope[1])==(shared.world,shared.deployment) and len(set((key,hit_key,marker_journal.key,marker_journal.native,*shared.keys.values(),shared._coordinator)))==len(shared.keys)+5,'exact independent edible authority')
  self.book=book;self.shared=shared;self.marker_journal=marker_journal;self.key=key;self.hit_key=hit_key;p=Path(path).absolute();need(not p.is_symlink(),'no food journal symlink')
  if create:fd=os.open(p,os.O_CREAT|os.O_EXCL|os.O_WRONLY,0o600);os.close(fd)
  need(p.is_file() and p.stat().st_nlink==1 and p.stat().st_mode&0o077==0,'private exact food journal')
  self.db=sqlite3.connect(p.as_uri()+'?mode=rw',uri=True,isolation_level=None,timeout=5)
  try:
   self.db.execute('PRAGMA journal_mode=DELETE');self.db.execute('PRAGMA synchronous=EXTRA')
   if create:
    with self.tx():
     self.db.execute('CREATE TABLE meta(schema TEXT,world TEXT,deployment TEXT,stage TEXT,geometry TEXT,packset TEXT,source TEXT,clock INTEGER)');self.db.execute('INSERT INTO meta VALUES(?,?,?,?,?,?,?,0)',(SCHEMA,shared.world,shared.deployment,shared.stage,shared.geometry,shared.packset,book.identity))
     self.db.execute('CREATE TABLE nodes(site TEXT PRIMARY KEY,head BLOB NOT NULL)');self.db.executemany('INSERT INTO nodes VALUES(?,?)',[(k,canonical(asdict(Node()))) for k in sorted(book.sites)])
     self.db.execute('CREATE TABLE events(event TEXT PRIMARY KEY,hit BLOB NOT NULL,raw BLOB NOT NULL,tag BLOB NOT NULL)')
     self.db.execute("CREATE TABLE orders(nonce TEXT PRIMARY KEY,site TEXT,owner TEXT,phase TEXT CHECK(phase IN ('PREPARED','STARTED','COMMITTED','RELEASED')),order_body BLOB,scope BLOB,started INTEGER,saved INTEGER,raw BLOB,tag BLOB,file TEXT UNIQUE,receipt TEXT UNIQUE)")
     self.db.execute("CREATE UNIQUE INDEX pending_owner ON orders(owner) WHERE phase!='RELEASED'");self.db.execute("CREATE UNIQUE INDEX pending_site ON orders(site) WHERE phase!='RELEASED'")
    fd=os.open(p.parent,os.O_RDONLY|os.O_DIRECTORY)
    try:os.fsync(fd)
    finally:os.close(fd)
   need(self.db.execute('SELECT schema,world,deployment,stage,geometry,packset,source FROM meta').fetchall()==[(SCHEMA,shared.world,shared.deployment,shared.stage,shared.geometry,shared.packset,book.identity)] and {v for v, in self.db.execute('SELECT site FROM nodes')}==set(book.sites),'foreign or historical edible ledger')
  except BaseException:self.db.close();raise
 @contextmanager
 def tx(self):
  self.db.execute('BEGIN IMMEDIATE')
  try:yield;self.db.execute('COMMIT')
  except BaseException:self.db.execute('ROLLBACK');raise
 def close(self):self.db.close()
 def node(self,key):
  row=self.db.execute('SELECT head FROM nodes WHERE site=?',(key,)).fetchone();need(row is not None,'unknown exact edible site');return node_doc(row[0])
 def latest(self,owner):
  row=self.db.execute("SELECT nonce,scope FROM orders WHERE owner=? AND phase='RELEASED' ORDER BY rowid DESC LIMIT 1",(owner,)).fetchone();return ('',0) if row is None else (row[0],json.loads(row[1])['revision'])
 def preview(self,host,q):
  need(type(q) is Hit and (q.world,q.deployment,q.stage,q.geometry,q.packset,q.source)==(self.shared.world,self.shared.deployment,self.shared.stage,self.shared.geometry,self.shared.packset,self.book.identity) and q.site in self.book.sites and stable(host.exact_corrected_native_food_hit,q,self.book.sites[q.site]) is True,'actual independently observed native loaded edible hit required')
  need(self.marker_journal.resolve("FOOD",q.site,q.marker,q.markerProof) is not None and verify_hit(q,stable(host.native_corrected_food_hit_wire,q),self.hit_key),'unverified direct native meal component hit')
  inv,sel=stable(host.native_corrected_food_inventory,q.owner,q.session)
  result=transition(self.book.sites[q.site],self.node(q.site),q,inv,sel)
  if type(result) is Order:
   event,revision=self.latest(q.owner);result=replace(result,priorEvent=event,priorSharedRevision=revision)
  return result
 def observe(self,host,q,s=None):
  n=self.node(q.site);result=self.preview(host,q);wire=stable(host.native_corrected_food_hit_wire,q);verify_hit(q,wire,self.hit_key)
  if isinstance(result,Order):fields(result,s,q.tick)
  else:need(s is None,'partial edible hit cannot acquire payout scope')
  with self.tx():
   clock=self.db.execute('SELECT clock FROM meta').fetchone()[0]
   need(clock<=q.tick and self.node(q.site)==n and self.shared.outstanding(q.owner) is None and not self.db.execute('SELECT 1 FROM events WHERE event=?',(q.event,)).fetchone() and not self.db.execute("SELECT 1 FROM orders WHERE phase!='RELEASED' AND (owner=? OR site=?)",(q.owner,q.site)).fetchone(),'food hit replay, stale clock or unresolved owner/site')
   if type(result) is Order:need(self.latest(q.owner)==(result.priorEvent,result.priorSharedRevision),'changed prior native edible marker')
   # Canonical same-realm expansion exclusivity. Pith's two beds do not
   # share the original Rushwater/Ember claim contract.
   if q.realm!=1:
    for key,site in self.book.sites.items():
     if key!=q.site and site.realm==q.realm:
      other=self.node(key);need(other.holder!=q.owner or other.lease<=q.tick,'finish outstanding same-realm food claim')
   self.db.execute('INSERT INTO events VALUES(?,?,?,?)',(q.event,canonical(asdict(q)),wire.raw,wire.tag));self.db.execute('UPDATE meta SET clock=?',(q.tick,))
   if type(result) is Node:self.db.execute('UPDATE nodes SET head=? WHERE site=?',(canonical(asdict(result)),q.site))
   else:self.db.execute("INSERT INTO orders VALUES(?,?,?,'PREPARED',?,?,NULL,NULL,NULL,NULL,NULL,NULL)",(q.event,q.site,q.owner,canonical(asdict(result)),canonical(s.body())))
  return result
 def row(self,s):
  r=self.db.execute('SELECT phase,order_body,scope,started,saved,raw,tag,file,receipt FROM orders WHERE nonce=?',(s.nonce,)).fetchone();need(r is not None and r[2]==canonical(s.body()),'immutable edible order absent');o=order_doc(self.book,r[1]);fields(o,s,o.hit.tick)
  hits=[]
  for event in (*o.before.events,o.hit.event):
   v=self.db.execute('SELECT hit,raw,tag FROM events WHERE event=?',(event,)).fetchone();need(v is not None,'missing independently signed prior edible hit');q=Hit(**json.loads(v[0]));need(q.event==event and hitvalid(o.site,q) and verify_hit(q,Wire(v[1],v[2]),self.hit_key) and (q.owner,q.world,q.deployment,q.stage,q.geometry,q.packset,q.source,q.session,q.marker,q.site,q.leave_count,q.markerProof)==(o.hit.owner,o.hit.world,o.hit.deployment,o.hit.stage,o.hit.geometry,o.hit.packset,o.hit.source,o.hit.session,o.hit.marker,o.hit.site,o.hit.leave_count,o.hit.markerProof),'wrong independently signed edible hit chain');need(self.marker_journal.resolve("FOOD",q.site,q.marker,q.markerProof) is not None,'actual durable corrected marker source missing');hits.append(q)
  need(len(hits)==o.site.hits and hits[-1]==o.hit and all(o.site.minimum<=b.tick-a.tick<o.site.lease for a,b in zip(hits,hits[1:])) and o.before.last==hits[-2].tick and o.grade==1+sum(o.site.realm!=1 and o.site.window[0]<=b.tick-a.tick<=o.site.window[1] for a,b in zip(hits,hits[1:])),'exact prior edible rhythm changed')
  return r,o
 def start(self,host,s):
  r,o=self.row(s);held=self.shared.outstanding(s.owner);need(r[0]=='PREPARED' and held is not None and held[0]==s and held[1]=='started' and stable(host.native_corrected_food_inventory,s.owner,s.session)==(o.inventory_before,o.selected) and stable(host.exact_corrected_food_frozen,o,s) is True and stable(host.exact_corrected_native_food_hit,o.hit,o.site) is True and verify_hit(o.hit,stable(host.native_corrected_food_hit_wire,o.hit),self.hit_key),'exact shared native food STARTED scope')
  with self.tx():
   need(self.row(s)==(r,o) and self.node(o.site.key)==o.before and self.latest(s.owner)==(o.priorEvent,o.priorSharedRevision) and self.shared.outstanding(s.owner)==held,'changed edible source before dispatch');self.db.execute("UPDATE orders SET phase='STARTED',started=? WHERE nonce=?",(held[2],s.nonce))
  return o
 def durable(self,s):
  r,o=self.row(s);need(r[0] in ('COMMITTED','RELEASED') and type(r[3]) is int and type(r[4]) is int and r[3]<=r[4]<=min(r[3]+40,s.expires+40),'no durable native food payment')
  v=verify(o,s,r[4],Wire(r[5],r[6]),self.key);need((v.native_file,v.receipt)==r[7:9],'changed food native receipt');return v
 def recover(self,host,s):
  r,o=self.row(s)
  if r[0] in ('COMMITTED','RELEASED'):return self.durable(s)
  held=self.shared.outstanding(s.owner);need(r[0]=='STARTED' and held is not None and held[0]==s and held[1] in ('started','quarantined') and held[2]==r[3],'no actual food native dispatch')
  tick=stable(host.native_corrected_food_saved_tick,o);need(type(tick) is int and r[3]<=tick<=min(r[3]+40,s.expires+40),'wrong native food save tick')
  wire=stable(host.native_corrected_food_wire,o);v=verify(o,s,tick,wire,self.key)
  need(stable(host.native_corrected_food_inventory,s.owner,s.session)==(o.inventory_after,o.selected) and stable(host.exact_corrected_food_same_file_frozen,o,s,v.native_file) is True,'native food output not actually in durable player file')
  with self.tx():
   need(self.row(s)==(r,o) and self.node(o.site.key)==o.before and self.latest(s.owner)==(o.priorEvent,o.priorSharedRevision) and self.shared.outstanding(s.owner)==held,'changed edible source before commit');self.db.execute('UPDATE nodes SET head=? WHERE site=?',(canonical(asdict(o.after)),o.site.key));self.db.execute("UPDATE orders SET phase='COMMITTED',saved=?,raw=?,tag=?,file=?,receipt=? WHERE nonce=?",(tick,wire.raw,wire.tag,v.native_file,v.receipt,s.nonce))
  return v
 def release(self,s):
  r,o=self.row(s);v=self.durable(s);permit=self.shared.release_permit(s);need(permit is not None and permit.payload==canonical(dict(plan=s.body(),phase='SETTLED',tick=v.settled_tick,receipt=v.receipt)),'exact shared edible release absent')
  with self.tx():
   need(self.row(s)==(r,o),'changed food order during release');self.db.execute("UPDATE orders SET phase='RELEASED' WHERE nonce=?",(s.nonce,))
  return v
