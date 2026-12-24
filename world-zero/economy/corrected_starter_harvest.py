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
SCHEMA='origins/corrected-starter-harvest/1';HIT=SCHEMA+'/hit';WIRE=SCHEMA+'/native';CONTINUATION='origins/corrected-starter-harvest-continuation/1/native';ROUTINE='origins/corrected-starter-harvest-routine-continuation/1/native'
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
class Continuation(Order):
 serviceProof:str;serviceFile:str;serviceTick:int;serviceWearBefore:int;serviceWearAfter:int;serviceRevision:int
@dataclass(frozen=True)
class RoutineContinuation(Continuation):
 serviceKind:str
@dataclass(frozen=True)
class Wire:raw:bytes;tag:bytes
def event_id(book,q):return str(UUID(bytes=md5(f'{HIT}/{book.identity}/{q.owner}/{q.marker}/{q.site}/{q.tick}'.encode()).digest(),version=3))
def hit_fields(book,q):return dict(schema=HIT,source=book.identity,stage=book.sources.stage,geometry=book.sources.geometry,packset=book.sources.packset,**asdict(q))
def signed(domain,doc,w,key):
 need(type(w) is Wire and type(w.raw) is bytes and len(w.raw)<=8192 and type(w.tag) is bytes and len(w.tag)==32 and compare_digest(w.tag,digest(key,(domain+'\0').encode()+w.raw,'sha256')) and w.raw==canonical(doc),'exact independent signed native starter witness');return h(w.raw)
def valid(book,q):
 return type(q) is Hit and q.site in book.sites and all(uid(x) for x in (q.owner,q.world,q.deployment,q.session,q.event,q.marker,q.serial)) and len({q.owner,q.world,q.deployment,q.session,q.event,q.marker,q.serial})==7 and q.event==event_id(book,q) and all(sh(x) for x in (q.markerProof,q.issueSha,q.toolSha)) and type(q.selected) is int and 0<=q.selected<=8 and type(q.uses) is int and 3<=q.uses<=12 and type(q.tick) is int and 0<=q.tick<2**63-1000 and type(q.leave) is int and q.leave>=0
def transition(book,q,head,node,cells,proof,service=None):
 need(valid(book,q) and type(head) is Head and type(node) is Node and sh(proof),'actual exact corrected starter hit')
 site=book.sites[q.site];need((head.owner,head.realm,head.serial,head.toolSha,head.issueSha,head.uses)==(q.owner,site.realm,q.serial,q.toolSha,q.issueSha,q.uses) and head.toolSha==tool_sha(head.realm,head.owner,head.serial) and q.tick>=node.due,'exact actual paid tool/head and available stock')
 if service is None:need(0<=head.revision<4 and head.uses==12-3*head.revision,'initial native harvest head only')
 else:
  need(type(service) is tuple and len(service) in (6,7) and all(sh(x) for x in service[:2]) and all(type(x) is int for x in service[2:6]) and 0<=service[2]<=q.tick and 1<=service[5]<2**31-4 and 0<=service[3]<service[4]<=12 and service[5]<=head.revision<service[5]+4 and head.uses==service[4]-3*(head.revision-service[5]) and (len(service)==6 and service[5]<=4 and service[3]==12-3*service[5] or len(service)==7 and service[6]=='ROUTINE' and service[5]>4),'exact repaired continued wear head')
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
 return Order(q,site,head,n,node,Node(q.tick+site.renew),grade,slot,cells,tuple(a),proof) if service is None else (Continuation if len(service)==6 else RoutineContinuation)(q,site,head,n,node,Node(q.tick+site.renew),grade,slot,cells,tuple(a),proof,*service)
def fields(book,t,s,tick):
 q=t.hit;need(type(s) is Plan and s.valid() and (s.stage,s.geometry,s.packset,s.owner,s.world,s.deployment,s.session,s.nonce,s.lane)==(book.sources.stage,book.sources.geometry,book.sources.packset,q.owner,q.world,q.deployment,q.session,q.event,'HARVEST') and s.intent==h(canonical(asdict(t))) and s.observed<=q.tick<=tick<=q.tick+40,'exact corrected HARVEST owner intent')
 doc=dict(schema=WIRE,source=book.identity,stage=s.stage,geometry=s.geometry,packset=s.packset,world=q.world,deployment=q.deployment,owner=q.owner,session=q.session,nonce=q.event,site=q.site,realm=t.site.realm,marker=q.marker,markerProof=q.markerProof,serial=q.serial,toolSha=q.toolSha,issueSha=q.issueSha,hitSha=t.hitSha,hitTick=q.tick,tick=tick,selected=q.selected,slot=t.slot,grade=t.grade,usesBefore=t.before.uses,usesAfter=t.after.uses,xpBefore=t.before.xp,xpAfter=t.after.xp,stockBefore=t.before.stock,stockAfter=t.after.stock,priorNonce=t.before.prior or '',revision=t.after.revision,priorDue=t.node.due,nextDue=t.nextNode.due,inventoryBefore=inventory_digest(t.inventoryBefore),inventoryAfter=inventory_digest(t.inventoryAfter),sharedRevision=s.revision,fencePlanSha=h(canonical(s.body())),intent=s.intent)
 if isinstance(t,Continuation):doc.update(schema=ROUTINE if type(t) is RoutineContinuation else CONTINUATION,serviceProof=t.serviceProof,serviceFile=t.serviceFile,serviceTick=t.serviceTick,serviceWearBefore=t.serviceWearBefore,serviceWearAfter=t.serviceWearAfter,serviceRevision=t.serviceRevision)
 if type(t) is RoutineContinuation:doc['serviceKind']=t.serviceKind
 return doc
def verify(book,t,s,tick,w,key):
 d=json.loads(w.raw);file=d.get('nativeFileSha');need(sh(file),'actual saved native file required');expected=fields(book,t,s,tick);expected['nativeFileSha']=file;signed(ROUTINE if type(t) is RoutineContinuation else CONTINUATION if type(t) is Continuation else WIRE,expected,w,key);return Settlement(s,h(w.raw),file,tick)
def head_doc(d):return Head(**{**d,'stock':tuple(d['stock'])})
def node_doc(d):return Node(**{**d,'events':tuple(d['events'])})
def order_doc(book,raw):
 d=json.loads(raw);service=tuple(d[k] for k in ('serviceProof','serviceFile','serviceTick','serviceWearBefore','serviceWearAfter','serviceRevision')) if 'serviceProof' in d else None
 if service is not None and 'serviceKind' in d:service=(*service,d['serviceKind'])
 t=transition(book,Hit(**d['hit']),head_doc(d['before']),node_doc(d['node']),tuple(None if c is None else Cell(**c) for c in d['inventoryBefore']),d['hitSha'],service);need(type(t) in (Order,Continuation,RoutineContinuation) and canonical(asdict(t))==raw,'changed immutable starter harvest');return t
class Journal:
 def __init__(self,path,book,issue,shared,hit_key,native_key,*,marker_journal,create=False):
  need(type(book) is Book and type(issue) is IssueJournal and issue.shared is shared and issue.book.identity==book.issue.identity and type(shared) is CorrectedOwnerFenceJournal and all(type(k) is bytes and len(k)==32 and any(k) for k in (hit_key,native_key)) and type(marker_journal) is MarkerJournal and marker_journal.book.books["STARTER"].identity==book.identity and (marker_journal.scope[0],marker_journal.scope[1])==(shared.world,shared.deployment) and len({hit_key,native_key,issue.key,marker_journal.key,marker_journal.native,*shared.keys.values(),shared._coordinator})==len(shared.keys)+6,'exact corrected tool issuer + native harvest keys')
  self.service_parts=None;self.recurring=None;self._edge_read=None;self.book=book;self.marker_journal=marker_journal;self.issue=issue;self.shared=shared;self.hit_key=hit_key;self.native_key=native_key;p=Path(path).absolute();need(not p.is_symlink(),'no symlink')
  if create:fd=os.open(p,os.O_CREAT|os.O_EXCL|os.O_WRONLY,0o600);os.close(fd)
  need(p.is_file() and p.stat().st_nlink==1 and p.stat().st_mode&0o077==0,'private corrected stock');self.db=sqlite3.connect(p.as_uri()+'?mode=rw',uri=True,isolation_level=None,timeout=5);self.db.execute('PRAGMA journal_mode=DELETE');self.db.execute('PRAGMA synchronous=EXTRA')
  if create:
   with self.tx():
    self.db.execute('CREATE TABLE meta(scope TEXT,world TEXT,deployment TEXT,clock INTEGER)');self.db.execute('INSERT INTO meta VALUES(?,?,?,0)',(book.identity,shared.world,shared.deployment));self.db.execute('CREATE TABLE heads(owner TEXT PRIMARY KEY,head BLOB)');self.db.execute('CREATE TABLE nodes(site TEXT PRIMARY KEY,head BLOB)');self.db.executemany('INSERT INTO nodes VALUES(?,?)',[(k,canonical(asdict(Node()))) for k in sorted(book.sites)]);self.db.execute('CREATE TABLE hits(event TEXT PRIMARY KEY,doc BLOB,raw BLOB,tag BLOB)');self.db.execute('CREATE TABLE orders(nonce TEXT PRIMARY KEY,owner TEXT,site TEXT,doc BLOB,scope BLOB,phase TEXT,started INTEGER,saved INTEGER,raw BLOB,tag BLOB,file TEXT UNIQUE,receipt TEXT UNIQUE)');self.db.execute("CREATE UNIQUE INDEX one_site_pending ON orders(site) WHERE phase!='RELEASED'");self.db.execute("CREATE UNIQUE INDEX one_owner_pending ON orders(owner) WHERE phase!='RELEASED'")
   fd=os.open(p.parent,os.O_DIRECTORY);os.fsync(fd);os.close(fd)
  need(self.db.execute('SELECT scope,world,deployment FROM meta').fetchall()==[(book.identity,shared.world,shared.deployment)],'foreign corrected harvest journal')
  with self.tx():
   self.db.execute('CREATE TABLE IF NOT EXISTS service_edges(owner PRIMARY KEY,serviceProof UNIQUE,headBefore,headAfter)')
   self.db.execute('CREATE TABLE IF NOT EXISTS routine_service_edges(owner,serviceProof UNIQUE,headBefore,headAfter,PRIMARY KEY(owner,serviceProof))')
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
 def attach_service_parts(self,parts):
  from corrected_starter_parts import Journal as PartJournal
  need(type(parts) is PartJournal and parts.harvest is self and parts.shared is self.shared,'exact first service source')
  self.service_parts=parts
 def attach_recurring(self,routine):
  from corrected_recurring_tool_repair import Journal as Routine
  need(type(routine) is Routine and routine.harvest is self and routine.shared is self.shared,'exact corrected recurring source');self.recurring=routine
 def _edge_read_stamp(self):
  # No cache across operations. Detect both same-connection changes and
  # independently committed writes/replaced files in every dependency used
  # by the exact signed repair-edge reconstruction.
  sources=(self,self.issue,self.shared,self.marker_journal,self.service_parts,self.recurring,
           self.service_parts.workshop if self.service_parts is not None else None)
  stamp=[]
  for source in sources:
   if source is None:stamp.append(None);continue
   db=source.db;files=[]
   for index,name,path in db.execute('PRAGMA database_list'):
    if not path:continue
    st=os.stat(path,follow_symlinks=False)
    files.append((index,name,path,st.st_dev,st.st_ino,st.st_size,st.st_mtime_ns,st.st_ctime_ns))
   stamp.append((id(source),id(db),db.total_changes,db.execute('PRAGMA data_version').fetchone()[0],tuple(files)))
  return tuple(stamp)
 @contextmanager
 def verified_edge_read(self,owner):
  if self._edge_read is not None:
   expected,stamp,_=self._edge_read
   need(expected==owner and stamp==self._edge_read_stamp(),'changed nested repair edge read source')
   yield
   need(stamp==self._edge_read_stamp(),'changed nested repair edge read source')
   return
  stamp=self._edge_read_stamp();edges=self._actual_edges(owner)
  need(stamp==self._edge_read_stamp(),'changed repair edge verification source')
  self._edge_read=(owner,stamp,edges)
  try:
   yield
   need(stamp==self._edge_read_stamp(),'changed scoped repair edge verification source')
  finally:self._edge_read=None
 def _edges(self,owner):
  if self._edge_read is not None:
   expected,stamp,edges=self._edge_read
   need(expected==owner and stamp==self._edge_read_stamp(),'changed scoped repair edge source')
   return edges
  return self._actual_edges(owner)
 def _actual_edges(self,owner):
  if self.service_parts is None:
   need(not self.shared.db.execute("SELECT 1 FROM owner_operation WHERE owner=? AND lane='FIELD_USE' AND state='settled'",(owner,)).fetchone(),'first service source unavailable')
   return ()
  first=self.service_parts.native_service_edge(owner)
  if self.recurring is None:
   need(not self.shared.db.execute("SELECT 1 FROM owner_operation WHERE owner=? AND lane='TOOL_REPAIR_USE' AND state='settled'",(owner,)).fetchone(),'routine service source unavailable')
   return () if first is None else (first,)
  later=self.recurring.released_edges(owner);need(first is not None or not later,'routine repairs require actual first service');return () if first is None else (first,*later)
 def _service(self,owner):
  edges=self._edges(owner);return None if not edges else edges[-1]
 def apply_first_service(self,owner):
  edges=self._edges(owner)
  if not edges:return None
  for service,prior,after in edges:
   table='service_edges' if len(service)==6 else 'routine_service_edges'
   with self.tx():
    row=self.db.execute('SELECT serviceProof,headBefore,headAfter FROM '+table+' WHERE owner=? AND serviceProof=?',(owner,service[0])).fetchone()
    expected=(service[0],canonical(asdict(prior)),canonical(asdict(after)))
    if row is not None:need(row==expected,'changed exact repaired head');continue
    need(self.head(owner)==prior and self.shared.outstanding(owner) is None,'only settled exact repair may advance corrected wear')
    self.db.execute('INSERT INTO '+table+' VALUES(?,?,?,?)',(owner,*expected));self.db.execute('UPDATE heads SET head=? WHERE owner=?',(expected[2],owner))
  return edges[-1][0]
 def preview(self,host,q,w):
  need(valid(self.book,q) and (q.world,q.deployment)==(self.shared.world,self.shared.deployment) and self.marker_journal.resolve("STARTER",q.site,q.marker,q.markerProof) is not None and stable(host.exact_corrected_starter_native_hit,q,self.book.identity) is True,'exact authenticated current direct hit, physically issued tool and durable native marker proof');sha=signed(HIT,hit_fields(self.book,q),w,self.hit_key);service=self.apply_first_service(q.owner);return transition(self.book,q,self.head(q.owner),self.node(q.site),stable(host.exact_starter_harvest_inventory,q),sha,service)
 def observe(self,host,q,w,s=None):
  node=self.node(q.site);t=self.preview(host,q,w)
  if type(t) in (Order,Continuation,RoutineContinuation):fields(self.book,t,s,q.tick)
  else:need(s is None,'partial hit cannot acquire payout')
  with self.tx():
   need(self.node(q.site)==node and self.shared.outstanding(q.owner) is None and self.db.execute('SELECT clock FROM meta').fetchone()[0]<=q.tick and self.db.execute('SELECT 1 FROM hits WHERE event=?',(q.event,)).fetchone() is None and self.db.execute("SELECT 1 FROM orders WHERE phase!='RELEASED' AND (owner=? OR site=?)",(q.owner,q.site)).fetchone() is None,'stale/replayed/shared pending')
   self.db.execute('INSERT INTO hits VALUES(?,?,?,?)',(q.event,canonical(asdict(q)),w.raw,w.tag));self.db.execute('UPDATE meta SET clock=?',(q.tick,))
   if type(t) is Node:self.db.execute('UPDATE nodes SET head=? WHERE site=?',(canonical(asdict(t)),q.site))
   else:self.db.execute("INSERT INTO orders VALUES(?,?,?,?,?,'PREPARED',NULL,NULL,NULL,NULL,NULL,NULL)",(q.event,q.owner,q.site,canonical(asdict(t)),canonical(s.body())))
  return t
 def row(self,s):
  r=self.db.execute('SELECT phase,doc,scope,started,saved,raw,tag,file,receipt FROM orders WHERE nonce=?',(s.nonce,)).fetchone();need(r is not None and r[2]==canonical(s.body()),'exact corrected harvest order missing');t=order_doc(self.book,r[1]);fields(self.book,t,s,t.hit.tick);hits=[]
  if isinstance(t,Continuation):
   service=(t.serviceProof,t.serviceFile,t.serviceTick,t.serviceWearBefore,t.serviceWearAfter,t.serviceRevision)
   if type(t) is RoutineContinuation:service=(*service,t.serviceKind)
   edges=[e for e in self._edges(s.owner) if e[0]==service];need(len(edges)==1 and t.before.revision>=edges[0][2].revision,'exact native repair continuation')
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
 def _custody(self,owner,before_tick=None):
  c=self.issue.custody(owner);prior=Head(owner,c['realm'],c['toolSerial'],c['toolUnitSHA'],c['toolIssueSHA']);released=prior
  edges=() if before_tick is not None else self._edges(owner)
  applied=set()
  for raw, in self.db.execute("SELECT scope FROM orders WHERE owner=? AND phase IN ('COMMITTED','RELEASED') ORDER BY rowid",(owner,)):
   d=json.loads(raw);d.pop('schema');s=Plan(**d);r=self.db.execute('SELECT saved FROM orders WHERE nonce=?',(s.nonce,)).fetchone()
   if before_tick is not None and r[0]>=before_tick:continue
   r,t=self.row(s);v=self.durable(s)
   if isinstance(t,Continuation) and t.serviceProof not in applied:
    e=[x for x in edges if x[0][0]==t.serviceProof];need(len(e)==1 and prior==e[0][1] and released==prior,'exact repair predecessor missing');prior=e[0][2];released=prior;applied.add(t.serviceProof)
   need(t.before==prior,'native wear/stock chain changed');prior=t.after;p=self.shared.release_permit(s)
   if p is not None:need(p.payload==canonical(dict(plan=s.body(),phase='SETTLED',tick=v.settled_tick,receipt=v.receipt)),'wrong shared release');released=prior
   else:need(self.shared.outstanding(owner) is not None and self.shared.outstanding(owner)[0]==s and prior==self.head(owner),'unreleased harvest outside shared fence')
  for edge in edges:
   if edge[0][0] in applied:continue
   need(prior==edge[1] and released==prior,'exact repair head changed')
   table='service_edges' if len(edge[0])==6 else 'routine_service_edges';row=self.db.execute('SELECT serviceProof FROM '+table+' WHERE owner=? AND serviceProof=?',(owner,edge[0][0])).fetchone()
   if row is not None:need(row[0]==edge[0][0],'changed stored repair');prior=edge[2];released=prior;applied.add(edge[0][0])
  if before_tick is None:need(prior==self.head(owner),'native starter wear head differs')
  return released
 def custody_before(self,owner,tick):
  need(type(tick) is int and tick>=0,'actual service saved tick')
  return self._custody(owner,tick)
 def custody(self,owner):
  with self.verified_edge_read(owner):return self._custody(owner)
