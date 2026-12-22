"""Corrected starter material extraction, native paid wear + XP, earned stock."""
from corrected_starter_harvest_source import Book,Site
from corrected_resource_marker_journal import Journal as MarkerJournal
from corrected_starter_acquisition import Journal as IssueJournal,Cell,inventory_digest,commodity,MATS,tool_sha,uid,sh,h,canonical,need,stable,CorrectedOwnerFenceJournal,Plan,Settlement
from dataclasses import dataclass,asdict,replace
from hmac import digest,compare_digest
from hashlib import md5
from uuid import UUID
from pathlib import Path
from contextlib import contextmanager
import os,json,sqlite3
SCHEMA='origins/corrected-starter-harvest/1';HIT=SCHEMA+'/hit';WIRE=SCHEMA+'/native'
@dataclass(frozen=True)
class Head:
 owner:str;realm:int;serial:str;toolSha:str;issueSha:str;uses:int=12;xp:int=0;stock:tuple=(0,0,0);revision:int=0;prior:str|None=None
@dataclass(frozen=True)
class Hit:
 owner:str;world:str;deployment:str;session:str;event:str;site:str;marker:str;markerProof:str;serial:str;issueSha:str;toolSha:str;selected:int;uses:int;tick:int;leave:int
@dataclass(frozen=True)
class Node:
 due:int=0;owner:str|None=None;session:str|None=None;marker:str|None=None;serial:str|None=None;leave:int=0;events:tuple=();last:int=0;grade:int=1
@dataclass(frozen=True)
class Order:
 hit:Hit;site:Site;before:Head;after:Head;node:Node;nextNode:Node;grade:int;slot:int;inventoryBefore:tuple;inventoryAfter:tuple;hitSha:str
@dataclass(frozen=True)
class Wire:raw:bytes;tag:bytes
def event_id(book,q):return str(UUID(bytes=md5(f'{HIT}/{book.identity}/{q.owner}/{q.marker}/{q.site}/{q.tick}'.encode()).digest(),version=3))
def hit_fields(book,q):return dict(schema=HIT,source=book.identity,stage=book.sources.stage,geometry=book.sources.geometry,packset=book.sources.packset,**asdict(q))
def signed(domain,doc,w,key):
 need(type(w) is Wire and type(w.raw) is bytes and len(w.raw)<=8192 and type(w.tag) is bytes and len(w.tag)==32 and compare_digest(w.tag,digest(key,(domain+'\0').encode()+w.raw,'sha256')) and w.raw==canonical(doc),'exact independent signed native starter witness');return h(w.raw)
def valid(book,q):
 return type(q) is Hit and q.site in book.sites and all(uid(x) for x in (q.owner,q.world,q.deployment,q.session,q.event,q.marker,q.serial)) and len({q.owner,q.world,q.deployment,q.session,q.event,q.marker,q.serial})==7 and q.event==event_id(book,q) and all(sh(x) for x in (q.markerProof,q.issueSha,q.toolSha)) and type(q.selected) is int and 0<=q.selected<=8 and type(q.uses) is int and 3<=q.uses<=12 and type(q.tick) is int and 0<=q.tick<2**63-1000 and type(q.leave) is int and q.leave>=0
def transition(book,q,head,node,cells,proof):
 need(valid(book,q) and type(head) is Head and type(node) is Node and sh(proof),'actual exact corrected starter hit')
 site=book.sites[q.site];need((head.owner,head.realm,head.serial,head.toolSha,head.issueSha,head.uses)==(q.owner,site.realm,q.serial,q.toolSha,q.issueSha,q.uses) and head.toolSha==tool_sha(head.realm,head.owner,head.serial) and q.tick>=node.due,'exact actual paid tool/head and available stock')
 inventory_digest(cells);need(cells[q.selected]==Cell(head.toolSha,1,None,None) and sum(c.count for c in cells if c is not None and c.digest==head.toolSha)==1,'exact unique selected physically issued starter tool')
 if node.owner is not None and (q.tick-node.last>=100 or node.owner==q.owner and (node.session,node.marker,node.serial,node.leave)!=(q.session,q.marker,q.serial,q.leave)):node=Node(node.due)
 if node.owner is None:return Node(node.due,q.owner,q.session,q.marker,q.serial,q.leave,(q.event,),q.tick,1)
 need((node.owner,node.session,node.marker,node.serial,node.leave)==(q.owner,q.session,q.marker,q.serial,q.leave) and 6<=q.tick-node.last<100 and q.event not in node.events,'exclusive starter source, six tick cadence')
 grade=node.grade+(8<=q.tick-node.last<=14)
 if len(node.events)==1:return replace(node,events=(*node.events,q.event),last=q.tick,grade=grade)
 need(len(node.events)==2,'exact 3 native strikes')
 material=MATS[site.realm];unit=commodity(material,grade);stack=[i for i,c in enumerate(cells[:36]) if site.realm==3 and c is not None and (c.digest,c.key,c.grade)==(unit,material,grade) and c.count<64];free=[i for i,c in enumerate(cells[:36]) if c is None];need(stack or free,'full inventory: no stock, wear or XP');slot=(stack or free)[0]
 a=list(cells);a[slot]=Cell(unit,1 if cells[slot] is None else cells[slot].count+1,material,grade);stock=list(head.stock);stock[grade-1]+=1
 n=replace(head,uses=head.uses-3,xp=min(720,head.xp+site.award),stock=tuple(stock),revision=head.revision+1,prior=q.event)
 return Order(q,site,head,n,node,Node(q.tick+site.renew),grade,slot,cells,tuple(a),proof)
def fields(book,t,s,tick):
 q=t.hit;need(type(s) is Plan and s.valid() and (s.stage,s.geometry,s.packset,s.owner,s.world,s.deployment,s.session,s.nonce,s.lane)==(book.sources.stage,book.sources.geometry,book.sources.packset,q.owner,q.world,q.deployment,q.session,q.event,'HARVEST') and s.intent==h(canonical(asdict(t))) and s.observed<=q.tick<=tick<=q.tick+40,'exact corrected HARVEST owner intent')
 return dict(schema=WIRE,source=book.identity,stage=s.stage,geometry=s.geometry,packset=s.packset,world=q.world,deployment=q.deployment,owner=q.owner,session=q.session,nonce=q.event,site=q.site,realm=t.site.realm,marker=q.marker,markerProof=q.markerProof,serial=q.serial,toolSha=q.toolSha,issueSha=q.issueSha,hitSha=t.hitSha,hitTick=q.tick,tick=tick,selected=q.selected,slot=t.slot,grade=t.grade,usesBefore=t.before.uses,usesAfter=t.after.uses,xpBefore=t.before.xp,xpAfter=t.after.xp,stockBefore=t.before.stock,stockAfter=t.after.stock,priorNonce=t.before.prior or '',revision=t.after.revision,priorDue=t.node.due,nextDue=t.nextNode.due,inventoryBefore=inventory_digest(t.inventoryBefore),inventoryAfter=inventory_digest(t.inventoryAfter),sharedRevision=s.revision,fencePlanSha=h(canonical(s.body())),intent=s.intent)
def verify(book,t,s,tick,w,key):
 d=json.loads(w.raw);file=d.get('nativeFileSha');need(sh(file),'actual saved native file required');expected=fields(book,t,s,tick);expected['nativeFileSha']=file;signed(WIRE,expected,w,key);return Settlement(s,h(w.raw),file,tick)
def head_doc(d):return Head(**{**d,'stock':tuple(d['stock'])})
def node_doc(d):return Node(**{**d,'events':tuple(d['events'])})
def order_doc(book,raw):
 d=json.loads(raw);t=transition(book,Hit(**d['hit']),head_doc(d['before']),node_doc(d['node']),tuple(None if c is None else Cell(**c) for c in d['inventoryBefore']),d['hitSha']);need(type(t) is Order and canonical(asdict(t))==raw,'changed immutable starter harvest');return t
class Journal:
 def __init__(self,path,book,issue,shared,hit_key,native_key,*,marker_journal,create=False):
  need(type(book) is Book and type(issue) is IssueJournal and issue.shared is shared and issue.book.identity==book.issue.identity and type(shared) is CorrectedOwnerFenceJournal and all(type(k) is bytes and len(k)==32 and any(k) for k in (hit_key,native_key)) and type(marker_journal) is MarkerJournal and marker_journal.book.books["STARTER"].identity==book.identity and (marker_journal.scope[0],marker_journal.scope[1])==(shared.world,shared.deployment) and len({hit_key,native_key,issue.key,marker_journal.key,marker_journal.native,*shared.keys.values(),shared._coordinator})==len(shared.keys)+6,'exact corrected tool issuer + native harvest keys')
  self.book=book;self.marker_journal=marker_journal;self.issue=issue;self.shared=shared;self.hit_key=hit_key;self.native_key=native_key;p=Path(path).absolute();need(not p.is_symlink(),'no symlink')
  if create:fd=os.open(p,os.O_CREAT|os.O_EXCL|os.O_WRONLY,0o600);os.close(fd)
  need(p.is_file() and p.stat().st_nlink==1 and p.stat().st_mode&0o077==0,'private corrected stock');self.db=sqlite3.connect(p.as_uri()+'?mode=rw',uri=True,isolation_level=None,timeout=5);self.db.execute('PRAGMA journal_mode=DELETE');self.db.execute('PRAGMA synchronous=EXTRA')
  if create:
   with self.tx():
    self.db.execute('CREATE TABLE meta(scope TEXT,world TEXT,deployment TEXT,clock INTEGER)');self.db.execute('INSERT INTO meta VALUES(?,?,?,0)',(book.identity,shared.world,shared.deployment));self.db.execute('CREATE TABLE heads(owner TEXT PRIMARY KEY,head BLOB)');self.db.execute('CREATE TABLE nodes(site TEXT PRIMARY KEY,head BLOB)');self.db.executemany('INSERT INTO nodes VALUES(?,?)',[(k,canonical(asdict(Node()))) for k in sorted(book.sites)]);self.db.execute('CREATE TABLE hits(event TEXT PRIMARY KEY,doc BLOB,raw BLOB,tag BLOB)');self.db.execute('CREATE TABLE orders(nonce TEXT PRIMARY KEY,owner TEXT,site TEXT,doc BLOB,scope BLOB,phase TEXT,started INTEGER,saved INTEGER,raw BLOB,tag BLOB,file TEXT UNIQUE,receipt TEXT UNIQUE)');self.db.execute("CREATE UNIQUE INDEX one_site_pending ON orders(site) WHERE phase!='RELEASED'");self.db.execute("CREATE UNIQUE INDEX one_owner_pending ON orders(owner) WHERE phase!='RELEASED'")
   fd=os.open(p.parent,os.O_DIRECTORY);os.fsync(fd);os.close(fd)
  need(self.db.execute('SELECT scope,world,deployment FROM meta').fetchall()==[(book.identity,shared.world,shared.deployment)],'foreign corrected harvest journal')
 @contextmanager
 def tx(self):
  self.db.execute('BEGIN IMMEDIATE')
  try:yield;self.db.execute('COMMIT')
  except BaseException:self.db.execute('ROLLBACK');raise
 def close(self):self.db.close()
 def head(self,owner):
  r=self.db.execute('SELECT head FROM heads WHERE owner=?',(owner,)).fetchone()
  if r is None:return None
  v=head_doc(json.loads(r[0]));need(canonical(asdict(v))==r[0],'changed durable starter stock');return v
 def enroll(self,owner):
  c=self.issue.custody(owner);v=Head(owner,c['realm'],c['toolSerial'],c['toolUnitSHA'],c['toolIssueSHA'])
  with self.tx():need(self.head(owner) is None,'starter harvest already enrolled');self.db.execute('INSERT INTO heads VALUES(?,?)',(owner,canonical(asdict(v))))
 def node(self,key):return node_doc(json.loads(self.db.execute('SELECT head FROM nodes WHERE site=?',(key,)).fetchone()[0]))
 def preview(self,host,q,w):
  need(valid(self.book,q) and (q.world,q.deployment)==(self.shared.world,self.shared.deployment) and self.marker_journal.resolve("STARTER",q.site,q.marker,q.markerProof) is not None and stable(host.exact_corrected_starter_native_hit,q,self.book.identity) is True,'exact authenticated current direct hit, physically issued tool and durable native marker proof');sha=signed(HIT,hit_fields(self.book,q),w,self.hit_key);return transition(self.book,q,self.head(q.owner),self.node(q.site),stable(host.exact_starter_harvest_inventory,q),sha)
 def observe(self,host,q,w,s=None):
  node=self.node(q.site);t=self.preview(host,q,w)
  if type(t) is Order:fields(self.book,t,s,q.tick)
  else:need(s is None,'partial hit cannot acquire payout')
  with self.tx():
   need(self.node(q.site)==node and self.shared.outstanding(q.owner) is None and self.db.execute('SELECT clock FROM meta').fetchone()[0]<=q.tick and self.db.execute('SELECT 1 FROM hits WHERE event=?',(q.event,)).fetchone() is None and self.db.execute("SELECT 1 FROM orders WHERE phase!='RELEASED' AND (owner=? OR site=?)",(q.owner,q.site)).fetchone() is None,'stale/replayed/shared pending')
   self.db.execute('INSERT INTO hits VALUES(?,?,?,?)',(q.event,canonical(asdict(q)),w.raw,w.tag));self.db.execute('UPDATE meta SET clock=?',(q.tick,))
   if type(t) is Node:self.db.execute('UPDATE nodes SET head=? WHERE site=?',(canonical(asdict(t)),q.site))
   else:self.db.execute("INSERT INTO orders VALUES(?,?,?,?,?,'PREPARED',NULL,NULL,NULL,NULL,NULL,NULL)",(q.event,q.owner,q.site,canonical(asdict(t)),canonical(s.body())))
  return t
 def row(self,s):
  r=self.db.execute('SELECT phase,doc,scope,started,saved,raw,tag,file,receipt FROM orders WHERE nonce=?',(s.nonce,)).fetchone();need(r is not None and r[2]==canonical(s.body()),'exact corrected harvest order missing');t=order_doc(self.book,r[1]);fields(self.book,t,s,t.hit.tick);hits=[]
  for event in (*t.node.events,t.hit.event):
   row=self.db.execute('SELECT doc,raw,tag FROM hits WHERE event=?',(event,)).fetchone();need(row is not None,'prior signed native hit absent');q=Hit(**json.loads(row[0]));need(valid(self.book,q) and q.event==event and (q.owner,q.session,q.marker,q.site,q.serial,q.leave,q.issueSha,q.toolSha,q.uses,q.markerProof)==(t.hit.owner,t.hit.session,t.hit.marker,t.hit.site,t.hit.serial,t.hit.leave,t.hit.issueSha,t.hit.toolSha,t.hit.uses,t.hit.markerProof),'foreign native hit');sha=signed(HIT,hit_fields(self.book,q),Wire(row[1],row[2]),self.hit_key);need(self.marker_journal.resolve("STARTER",q.site,q.marker,q.markerProof) is not None,'actual durable corrected marker source missing');hits.append(q)
  need(len(hits)==3 and hits[-1]==t.hit and sha==t.hitSha and all(6<=b.tick-a.tick<100 for a,b in zip(hits,hits[1:])) and t.node.last==hits[1].tick and t.grade==1+sum(8<=b.tick-a.tick<=14 for a,b in zip(hits,hits[1:])),'actual three native strikes')
  return r,t
 def start(self,host,s):
  r,t=self.row(s);held=self.shared.outstanding(s.owner);need(r[0]=='PREPARED' and held is not None and held[0]==s and held[1]=='started' and stable(host.exact_corrected_starter_native_hit,t.hit,self.book.identity) is True and stable(host.exact_starter_harvest_inventory,t.hit)==t.inventoryBefore and stable(host.exact_starter_harvest_frozen,t,s) is True,'exact actual corrected starter HARVEST STARTED')
  with self.tx():need(self.row(s)==(r,t) and self.head(s.owner)==t.before and self.node(t.hit.site)==t.node,'changed native starter head');self.db.execute("UPDATE orders SET phase='STARTED',started=? WHERE nonce=?",(held[2],s.nonce))
  return t
 def durable(self,s):
  r,t=self.row(s);need(r[0] in ('COMMITTED','RELEASED') and type(r[3]) is int and type(r[4]) is int and r[3]<=r[4]<=r[3]+40,'durable actual starter material absent');v=verify(self.book,t,s,r[4],Wire(r[5],r[6]),self.native_key);need((v.native_file,v.receipt)==r[7:9],'changed exact native gathering proof');return v
 def recover(self,host,s):
  r,t=self.row(s)
  if r[0] in ('COMMITTED','RELEASED'):return self.durable(s)
  held=self.shared.outstanding(s.owner);need(r[0]=='STARTED' and held is not None and held[0]==s and held[1] in ('started','quarantined') and held[2]==r[3],'actual native dispatch missing')
  tick=stable(host.exact_starter_harvest_saved_tick,t);need(type(tick) is int and r[3]<=tick<=r[3]+40,'exact actual saved tick');w=stable(host.exact_starter_harvest_native_wire,t);v=verify(self.book,t,s,tick,w,self.native_key);need(stable(host.exact_starter_harvest_inventory,t.hit)==t.inventoryAfter and stable(host.exact_starter_harvest_same_file,t,s,v.native_file) is True,'actual resource, wear and XP same-file')
  with self.tx():need(self.row(s)==(r,t) and self.head(s.owner)==t.before and self.node(t.hit.site)==t.node and self.shared.outstanding(s.owner)==held,'changed native source');self.db.execute('UPDATE heads SET head=? WHERE owner=?',(canonical(asdict(t.after)),s.owner));self.db.execute('UPDATE nodes SET head=? WHERE site=?',(canonical(asdict(t.nextNode)),t.hit.site));self.db.execute("UPDATE orders SET phase='COMMITTED',saved=?,raw=?,tag=?,file=?,receipt=? WHERE nonce=?",(tick,w.raw,w.tag,v.native_file,v.receipt,s.nonce))
  return v
 def release(self,s):
  r,t=self.row(s);v=self.durable(s);p=self.shared.release_permit(s);need(p is not None and p.payload==canonical(dict(plan=s.body(),phase='SETTLED',tick=v.settled_tick,receipt=v.receipt)),'exact corrected shared HARVEST release')
  with self.tx():need(self.row(s)==(r,t),'changed release');self.db.execute("UPDATE orders SET phase='RELEASED' WHERE nonce=?",(s.nonce,))
  return v
 def custody(self,owner):
  c=self.issue.custody(owner);prior=Head(owner,c['realm'],c['toolSerial'],c['toolUnitSHA'],c['toolIssueSHA']);released=prior
  for raw, in self.db.execute("SELECT scope FROM orders WHERE owner=? AND phase IN ('COMMITTED','RELEASED') ORDER BY rowid",(owner,)):
   d=json.loads(raw);d.pop('schema');s=Plan(**d);r,t=self.row(s);v=self.durable(s);need(t.before==prior,'native wear/stock chain changed');prior=t.after;p=self.shared.release_permit(s)
   if p is not None:need(p.payload==canonical(dict(plan=s.body(),phase='SETTLED',tick=v.settled_tick,receipt=v.receipt)),'wrong shared release');released=prior
   else:need(self.shared.outstanding(owner) is not None and self.shared.outstanding(owner)[0]==s and prior==self.head(owner),'unreleased harvest outside shared fence')
  need(prior==self.head(owner),'native starter wear head differs');return released
