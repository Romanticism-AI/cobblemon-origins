"""OFF exact corrected Woodland commercial Frostiron economy. Fresh receipt domain, no old issuer migration."""
from dataclasses import dataclass,asdict,replace
from pathlib import Path
from contextlib import contextmanager
from hmac import digest,compare_digest
from bisect import bisect_right
from uuid import UUID
from hashlib import md5
import os,json,sqlite3
from corrected_frostiron_source import *
from corrected_owner_fence import CorrectedOwnerFenceJournal as OwnerFenceJournal,Plan as SharedPlan,Settlement
from iceglass_slot_plan import Cell,InventorySlots,build,snapshot_sha
from final_gather_profession_progress import CURVE
from corrected_workshop_paid import CURVE as SMITH_CURVE
from final_gather_xp_journal import stable
DOMAIN='origins/corrected-frostiron-paid/1';OBS=DOMAIN+'/observation';NATIVE=DOMAIN+'/native'
LANES={'issue':'FROSTIRON_TOOL','harvest':'FROSTIRON_HARVEST','smelt':'FROSTIRON_FORGE','repair':'FROSTIRON_FORGE','recovery':'FROSTIRON_FORGE'}
@dataclass(frozen=True)
class Seat:
 owner:str;world:str;deployment:str;session:str;nonce:str;serial:str;tick:int;action:str;grade:int;marker:str|None;leave:int;level:int;minerXP:int;smithXP:int;qualification:tuple;authProof:str
 def valid(self):
  return all(uid(x) for x in (self.owner,self.world,self.deployment,self.session,self.nonce,self.serial)) and len({self.owner,self.world,self.deployment,self.session,self.nonce,self.serial})==6 and type(self.tick) is int and 0<=self.tick<2**63-1000 and self.action in LANES and type(self.grade) is int and 1<=self.grade<=3 and (uid(self.marker) if self.action=='harvest' else self.marker is None) and type(self.leave) is int and self.leave>=0 and type(self.level) is int and 6<=self.level<=10 and type(self.minerXP) is int and 0<=self.minerXP<=720 and type(self.smithXP) is int and 0<=self.smithXP<=576 and type(self.qualification) is tuple and len(self.qualification)==3 and len(set(self.qualification))==3 and all(sh(x) for x in (*self.qualification,self.authProof))
@dataclass(frozen=True)
class Head:
 owner:str;serial:str;qualification:tuple;uses:int=18;credits:tuple=(0,0,0,0,0,0);miner:int=0;smith:int=0;revision:int=1;last:str|None=None
@dataclass(frozen=True)
class Node:
 due:int=0;actor:str|None=None;session:str|None=None;serial:str|None=None;marker:str|None=None;leave:int=0;hits:tuple=();last:int=0;grade:int=1
@dataclass(frozen=True)
class Proposal:
 seat:Seat;before:Head|None;after:Head;beforeNode:Node;afterNode:Node;projection:object;proof:str;minerAward:int;smithAward:int
@dataclass(frozen=True)
class Wire:raw:bytes;tag:bytes
def signed(domain,fields,w,key):
 need(type(w) is Wire and type(w.raw) is bytes and len(w.raw)<=65536 and type(w.tag) is bytes and len(w.tag)==32 and canonical(fields)==w.raw and compare_digest(w.tag,digest(key,(domain+'\0').encode()+w.raw,'sha256')),'exact independent commercial witness')
 return h(w.raw)
def seat_fields(book,q):return dict(schema=OBS,source=book.identity,**asdict(q))
def transition(q,head,node,before,proof):
 need(q.valid() and type(before) is InventorySlots and (before.owner,before.session,before.world)==(q.owner,q.session,q.world) and sh(proof),'exact current commercial observation')
 need(type(node) is Node and (head is None if q.action=='issue' else type(head) is Head and (head.owner,head.serial,head.qualification)==(q.owner,q.serial,q.qualification)),'no historical or foreign commercial issuer')
 need(head is None or q.minerXP>=head.miner and q.smithXP>=head.smith,'profile cannot omit already earned commercial XP');need(bisect_right(CURVE,q.minerXP)>=4 and (q.action in ('issue','harvest') or bisect_right(SMITH_CURVE,q.smithXP)>=3),'candidate commercial Miner rank4 / Blacksmith rank3 requirements')
 need(before.revision==(0 if head is None else head.revision),'exact commercial inventory revision matches local paid head');stock=tuple(sum(c.count for c in before.cells[:36] if c is not None and c.material==k) for k in range(6));out=list(stock);free=[i for i,c in enumerate(before.cells[:36]) if c is None];grade=q.grade;old=0 if head is None else head.uses;new=old;nextNode=node;awardM=awardS=0
 credits=[0]*6 if head is None else list(head.credits);oldStock=tuple(credits);slot=None
 need(all(a<=b for a,b in zip(oldStock,stock)),'earned commercial credits must remain in exact inventory; no external/training substitution')
 if q.action=='issue':
  need(oldStock==stock and q.grade==1 and free,'fresh earned issue needs empty inventory slot and zero commercial stock');new=18;slot=free[0]
 elif q.action=='harvest':
  need(old>=3 and q.tick>=node.due and q.grade==1,'exact paid commercial face and available wear')
  if node.actor is not None and (q.tick-node.last>=100 or (node.actor==q.owner and (node.session,node.marker,node.serial,node.leave)!=(q.session,q.marker,q.serial,q.leave))):node=Node(node.due)
  if node.actor is None:return Node(node.due,q.owner,q.session,q.serial,q.marker,q.leave,(q.nonce,),q.tick,1)
  need((node.actor,node.session,node.serial,node.marker,node.leave)==(q.owner,q.session,q.serial,q.marker,q.leave) and 6<=q.tick-node.last<100 and q.nonce not in node.hits,'exclusive direct commercial strike')
  grade=node.grade+(8<=q.tick-node.last<=14)
  if len(node.hits)==1:return replace(node,hits=(*node.hits,q.nonce),last=q.tick,grade=grade)
  need(len(node.hits)==2 and free,'third hit needs prior two direct hits and preexisting free slot')
  slot=free[0];out[grade-1]+=1;credits[grade-1]+=1;new=old-3;nextNode=Node(q.tick+800);awardM=min(9,720-q.minerXP)
 elif q.action=='smelt':
  need(free and credits[grade-1]>=2,'two earned exact-grade ore and preexisting output slot');slot=free[0];out[grade-1]-=2;out[grade+2]+=1;credits[grade-1]-=2;credits[grade+2]+=1;awardS=min(12,576-q.smithXP)
 elif q.action=='repair':
  need(old<18 and credits[grade+2]>=1,'earned exact same-grade ingot and worn Moraine Pick');out[grade+2]-=1;credits[grade+2]-=1;new=min(18,old+6+2*grade);awardS=min(12,576-q.smithXP)
 else:
  need(old<3 and grade==1 and free and sum(credits[:3])>=2,'earned mixed recovery only below three uses');slot=free[0];take=2
  # Native pure projection debits least *inventory* grade. Refuse if unearned
  # inventory could alter the eligible grade, never promote supervised ore.
  for k in range(3):
   n=min(take,stock[k]);need(credits[k]>=n,'foreign commercial stock cannot displace earned recovery');out[k]-=n;credits[k]-=n;take-=n
  out[3]+=1;credits[3]+=1;awardS=min(12,576-q.smithXP)
 o=Order(q.nonce,q.owner,q.session,q.world,q.tick,1,q.action,q.serial,before.revision,stock,tuple(out),old,new,slot,q.marker)
 projection=build(o,before);after=Head(q.owner,q.serial,q.qualification,new,tuple(credits),min(720,(0 if head is None else head.miner)+awardM),min(576,(0 if head is None else head.smith)+awardS),1 if head is None else head.revision+1,q.nonce)
 return Proposal(q,head,after,node,nextNode,projection,proof,awardM,awardS)
def fields(book,t,s,tick):
 q=t.seat;need(type(s) is SharedPlan and s.valid() and (s.stage,s.geometry,s.packset)==(book.stage,book.geometry,book.packset) and (s.owner,s.world,s.deployment,s.session,s.nonce,s.lane)==(q.owner,q.world,q.deployment,q.session,q.nonce,LANES[q.action]) and s.intent==h(canonical(asdict(t))) and s.observed<=q.tick<=tick<=q.tick+40,'exact commercial owner-lane intent')
 return dict(schema=NATIVE,source=book.identity,orderSha=s.intent,sharedPlanSha=h(canonical(s.body())),tick=tick,owner=q.owner,nonce=q.nonce,serial=q.serial,action=q.action,inventoryBefore=t.projection.before_sha256,inventoryAfter=t.projection.after_sha256,edited=t.projection.edited,wearBefore=t.projection.order.old_uses,wearAfter=t.after.uses,creditsBefore=(0,)*6 if t.before is None else t.before.credits,creditsAfter=t.after.credits,minerAward=t.minerAward,smithAward=t.smithAward,profileMinerBefore=q.minerXP,profileMinerAfter=q.minerXP+t.minerAward,profileSmithBefore=q.smithXP,profileSmithAfter=q.smithXP+t.smithAward,revision=t.after.revision,priorNonce=None if t.before is None else t.before.last)
def verify(book,t,s,tick,w,key):
 d=json.loads(w.raw);file=d.get('nativeFileSha');need(sh(file),'exact actual same-player-file hash');expected=fields(book,t,s,tick);expected['nativeFileSha']=file;signed(NATIVE,expected,w,key);return Settlement(s,h(w.raw),file,tick)
def decode_head(v):return None if v is None else Head(**{**v,'qualification':tuple(v['qualification']),'credits':tuple(v['credits'])})
def decode_node(v):return Node(**{**v,'hits':tuple(v['hits'])})
def decode_seat(v):return Seat(**{**v,'qualification':tuple(v['qualification'])})
def decode_slots(v):
 cells=tuple(None if c is None else Cell(c['unit_digest'],c['count'],c['material'],None if c['commercial_tool'] is None else Tool(**c['commercial_tool'])) for c in v['cells'])
 return InventorySlots(**{**v,'cells':cells})
def decode_order(raw):
 d=json.loads(raw);q=decode_seat(d['seat']);head=decode_head(d['before']);node=decode_node(d['beforeNode']);t=transition(q,head,node,decode_slots(d['projection']['before']),d['proof']);need(type(t) is Proposal and canonical(asdict(t))==raw,'changed immutable actual Frostiron proposal');return t
class Journal:
 def __init__(self,path,book,shared,obs_key,native_key,*,progress,create=False):
  need(type(book) is Book and type(shared) is OwnerFenceJournal and (book.stage,book.geometry,book.packset)==(shared.stage,shared.geometry,shared.packset) and all(type(k) is bytes and len(k)==32 and any(k) for k in (obs_key,native_key)) and len({obs_key,native_key,*shared.keys.values(),shared._coordinator})==len(shared.keys)+3,'distinct exact commercial keys')
  from corrected_profession_aggregation import CommercialRanks
  need(type(progress) is CommercialRanks and progress.shared is shared,'exact read-only corrected profession source required')
  self.progress=progress;self.brace=None;self.signature=None;self.qualification=None;self.book=book;self.shared=shared;self.obs_key=obs_key;self.native_key=native_key;path=Path(path).absolute();need(not path.is_symlink(),'no journal symlink')
  if create:fd=os.open(path,os.O_CREAT|os.O_EXCL|os.O_WRONLY,0o600);os.close(fd)
  need(path.is_file() and path.stat().st_nlink==1 and path.stat().st_mode&0o077==0,'private exact journal')
  self.db=sqlite3.connect(path.as_uri()+'?mode=rw',uri=True,isolation_level=None,timeout=5);self.db.execute('PRAGMA journal_mode=DELETE');self.db.execute('PRAGMA synchronous=EXTRA')
  if create:
   with self.tx():
    self.db.execute('CREATE TABLE meta(scope TEXT,world TEXT,deployment TEXT,clock INTEGER,node BLOB)');self.db.execute('INSERT INTO meta VALUES(?,?,?,0,?)',(book.identity,shared.world,shared.deployment,canonical(asdict(Node()))))
    self.db.execute('CREATE TABLE owners(owner TEXT PRIMARY KEY,serial TEXT UNIQUE,head BLOB)');self.db.execute('CREATE TABLE qualifications(proof TEXT PRIMARY KEY,owner TEXT NOT NULL)')
    self.db.execute('CREATE TABLE witnesses(nonce TEXT PRIMARY KEY,raw BLOB,tag BLOB)')
    self.db.execute('CREATE TABLE orders(nonce TEXT PRIMARY KEY,owner TEXT,phase TEXT,document BLOB,scope BLOB,started INTEGER,saved INTEGER,native BLOB,tag BLOB,file TEXT UNIQUE,receipt TEXT UNIQUE)')
    self.db.execute("CREATE UNIQUE INDEX ownerPending ON orders(owner) WHERE phase!='RELEASED'")
   fd=os.open(path.parent,os.O_DIRECTORY);os.fsync(fd);os.close(fd)
  need(self.db.execute('SELECT scope,world,deployment FROM meta').fetchall()==[(book.identity,shared.world,shared.deployment)],'foreign/historical Frostiron journal')
 @contextmanager
 def tx(self):
  self.db.execute('BEGIN IMMEDIATE')
  try:yield;self.db.execute('COMMIT')
  except BaseException:self.db.execute('ROLLBACK');raise
 def close(self):self.db.close()
 def node(self):return decode_node(json.loads(self.db.execute('SELECT node FROM meta').fetchone()[0]))
 def current(self,owner):
  r=self.db.execute('SELECT head FROM owners WHERE owner=?',(owner,)).fetchone();return None if r is None else decode_head(json.loads(r[0]))
 def attach_signature(self,signature):
  from corrected_signature_material_edges import attach
  self.signature=attach(signature,self.shared)
 def _signature_edges(self,owner):
  if self.signature is None:
   need(not self.shared.db.execute("SELECT 1 FROM owner_operation WHERE owner=? AND lane='SIGNATURE_CRAFT' AND state='settled'",(owner,)).fetchone(),'missing independently settled signature ingot source')
   return ()
  from corrected_signature_material_edges import released
  return released(self.signature,self.shared,owner)
 def _commercial_spends(self,owner):
  rows=[(p,t.request.grade,1,v.receipt) for p,t,v in self._brace_edges(owner)]
  for p,receipt,debits in self._signature_edges(owner):
   rows.extend((p,g,n,receipt) for k,g,n in debits if k=='frostiron_ingot')
  return tuple(sorted(rows,key=lambda x:x[0].revision))
 def attach_qualification(self,qualification):
  from corrected_frostiron_qualification import Journal
  need(type(qualification)is Journal and qualification.shared is self.shared and qualification.book.identity==self.book.identity and qualification.key not in (self.obs_key,self.native_key),'distinct actual shelf qualification source');self.qualification=qualification
 def exact_qualification(self,q):
  return self.qualification is None or self.qualification.qualifications(q.owner)==q.qualification # detached legacy fixture only; actual active host must attach
 def attach_brace(self,brace):
  from corrected_frostiron_brace import Journal as Brace
  need(type(brace)is Brace and brace.commercial is self and brace.shared is self.shared,'one exact corrected commercial Brace source');self.brace=brace
 def _brace_edges(self,owner):
  if self.brace is None:
   need(not self.shared.db.execute("SELECT 1 FROM owner_operation WHERE owner=? AND lane='FROSTIRON_BRACE' AND state='settled'",(owner,)).fetchone(),'missing exact paid Brace source')
   return ()
  return self.brace.released(owner)
 def _after_braces(self,head,edges,lower,upper=None):
  # Backward pure fixture accepts exact Brace edge tuple; production normalized here.
  for edge in edges:
   if len(edge)==3:p,t,v=edge;g=t.request.grade;n=1
   else:p,g,n,_=edge
   if p.revision<=lower or upper is not None and p.revision>=upper:continue
   need(head is not None and head.owner==p.owner,'Brace before earned commercial tool')
   c=list(head.credits);need(c[g+2]>=n,'commercial material spent unavailable grade');c[g+2]-=n;head=replace(head,credits=tuple(c))
  return head
 def effective_current(self,owner):
  head=self.current(owner);edges=self._commercial_spends(owner)
  if head is None:need(not edges,'missing commercial owner');return None
  row=self.shared.db.execute("SELECT revision FROM owner_operation WHERE nonce=? AND owner=?",(head.last,owner)).fetchone();need(row is not None,'exact last commercial shared revision');return self._after_braces(head,edges,row[0])
 def paid_ingot(self,owner,grade):
  need(type(grade)is int and grade in (1,2,3),'exact commercial ingot grade')
  self.earned(owner);head=self.effective_current(owner);need(head is not None and head.credits[grade+2]>=1,'paid exact grade Frostiron Ingot unavailable')
  # A commercial recovery is Q1 but canonical Brace requires same-grade normal smelt.
  normal=0;spent=0;trace=[]
  for raw, in self.db.execute("SELECT scope FROM orders WHERE owner=? AND phase IN ('COMMITTED','RELEASED') ORDER BY rowid",(owner,)):
   d=json.loads(raw);d.pop('schema');p=SharedPlan(**d);r,t=self.row(p);v=self.durable(p)
   if self.shared.release_permit(p) is None:continue
   if t.seat.action=='smelt' and t.seat.grade==grade:normal+=1
   if t.seat.action=='repair' and t.seat.grade==grade:spent+=1
   trace.append((p.nonce,v.receipt,t.seat.action,t.seat.grade))
  edges=self._commercial_spends(owner);spent+=sum(n for _,g,n,_ in edges if g==grade)
  need(normal>spent,'commercial recovery/training Ingot cannot fund Brace; all normal smelt credits consumed')
  return h(canonical(dict(source=self.book.identity,owner=owner,grade=grade,head=asdict(head),native=trace,external=[(p.nonce,g,n,proof) for p,g,n,proof in edges])))
 def preview(self,host,q,w):
  need(type(q) is Seat and q.valid() and (q.world,q.deployment)==(self.shared.world,self.shared.deployment) and self.exact_qualification(q) and stable(host.exact_commercial_profile_and_native_source,q,self.book.identity) is True,'actual authenticated exact commercial scope, three unique shelf work receipts and ranks')
  need((q.minerXP,q.smithXP)==self.progress.commercial_xp(q.owner,self),'signed commercial ranks differ from independently settled profession sources')
  sha=signed(OBS,seat_fields(self.book,q),w,self.obs_key);return transition(q,self.effective_current(q.owner),self.node(),stable(host.exact_commercial_slots,q),sha)
 def observe(self,host,q,w,s=None):
  node=self.node();t=self.preview(host,q,w)
  if type(t) is Proposal:fields(self.book,t,s,q.tick)
  else:need(s is None,'partial hit cannot issue')
  with self.tx():
   need(self.node()==node and self.shared.outstanding(q.owner) is None and self.db.execute('SELECT clock FROM meta').fetchone()[0]<=q.tick and self.db.execute('SELECT 1 FROM witnesses WHERE nonce=?',(q.nonce,)).fetchone() is None,'replay or stale clock')
   if q.action=='issue':need(self.db.execute('SELECT 1 FROM owners WHERE serial=?',(q.serial,)).fetchone() is None and all(self.db.execute('SELECT 1 FROM qualifications WHERE proof=?',(p,)).fetchone() is None for p in q.qualification) and not any(decode_order(raw).seat.action=='issue' and (q.serial==decode_order(raw).seat.serial or set(q.qualification)&set(decode_order(raw).seat.qualification)) for raw, in self.db.execute("SELECT document FROM orders WHERE phase!='RELEASED'")),'duplicate native paid qualification or serial')
   if q.action=='harvest':need(not any(decode_order(raw).seat.action=='harvest' for raw, in self.db.execute("SELECT document FROM orders WHERE phase!='RELEASED'")),'commercial stock prior payout pending')
   self.db.execute('INSERT INTO witnesses VALUES(?,?,?)',(q.nonce,w.raw,w.tag));self.db.execute('UPDATE meta SET clock=?',(q.tick,))
   if type(t) is Node:self.db.execute('UPDATE meta SET node=?',(canonical(asdict(t)),))
   else:self.db.execute("INSERT INTO orders VALUES(?,?,'PREPARED',?,?,NULL,NULL,NULL,NULL,NULL,NULL)",(q.nonce,q.owner,canonical(asdict(t)),canonical(s.body())))
  return t
 def row(self,s):
  r=self.db.execute('SELECT phase,document,scope,started,saved,native,tag,file,receipt FROM orders WHERE nonce=?',(s.nonce,)).fetchone();need(r is not None and r[2]==canonical(s.body()),'exact intended Frostiron transaction');t=decode_order(r[1]);fields(self.book,t,s,t.seat.tick)
  hits=[]
  for nonce in (*t.beforeNode.hits,t.seat.nonce) if t.seat.action=='harvest' else (t.seat.nonce,):
   v=self.db.execute('SELECT raw,tag FROM witnesses WHERE nonce=?',(nonce,)).fetchone();need(v is not None,'missing independent commercial observation');d=json.loads(v[0]);d.pop('schema');d.pop('source');q=decode_seat(d);need(q.valid() and q.nonce==nonce,'invalid native commercial request');sha=signed(OBS,seat_fields(self.book,q),Wire(*v),self.obs_key);hits.append(q)
  need(hits[-1]==t.seat and sha==t.proof,'altered commercial receipt source')
  if t.seat.action=='harvest':need(len(hits)==3 and all((a.owner,a.session,a.marker,a.serial,a.leave,a.action)==(t.seat.owner,t.seat.session,t.seat.marker,t.seat.serial,t.seat.leave,'harvest') for a in hits) and all(6<=b.tick-a.tick<100 for a,b in zip(hits,hits[1:])) and t.beforeNode.last==hits[1].tick and t.beforeNode.grade==1+(8<=hits[1].tick-hits[0].tick<=14),'exact native direct strike chain')
  return r,t
 def start(self,host,s):
  r,t=self.row(s);held=self.shared.outstanding(s.owner);need(r[0]=='PREPARED' and held is not None and held[0]==s and held[1]=='started' and (t.seat.minerXP,t.seat.smithXP)==self.progress.commercial_xp(s.owner,self) and self.exact_qualification(t.seat) and stable(host.exact_commercial_profile_and_native_source,t.seat,self.book.identity) is True and stable(host.exact_commercial_frozen,t,s) is True and stable(host.exact_commercial_slots,t.seat)==t.projection.before,'actual shared native STARTED and prior full inventory')
  with self.tx():
   need(self.row(s)==(r,t) and self.effective_current(s.owner)==t.before and (t.seat.action!='harvest' or self.node()==t.beforeNode),'changed before native STARTED');self.db.execute("UPDATE orders SET phase='STARTED',started=? WHERE nonce=?",(held[2],s.nonce))
  return t
 def durable(self,s):
  r,t=self.row(s);need(r[0] in ('COMMITTED','RELEASED') and type(r[3]) is int and type(r[4]) is int and r[3]<=r[4]<=r[3]+40,'durable actual Frostiron native proof absent');v=verify(self.book,t,s,r[4],Wire(r[5],r[6]),self.native_key);need((v.native_file,v.receipt)==r[7:9],'changed native Frostiron proof');return v
 def recover(self,host,s):
  r,t=self.row(s)
  if r[0] in ('COMMITTED','RELEASED'):return self.durable(s)
  held=self.shared.outstanding(s.owner);need(r[0]=='STARTED' and held is not None and held[0]==s and held[1] in ('started','quarantined') and held[2]==r[3],'no native dispatch')
  tick=stable(host.exact_commercial_saved_tick,t);need(type(tick) is int and r[3]<=tick<=r[3]+40,'exact saved time');w=stable(host.exact_commercial_native_wire,t);v=verify(self.book,t,s,tick,w,self.native_key)
  need(stable(host.exact_commercial_slots,t.seat)==t.projection.after and stable(host.exact_commercial_same_file_frozen,t,s,v.native_file) is True,'actual same-file tool, stock, XP and native receipt')
  with self.tx():
   need(self.row(s)==(r,t) and self.effective_current(s.owner)==t.before and self.shared.outstanding(s.owner)==held and (t.seat.action!='harvest' or self.node()==t.beforeNode),'changed actual current head')
   if t.seat.action=='harvest':self.db.execute('UPDATE meta SET node=?',(canonical(asdict(t.afterNode)),))
   if t.before is None:
    self.db.execute('INSERT INTO owners VALUES(?,?,?)',(s.owner,t.seat.serial,canonical(asdict(t.after))))
    for proof in t.seat.qualification:self.db.execute('INSERT INTO qualifications VALUES(?,?)',(proof,s.owner))
   else:self.db.execute('UPDATE owners SET head=? WHERE owner=?',(canonical(asdict(t.after)),s.owner))
   self.db.execute("UPDATE orders SET phase='COMMITTED',saved=?,native=?,tag=?,file=?,receipt=? WHERE nonce=?",(tick,w.raw,w.tag,v.native_file,v.receipt,s.nonce))
  return v
 def release(self,s):
  r,t=self.row(s);v=self.durable(s);p=self.shared.release_permit(s);need(p is not None and p.payload==canonical(dict(plan=s.body(),phase='SETTLED',tick=v.settled_tick,receipt=v.receipt)),'exact lane shared release')
  with self.tx():need(self.row(s)==(r,t),'changed release');self.db.execute("UPDATE orders SET phase='RELEASED' WHERE nonce=?",(s.nonce,))
  return v

 def earned(self,owner):
  """Read only fully released native XP. No alternate profile setter."""
  prior=None;paid=None;released=set();edges=self._commercial_spends(owner);last_revision=0
  for raw, in self.db.execute("SELECT scope FROM orders WHERE owner=? AND phase IN ('COMMITTED','RELEASED') ORDER BY rowid",(owner,)):
   d=json.loads(raw);d.pop('schema');s=SharedPlan(**d);r,t=self.row(s);v=self.durable(s);prior=self._after_braces(prior,edges,last_revision,s.revision);last_revision=s.revision;need(t.before==prior,'changed commercial head without prior native receipt');prior=t.after;p=self.shared.release_permit(s)
   if p is not None:
    need(p.payload==canonical(dict(plan=s.body(),phase='SETTLED',tick=v.settled_tick,receipt=v.receipt)),'wrong exact commercial owner release');paid=prior;released.add(s.nonce)
   else:need(self.shared.outstanding(owner) is not None and self.shared.outstanding(owner)[0]==s and prior==self.current(owner),'unreleased head outside exact native fence')
  outer={n for n, in self.shared.db.execute("SELECT nonce FROM owner_operation WHERE owner=? AND lane IN ('FROSTIRON_TOOL','FROSTIRON_HARVEST','FROSTIRON_FORGE') AND state='settled'",(owner,))};need(released==outer,'missing exact settled commercial source')
  need(prior==self.current(owner),'unproven commercial head');return (0,0) if paid is None else (paid.miner,paid.smith)
