"""Distinct Stage33 closed Workshop source and shared owner settlement.
Historical 02c/31db Workshop/native wire/ledger remain unmodified.
Only exact stage archive has authority to construct this book; Frostiron
commercial is held until a new exact final-stage commercial source exists.
"""
from dataclasses import dataclass,asdict
from bisect import bisect_right
from hashlib import sha256
from hmac import digest,compare_digest
from pathlib import Path
from zipfile import ZipFile
from io import BytesIO
import json,re,sys,sqlite3,os
from contextlib import contextmanager
import workshop_native_cas as w
import workshop_native_journal as old
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'runtime'))
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'equipment'))
from corrected_gear_profession_progress import CorrectedBasicGearContribution
from corrected_owner_fence import CorrectedOwnerFenceJournal as OwnerFenceJournal,Plan as SharedPlan,Settlement,canonical,DOMAIN as SHARED_DOMAIN
from corrected_profession_sources import CorrectedSources
from stage33_workshop_paid import Book as PureBook

SCHEMA='origins/corrected-workshop-paid-shared/1'
WIRE='origins/corrected-native-workshop-paid/1';DOMAIN=(WIRE+'\0').encode('ascii')
CURVE=(0,16,40,80,132,196,272,360,460,576)
SUPPORTED=('stormfern_wrap','reedlock_poultice','blackglass_rivet','cistern_fitting')
PRACTICE={1:0,2:1,3:3}
def h(raw):return sha256(raw).hexdigest()
def need(ok,msg):w.need(ok,msg)
def sh(s):return w.hv(s) and s!='0'*64
def stable(fn,*a):return w.stable(fn,*a)
def json_plan(raw):
 d=json.loads(raw);d.pop('schema');scope=SharedPlan(**d)
 need(scope.valid() and canonical(scope.body())==raw,'invalid exact shared Workshop plan');return scope

class Book:
 def __init__(self,stage,terrain,providers,graph):
  self.sources=CorrectedSources(stage,terrain,providers)
  with ZipFile(BytesIO(providers)) as z:raw=z.read('REVIEW_ONLY/Providers/ORIGINS-Canonical-Workshops-OFF.zip')
  self.pure=PureBook(raw,graph);self.stage=self.sources.stage;self.geometry=self.sources.geometry;self.packset=self.sources.packset;self.identity=self.sources.identity
  self.workshop=self.pure.workshop;self.graph=self.pure.graph;self.recipes=self.pure.recipes;self.catalog=self.pure.catalog;self.xp_sources=self.pure.xp_sources
 def project(self,r,b,e):return self.pure.project(r,b,e)
@dataclass(frozen=True)
class NativeScope:
 owner:str;world:str;deployment:str;session:str;nonce:str;tick:int
@dataclass(frozen=True)
class Wire:
 raw:bytes;tag:bytes
@dataclass(frozen=True)
class Gate:
 owner:str;world:str;deployment:str;session:str;nonce:str;recipe:str;grade:int;realm:str;native_profile_sha:str;basic_paid_xp:tuple;basic_evidence_sha:str;input_custody_sha:str;native_station_sha:str;authenticated:bool;old_writers_off:bool;independent_stage_authority:bool

def profile_sha(scope,p,basic_evidence):
 return h(canonical(dict(schema='origins/corrected-workshop-profile/1',stage=scope.stage,geometry=scope.geometry,packset=scope.packset,owner=scope.owner,world=scope.world,deployment=scope.deployment,session=scope.session,revision=p.before.revision,lastNonce=p.before.last_nonce,progress=old.progress_sha(p.before.progress),realm=p.recipe.realm,basicEvidence=basic_evidence)))
def gate(book,g,p,scope):
 r=p.recipe
 need(type(g) is Gate and (g.owner,g.world,g.deployment,g.session,g.nonce,g.recipe,g.grade,g.realm)==(scope.owner,scope.world,scope.deployment,scope.session,scope.nonce,r.key,r.grade,r.realm)
      and g.native_profile_sha==profile_sha(scope,p,g.basic_evidence_sha) and all(sh(x) for x in (g.native_profile_sha,g.basic_evidence_sha,g.input_custody_sha,g.native_station_sha)) and type(g.basic_paid_xp) is tuple and len(g.basic_paid_xp)==3 and all(type(x) is int and 0<=x<=576 for x in g.basic_paid_xp) and
      all(v is True for v in (g.authenticated,g.old_writers_off,g.independent_stage_authority)),'independent native earned Workshop gate missing')
 return g

def payload(p,e,g):return canonical(dict(plan=asdict(p),eligibility=asdict(e),gate=asdict(g)))
def decode(book,raw):
 d=json.loads(raw);r=w.Request(**d['plan']['request']);before=old.snapshot_doc(d['plan']['before']);e=old.eligibility_doc(d['eligibility'],r);g=Gate(**{**d['gate'],'basic_paid_xp':tuple(d['gate']['basic_paid_xp'])});p=book.project(r,before,e)
 need(payload(p,e,g)==raw,'changed exact Workshop pay/progress projection');return p,e,g
def intent(book,p,e,g):return h(canonical(dict(schema=SCHEMA,source=book.identity,projection=json.loads(payload(p,e,g)))))
def fields(book,p,e,g,scope,tick):
 raw=payload(p,e,g);r=p.request;gate(book,g,p,scope)
 need(type(scope) is SharedPlan and scope.valid() and scope.lane=='WORKSHOP' and (scope.stage,scope.geometry,scope.packset)==(book.stage,book.geometry,book.packset) and scope.intent==intent(book,p,e,g) and (scope.owner,scope.world,scope.session,scope.nonce)==(r.owner,r.world,r.session,r.nonce) and type(tick) is int and scope.observed<=r.tick<=tick<=scope.expires+40,'wrong exact shared Workshop paid intent')
 return dict(schema=WIRE,geometry=book.geometry,stage=book.stage,packset=book.packset,correctedSource=book.identity,workshop=book.workshop,graph=book.graph,world=r.world,owner=r.owner,session=r.session,nonce=r.nonce,deployment=scope.deployment,sharedRevision=scope.revision,fencePlanSha=h(canonical(scope.body())),intent=scope.intent,tick=tick,recipe=r.recipe,grade=r.grade,profession=p.recipe.profession,realm=p.recipe.realm,
  revision=p.after.revision,priorNonce=p.before.last_nonce or '',beforeSha=p.before_sha,afterSha=p.after_sha,progressBefore=old.progress_sha(p.before.progress),progressAfter=old.progress_sha(p.after.progress),award=p.award,practiceBefore=list(p.before.progress.practice),practiceAfter=list(p.after.progress.practice),nativeXpBefore=list(p.before.progress.xp),nativeXpAfter=list(p.after.progress.xp),firstPaidAfter=list(p.after.progress.first_paid),gateSha=h(canonical(asdict(g))),xpSource=book.xp_sources[p.recipe.profession])
def verify(book,p,e,g,scope,tick,wire,key):
 need(type(wire) is Wire and type(wire.raw) is bytes and 1<=len(wire.raw)<=8192 and type(wire.tag) is bytes and len(wire.tag)==32 and compare_digest(wire.tag,digest(key,DOMAIN+wire.raw,'sha256')),'unverified actual native signed Stage33 Workshop receipt')
 m=json.loads(wire.raw);need(type(m) is dict and canonical(m)==wire.raw,'noncanonical Workshop native proof')
 file=m.pop('nativeFileSha',None);need(sh(file) and canonical(m)==canonical(fields(book,p,e,g,scope,tick)),'wrong Stage33 Workshop same-file native progression')
 return Settlement(scope,h(wire.raw),file,tick)

class Journal:
 def __init__(self,path,book,shared,key,*,basic_bridge=None,create=False):
  need(type(book) is Book and type(shared) is OwnerFenceJournal and (book.stage,book.geometry,book.packset)==(shared.stage,shared.geometry,shared.packset) and type(key) is bytes and len(key)==32 and any(key) and key not in (*shared.keys.values(),shared._coordinator),'exact separate final Workshop book and native key')
  need(basic_bridge is None or type(basic_bridge) is CorrectedBasicGearContribution and basic_bridge.journal.common is shared,'foreign or historical corrected basic paid XP authority')
  self.book=book;self.shared=shared;self._key=key;self.basic_bridge=basic_bridge;self.material_budget=None;self.brace=None;p=Path(path).absolute();need(not p.is_symlink(),'no journal symlink')
  if create:fd=os.open(p,os.O_CREAT|os.O_EXCL|os.O_WRONLY,0o600);os.close(fd)
  need(p.is_file() and p.stat().st_nlink==1 and p.stat().st_mode&0o077==0,'private owner journal required')
  self.db=sqlite3.connect(p.as_uri()+'?mode=rw',uri=True,isolation_level=None,timeout=5)
  try:
   self.db.execute('PRAGMA journal_mode=DELETE');self.db.execute('PRAGMA synchronous=EXTRA')
   if create:
    with self.tx():
     self.db.execute('CREATE TABLE meta(schema TEXT,world TEXT,deployment TEXT,stage TEXT,geometry TEXT,packset TEXT,source TEXT,workshop TEXT,graph TEXT)')
     self.db.execute('INSERT INTO meta VALUES(?,?,?,?,?,?,?,?,?)',(SCHEMA,shared.world,shared.deployment,book.stage,book.geometry,book.packset,book.identity,book.workshop,book.graph))
     self.db.execute('CREATE TABLE owners(owner TEXT PRIMARY KEY,revision INTEGER,last_nonce TEXT,progress BLOB NOT NULL)')
     self.db.execute("CREATE TABLE orders(nonce TEXT PRIMARY KEY,owner TEXT NOT NULL,phase TEXT NOT NULL CHECK(phase IN ('PREPARED','STARTED','COMMITTED')),payload BLOB NOT NULL,scope BLOB NOT NULL,raw BLOB,tag BLOB,file TEXT UNIQUE,receipt TEXT UNIQUE,started INTEGER,saved INTEGER)")
     self.db.execute("CREATE UNIQUE INDEX one_pending ON orders(owner) WHERE phase!='COMMITTED'")
    fd=os.open(p.parent,os.O_RDONLY|os.O_DIRECTORY)
    try:os.fsync(fd)
    finally:os.close(fd)
   need(self.db.execute('SELECT * FROM meta').fetchall()==[(SCHEMA,shared.world,shared.deployment,book.stage,book.geometry,book.packset,book.identity,book.workshop,book.graph)],'foreign or historical Workshop journal')
  except BaseException:self.db.close();raise
 @contextmanager
 def tx(self):
  self.db.execute('BEGIN IMMEDIATE')
  try:yield;self.db.execute('COMMIT')
  except BaseException:self.db.execute('ROLLBACK');raise
 def close(self):self.db.close()
 def current(self,owner):
  row=self.db.execute('SELECT revision,last_nonce,progress FROM owners WHERE owner=?',(owner,)).fetchone()
  if not row:return None
  d=json.loads(row[2]);p=w.Progress(tuple(d['rank']),tuple(d['practice']),tuple(d['xp']),tuple(d['first_paid']))
  need(canonical(asdict(p))==row[2],'changed durable native profession progress');return row[0],row[1],p
 def enroll(self,host,owner):
  s=stable(host.snapshot,owner)
  need(type(s) is w.Snapshot and s.owner==owner and s.world==self.shared.world and s.revision==0 and s.last_nonce is None and s.progress==w.Progress((0,)*3,(0,)*9,(0,)*3,()) and stable(host.corrected_fresh_workshop_enrollment,owner,s,self.book.identity) is True,'fresh exact Stage33 Workshop only')
  with self.tx():
   need(self.current(owner) is None,'already enrolled');self.db.execute('INSERT INTO owners VALUES(?,0,NULL,?)',(owner,canonical(asdict(s.progress))))
 def basic(self,owner):
  if self.basic_bridge is not None:
   contribution=self.basic_bridge.calculate(owner);return contribution.xp,contribution.evidence_sha
  need(self.shared.db.execute("SELECT 1 FROM owner_operation WHERE owner=? AND lane='GEAR_CRAFT' AND state='settled'",(owner,)).fetchone() is None,'unavailable exact basic gear paid source')
  return (0,0,0),h(b'origins/corrected-basic-craft-xp-contribution/1\0'+canonical(dict(stage=self.book.stage,geometry=self.book.geometry,packset=self.book.packset,owner=owner,world=self.shared.world,deployment=self.shared.deployment,released=[])))
 def attach_brace(self,brace):
  from corrected_frostiron_brace import Journal
  need(type(brace)is Journal and brace.material.w is self and brace.shared is self.shared,'exact independently earned Articuno Brace profession source');self.brace=brace
 def attach_material_budget(self,budget):
  from corrected_starter_material_budget import MaterialBudget
  need(type(budget)is MaterialBudget and budget.w is self and budget.shared is self.shared,'one exact corrected graded material source')
  self.material_budget=budget
 def exact_graded_input(self,p,g):
  if self.material_budget is None:return True # historical detached source review only; actual native host must attach
  from corrected_starter_material_budget import PROTECTED
  if not any(key in PROTECTED for _,key,_,_ in p.debits):return True # independent commercial path remains separate
  return g.input_custody_sha==self.material_budget.workshop_input(p.request.owner,p)
 def prepare(self,host,request,scope,g):
  before=stable(host.snapshot,request.owner);e=stable(host.eligibility,request,before);p=self.book.project(request,before,e)
  raw=payload(p,e,g);fields(self.book,p,e,g,scope,request.tick)
  need((scope.world,scope.deployment)==(self.shared.world,self.shared.deployment) and (g.basic_paid_xp,g.basic_evidence_sha)==self.basic(request.owner) and self.exact_graded_input(p,g) and stable(host.exact_corrected_workshop_gate,p,g,self.book.identity) is True,'native stage33 input/court/current profile/earned stock not independently verified')
  with self.tx():
   need(self.current(request.owner)==(before.revision,before.last_nonce,before.progress) and self.shared.outstanding(request.owner) is None and not self.db.execute("SELECT 1 FROM orders WHERE nonce=? OR (owner=? AND phase!='COMMITTED')",(request.nonce,request.owner)).fetchone(),'old or unresolved Workshop writer')
   self.db.execute("INSERT INTO orders VALUES(?,?,'PREPARED',?,?,NULL,NULL,NULL,NULL,NULL,NULL)",(request.nonce,request.owner,raw,canonical(scope.body())))
  return p
 def _row(self,scope):
  row=self.db.execute('SELECT phase,payload,scope,raw,tag,file,receipt,started,saved FROM orders WHERE nonce=?',(scope.nonce,)).fetchone()
  need(row is not None and row[2]==canonical(scope.body()),'exact immutable shared Workshop order absent')
  p,e,g=decode(self.book,row[1]);fields(self.book,p,e,g,scope,p.request.tick);return row,p,e,g
 def start(self,host,scope):
  row,p,e,g=self._row(scope);held=self.shared.outstanding(scope.owner)
  need((g.basic_paid_xp,g.basic_evidence_sha)==self.basic(scope.owner) and self.exact_graded_input(p,g) and row[0]=='PREPARED' and held is not None and held[0]==scope and held[1]=='started' and stable(host.snapshot,scope.owner)==p.before and stable(host.exact_corrected_workshop_gate,p,g,self.book.identity) is True and stable(host.exact_corrected_workshop_frozen,p,scope) is True,'one exact actual native shared STARTED Workshop scope')
  with self.tx():
   need(self._row(scope)==(row,p,e,g) and self.current(scope.owner)==(p.before.revision,p.before.last_nonce,p.before.progress) and self.shared.outstanding(scope.owner)==held,'Workshop scope changed before start')
   self.db.execute("UPDATE orders SET phase='STARTED',started=? WHERE nonce=?",(held[2],scope.nonce))
  return p
 def durable(self,scope):
  row,p,e,g=self._row(scope);need(row[0]=='COMMITTED' and type(row[7]) is int and type(row[8]) is int and row[7]<=row[8]<=min(row[7]+40,scope.expires+40),'no exact committed native Workshop proof')
  s=verify(self.book,p,e,g,scope,row[8],Wire(row[3],row[4]),self._key);need((s.native_file,s.receipt)==row[5:7],'changed durable native Workshop receipt');return s
 def recover(self,host,scope):
  row,p,e,g=self._row(scope)
  if row[0]=='COMMITTED':return self.durable(scope)
  held=self.shared.outstanding(scope.owner);need(row[0]=='STARTED' and held is not None and held[0]==scope and held[1] in ('started','quarantined') and held[2]==row[7],'exact shared native Workshop dispatch missing')
  a=stable(host.native_corrected_workshop_scope,p);need(type(a) is NativeScope and (a.world,a.deployment,a.owner,a.session,a.nonce)==(scope.world,scope.deployment,scope.owner,scope.session,scope.nonce) and type(a.tick) is int and row[7]<=a.tick<=min(row[7]+40,scope.expires+40),'wrong actual native Workshop receipt scope')
  wire=stable(host.native_corrected_workshop_wire,p);s=verify(self.book,p,e,g,scope,a.tick,wire,self._key)
  need(stable(host.exact_corrected_workshop_same_file_frozen,p,a,s.native_file) is True and stable(host.snapshot,scope.owner)==p.after,'native full inventory/progress same-file freeze changed')
  with self.tx():
   need(self._row(scope)==(row,p,e,g) and self.current(scope.owner)==(p.before.revision,p.before.last_nonce,p.before.progress) and self.shared.outstanding(scope.owner)==held,'Workshop owner/scope changed before commit')
   self.db.execute('UPDATE owners SET revision=?,last_nonce=?,progress=? WHERE owner=?',(p.after.revision,scope.nonce,canonical(asdict(p.after.progress)),scope.owner))
   self.db.execute("UPDATE orders SET phase='COMMITTED',raw=?,tag=?,file=?,receipt=?,saved=? WHERE nonce=?",(wire.raw,wire.tag,s.native_file,s.receipt,a.tick,scope.nonce))
  return s
 def levels(self,owner):
  """Read-only combined profession curve, not a second native writer."""
  account=self.current(owner);need(account is not None,'unknown current paid Workshop profile')
  previous=w.Progress((0,)*3,(0,)*9,(0,)*3,());released=previous;revision=0;last=None;seen=set()
  rows=self.db.execute("SELECT scope FROM orders WHERE owner=? AND phase='COMMITTED' ORDER BY rowid",(owner,)).fetchall()
  for raw, in rows:
   scope=json_plan(raw);row,p,e,g=self._row(scope)
   need((p.before.revision,p.before.last_nonce,p.before.progress)==(revision,last,previous),'native Workshop progression chain changed')
   s=self.durable(scope);previous=p.after.progress;revision=p.after.revision;last=p.request.nonce
   permit=self.shared.release_permit(scope)
   if permit is None:
    need(self.shared.outstanding(owner) is not None and self.shared.outstanding(owner)[0]==scope and revision==account[0],'unsettled Workshop receipt outside last held scope')
   else:
    need(permit.payload==canonical(dict(plan=scope.body(),phase='SETTLED',tick=s.settled_tick,receipt=s.receipt)),'native Workshop receipt not authorized by exact shared release')
    released=previous;seen.add(scope.nonce)
  need((revision,last,previous)==account,'local Workshop profession head differs from exact source chain')
  outer={n for n, in self.shared.db.execute("SELECT nonce FROM owner_operation WHERE owner=? AND lane='WORKSHOP' AND state='settled'",(owner,))}
  need(seen==outer,'missing independent settled Workshop source')
  basic,_=self.basic(owner);brace=0 if self.brace is None else self.brace.prior(owner).xp;need(self.brace is not None or not self.shared.db.execute("SELECT 1 FROM owner_operation WHERE owner=? AND lane='FROSTIRON_BRACE' AND state='settled'",(owner,)).fetchone(),'missing exact paid Articuno Brace XP source');total=tuple(min(576,a+b+(brace if i==0 else 0)) for i,(a,b) in enumerate(zip(released.xp,basic)));return total,tuple(bisect_right(CURVE,x) for x in total)
