"""Distinct corrected Alchemy authority using only pure audited exact provider recipes.
Fresh independent corrected head, no old receipt/DB/permit migration. OFF.
"""
from stage33_alchemy_paid import Request,Gate,Snapshot,Progress,Transition,Wire,project,payload,progress,decode,inventory_digest,stable,CURVE,h,sh
from corrected_profession_sources import CorrectedSources
from corrected_owner_fence import CorrectedOwnerFenceJournal,Plan as SharedPlan,Settlement,canonical,uid,need
from dataclasses import asdict
from pathlib import Path
from hmac import digest,compare_digest
from contextlib import contextmanager
from bisect import bisect_right
import os,sqlite3,json
SCHEMA="origins/corrected-alchemy-paid/1";WIRE="origins/corrected-native-alchemy-paid/1";DOMAIN=(WIRE+"\0").encode()
def intent(book,t):return h(canonical(dict(schema=SCHEMA,source=book.identity,transition=asdict(t))))
def fields(book,t,s,tick):
 r=t.request;need(type(s) is SharedPlan and s.valid() and s.lane=='ALCHEMY' and (s.stage,s.geometry,s.packset)==(book.stage,book.geometry,book.packset) and s.intent==intent(book,t) and (s.owner,s.world,s.session,s.nonce)==(r.owner,r.world,r.session,r.nonce) and type(tick) is int and s.observed<=r.tick<=tick<=s.expires+40,'exact shared ALCHEMY scope required')
 return dict(schema=WIRE,geometry=book.geometry,stage=book.stage,packset=book.packset,correctedSource=book.identity,source=t.recipe.source,owner=r.owner,world=r.world,session=r.session,deployment=s.deployment,nonce=r.nonce,tick=tick,realm=r.realm,quality=r.quality,revision=t.after.revision,priorNonce=t.before.last_nonce or '',selected=t.before.selected,slot=t.slot,debits=list(t.debits),sharedRevision=s.revision,fencePlanSha=h(canonical(s.body())),intent=s.intent,gateSha=h(canonical(asdict(t.gate))),beforeSha=inventory_digest(t.before.cells),afterSha=inventory_digest(t.after.cells),beforeProgress=asdict(t.before.progress),afterProgress=asdict(t.after.progress),award=t.award)
def verify(book,t,s,tick,wire,key):
 need(type(wire) is Wire and type(wire.raw) is bytes and 1<=len(wire.raw)<=8192 and type(wire.tag) is bytes and len(wire.tag)==32 and compare_digest(wire.tag,digest(key,DOMAIN+wire.raw,'sha256')),'exact authenticated Alchemy same-file wire required')
 d=json.loads(wire.raw);need(type(d) is dict and canonical(d)==wire.raw,'noncanonical native Alchemy proof');file=d.pop('nativeFileSha',None);need(sh(file) and canonical(d)==canonical(fields(book,t,s,tick)),'wrong native Alchemy food/XP projection');return Settlement(s,h(wire.raw),file,tick)
class CorrectedAlchemyJournal:
 def __init__(self,path,book,shared,key,*,create=False):
  need(type(book) is CorrectedSources and type(shared) is CorrectedOwnerFenceJournal and (book.stage,book.geometry,book.packset)==(shared.stage,shared.geometry,shared.packset) and type(key) is bytes and len(key)==32 and any(key) and key not in (*shared.keys.values(),shared._coordinator),'independent source/ALCHEMY/native key required');self.book=book;self.shared=shared;self.key=key;self.material_budget=None;self.food_credit=None;p=Path(path).absolute();need(not p.is_symlink(),'no Alchemy journal symlink')
  if create:fd=os.open(p,os.O_CREAT|os.O_EXCL|os.O_WRONLY,0o600);os.close(fd)
  need(p.is_file() and p.stat().st_nlink==1 and p.stat().st_mode&0o077==0,'private Alchemy ledger required');self.db=sqlite3.connect(p.as_uri()+'?mode=rw',uri=True,isolation_level=None,timeout=5)
  try:
   self.db.execute('PRAGMA journal_mode=DELETE');self.db.execute('PRAGMA synchronous=EXTRA')
   if create:
    with self.tx():
     self.db.execute('CREATE TABLE meta(schema TEXT,world TEXT,deployment TEXT,stage TEXT,geometry TEXT,packset TEXT)');self.db.execute('INSERT INTO meta VALUES(?,?,?,?,?,?)',(SCHEMA,shared.world,shared.deployment,book.stage,book.geometry,book.packset));self.db.execute('CREATE TABLE owners(owner TEXT PRIMARY KEY,revision INTEGER,nonce TEXT,progress BLOB)');self.db.execute("CREATE TABLE orders(nonce TEXT PRIMARY KEY,owner TEXT,phase TEXT CHECK(phase IN ('PREPARED','STARTED','COMMITTED')),payload BLOB,scope BLOB,started INTEGER,saved INTEGER,raw BLOB,tag BLOB,file TEXT UNIQUE,receipt TEXT UNIQUE)");self.db.execute("CREATE UNIQUE INDEX pending_owner ON orders(owner) WHERE phase!='COMMITTED'")
    fd=os.open(p.parent,os.O_RDONLY|os.O_DIRECTORY)
    try:os.fsync(fd)
    finally:os.close(fd)
   need(self.db.execute('SELECT * FROM meta').fetchall()==[(SCHEMA,shared.world,shared.deployment,book.stage,book.geometry,book.packset)],'foreign historical or alternate corrected Alchemy ledger')
  except BaseException:self.db.close();raise
 @contextmanager
 def tx(self):
  self.db.execute('BEGIN IMMEDIATE')
  try:yield;self.db.execute('COMMIT')
  except BaseException:self.db.execute('ROLLBACK');raise
 def close(self):self.db.close()
 def current(self,owner):
  row=self.db.execute('SELECT revision,nonce,progress FROM owners WHERE owner=?',(owner,)).fetchone()
  if row is None:return None
  p=progress(json.loads(row[2]));need(p.valid() and canonical(asdict(p))==row[2],'invalid durable Alchemy progress');return row[0],row[1],p
 def enroll(self,host,owner):
  b=stable(host.snapshot,owner);need(type(b) is Snapshot and (b.owner,b.world,b.revision,b.last_nonce,b.progress)==(owner,self.shared.world,0,None,Progress()) and stable(host.corrected_fresh_alchemy_enrollment,owner,b,self.book.identity) is True,'fresh exact native Alchemy account required')
  with self.tx():need(self.current(owner) is None,'duplicated Alchemy enrollment');self.db.execute('INSERT INTO owners VALUES(?,0,NULL,?)',(owner,canonical(asdict(Progress()))))
 def attach_material_budget(self,budget):
  from corrected_starter_material_budget import MaterialBudget
  need(type(budget)is MaterialBudget and budget.alchemy is self and budget.shared is self.shared and (self.material_budget is None or self.material_budget is budget),'exact independent protected Alchemy material budget')
  keys=(budget.h.issue.key,budget.h.native_key,budget.h.hit_key,budget.p.key,budget.r.craft_key,budget.r.repair_key,budget.w._key,budget.h.marker_journal.key,budget.h.marker_journal.native)
  need(self.key not in keys,'Alchemy native receipt key cannot alias any native earned binder source');self.material_budget=budget
 def attach_edible_credit(self,cook):
  from corrected_cook_paid import CorrectedCookJournal
  need(type(cook)is CorrectedCookJournal and cook.shared is self.shared and cook.food_credit is not None and self.key not in (cook.key,cook.food_credit.food.key,cook.food_credit.food.hit_key,cook.food_credit.food.marker_journal.key,cook.food_credit.food.marker_journal.native),'independent exact edible and Alchemy paid keys')
  need(self.food_credit is None or self.food_credit is cook.food_credit,'cannot replace exact Alchemy edible source')
  self.food_credit=cook.food_credit;self.food_credit.attach_alchemy(self)
 def exact_material_input(self,t):
  from corrected_food_credit import alchemy_raw,alchemy_custody
  need(self.material_budget is not None and self.food_credit is not None,'independently earned exact Alchemy edible plus binder source required')
  grade,raw=alchemy_raw(t);credit=self.food_credit.calculate(t.request.owner);stock,sha=self.material_budget.ledger(t.request.owner)
  return credit.count(*grade)>=raw+t.recipe.raw_reserve and stock.get((t.recipe.material,t.recipe.material_grade),0)>=1 and sum(stock.get((t.recipe.material,g),0) for g in (1,2,3))>=1+t.recipe.material_reserve and t.gate.custody_sha==alchemy_custody(credit.evidence_sha,sha,t)
 def custody(self,t):
  from corrected_food_credit import alchemy_custody
  need(self.material_budget is not None and self.food_credit is not None,'exact actual earned Alchemy source required');return alchemy_custody(self.food_credit.calculate(t.request.owner).evidence_sha,self.material_budget.ledger(t.request.owner)[1],t)
 def prepare(self,host,r,s,g):
  t=project(self.book.alchemy,r,stable(host.snapshot,r.owner),g);fields(self.book,t,s,r.tick)
  need((s.deployment,s.world)==(self.shared.deployment,self.shared.world) and self.exact_material_input(t) and stable(host.exact_corrected_alchemy_gate,t,self.book.identity) is True,'native current paid ingredient, court, profile not independently verified')
  with self.tx():
   need(self.current(r.owner)==(t.before.revision,t.before.last_nonce,t.before.progress) and self.shared.outstanding(r.owner) is None and self.db.execute("SELECT 1 FROM orders WHERE nonce=? OR (owner=? AND phase!='COMMITTED')",(r.nonce,r.owner)).fetchone() is None,'outstanding Alchemy order or owner action')
   self.db.execute("INSERT INTO orders VALUES(?,?,'PREPARED',?,?,NULL,NULL,NULL,NULL,NULL,NULL)",(r.nonce,r.owner,payload(t),canonical(s.body())))
  return t
 def row(self,s):
  r=self.db.execute('SELECT phase,payload,scope,started,saved,raw,tag,file,receipt FROM orders WHERE nonce=?',(s.nonce,)).fetchone();need(r is not None and r[2]==canonical(s.body()),'missing immutable Alchemy order');t=decode(self.book.alchemy,r[1]);fields(self.book,t,s,t.request.tick);return r,t
 def start(self,host,s):
  r,t=self.row(s);held=self.shared.outstanding(s.owner);need(r[0]=='PREPARED' and held is not None and held[0]==s and held[1]=='started' and stable(host.snapshot,s.owner)==t.before and self.exact_material_input(t) and stable(host.exact_corrected_alchemy_gate,t,self.book.identity) is True and stable(host.exact_corrected_alchemy_frozen,t,s) is True,'no exact actual shared STARTED Alchemy owner scope')
  with self.tx():
   need(self.row(s)==(r,t) and self.current(s.owner)==(t.before.revision,t.before.last_nonce,t.before.progress) and self.shared.outstanding(s.owner)==held,'changed Alchemy owner before native mutation');self.db.execute("UPDATE orders SET phase='STARTED',started=? WHERE nonce=?",(held[2],s.nonce))
  return t
 def durable(self,s):
  r,t=self.row(s);need(r[0]=='COMMITTED' and type(r[3]) is int and type(r[4]) is int and r[3]<=r[4]<=min(r[3]+40,s.expires+40),'no committed exact native Alchemy evidence');v=verify(self.book,t,s,r[4],Wire(r[5],r[6]),self.key);need((v.native_file,v.receipt)==r[7:9],'changed durable Alchemy receipt');return v
 def recover(self,host,s):
  r,t=self.row(s)
  if r[0]=='COMMITTED':return self.durable(s)
  need(self.exact_material_input(t),'changed exact earned Alchemy ingredients before settlement')
  held=self.shared.outstanding(s.owner);need(r[0]=='STARTED' and held is not None and held[0]==s and held[1] in ('started','quarantined') and held[2]==r[3],'missing exact native Alchemy dispatch')
  tick=stable(host.native_corrected_alchemy_tick,t);need(type(tick) is int and r[3]<=tick<=min(r[3]+40,s.expires+40),'wrong native save tick');wire=stable(host.native_corrected_alchemy_wire,t);v=verify(self.book,t,s,tick,wire,self.key)
  need(stable(host.exact_corrected_alchemy_same_file_frozen,t,s,v.native_file) is True and stable(host.snapshot,s.owner)==t.after,'changed native Alchemy same-file inventory and XP')
  with self.tx():
   need(self.row(s)==(r,t) and self.current(s.owner)==(t.before.revision,t.before.last_nonce,t.before.progress) and self.shared.outstanding(s.owner)==held,'changed Alchemy head during commit');self.db.execute('UPDATE owners SET revision=?,nonce=?,progress=? WHERE owner=?',(t.after.revision,s.nonce,canonical(asdict(t.after.progress)),s.owner));self.db.execute("UPDATE orders SET phase='COMMITTED',saved=?,raw=?,tag=?,file=?,receipt=? WHERE nonce=?",(tick,wire.raw,wire.tag,v.native_file,v.receipt,s.nonce))
  return v
 def level(self,owner):
  current=self.current(owner);need(current is not None,'unknown Alchemy');need(self.material_budget is not None and self.food_credit is not None,'independent released Alchemy source required');self.food_credit.calculate(owner);self.material_budget.ledger(owner);released=prior=Progress();rev=0;nonce=None;seen=set()
  for raw, in self.db.execute("SELECT scope FROM orders WHERE owner=? AND phase='COMMITTED' ORDER BY rowid",(owner,)):
   d=json.loads(raw);d.pop('schema');s=SharedPlan(**d);_,t=self.row(s);v=self.durable(s);need((t.before.revision,t.before.last_nonce,t.before.progress)==(rev,nonce,prior),'changed Alchemy chain');rev=t.after.revision;nonce=s.nonce;prior=t.after.progress;permit=self.shared.release_permit(s)
   if permit is None:need(self.shared.outstanding(owner) is not None and self.shared.outstanding(owner)[0]==s and rev==current[0],'unreleased Alchemy outside current owner fence')
   else:need(permit.payload==canonical(dict(plan=s.body(),phase='SETTLED',tick=v.settled_tick,receipt=v.receipt)),'wrong exact Alchemy release');released=prior;seen.add(nonce)
  need((rev,nonce,prior)==current and seen=={n for n, in self.shared.db.execute("SELECT nonce FROM owner_operation WHERE owner=? AND lane='ALCHEMY' AND state='settled'",(owner,))},'missing exact independent Alchemy receipt')
  return released.xp,bisect_right(CURVE,released.xp),released.practice
