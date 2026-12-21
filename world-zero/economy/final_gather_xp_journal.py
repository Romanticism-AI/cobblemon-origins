"""Separate OFF final gather XP event fence; no migration or live writer.
Owner STARTED remains quarantined until the independent actual same-file inventory/wear/XP receipt.
"""
from dataclasses import dataclass,asdict
from pathlib import Path
from contextlib import contextmanager
import sqlite3,os,json
from final_gather_profession_progress import Book,Progress,PaidGather,Mark,Wear,GEOMETRY,h,hv,uid,need,canon,plan
SCHEMA='origins/final-gather-xp-journal/2/cb094'
@dataclass(frozen=True)
class Saved:
 mark:Mark;native_file_sha:str;same_file:bool;durable:bool;exact_native_output_and_wear:bool;independent_native_marker:bool

def progress_doc(d):return Progress(d['owner'],d['world'],d['stage'],d['revision'],d['last_event'],tuple(d['xp']))
def mark_doc(raw):
 d=json.loads(raw);p=d['paid'];p['wear_before_vector']=tuple(Wear(**v) for v in p['wear_before_vector']);p['wear_after_vector']=tuple(Wear(**v) for v in p['wear_after_vector']);return Mark(PaidGather(**p),progress_doc(d['before']),progress_doc(d['after']))
def stable(fn,*args):
 a=fn(*args);need(a==fn(*args),'native observation changed across custody read');return a
class Journal:
 def __init__(self,path,world,book,*,create=False):
  need(uid(world) and type(book) is Book,'exact final scope required');self.world=world;self.book=book;p=Path(path).absolute();need(not p.is_symlink(),'no journal symlink')
  if create:fd=os.open(p,os.O_CREAT|os.O_EXCL|os.O_WRONLY,0o600);os.close(fd)
  need(p.is_file() and p.stat().st_nlink==1 and p.stat().st_mode&0o077==0,'private exact journal file')
  self.db=sqlite3.connect(p.as_uri()+'?mode=rw',uri=True,isolation_level=None,timeout=5)
  try:
   self.db.execute('PRAGMA journal_mode=DELETE');self.db.execute('PRAGMA synchronous=EXTRA')
   if create:
    with self.tx():
     self.db.execute('CREATE TABLE meta(schema TEXT,world TEXT,stage TEXT)');self.db.execute('INSERT INTO meta VALUES(?,?,?)',(SCHEMA,world,GEOMETRY));self.db.execute('CREATE TABLE owners(owner TEXT PRIMARY KEY,progress BLOB NOT NULL)');self.db.execute('CREATE TABLE events(event TEXT PRIMARY KEY,owner TEXT NOT NULL,phase TEXT NOT NULL,mark BLOB NOT NULL,file_sha TEXT)');self.db.execute('CREATE UNIQUE INDEX unresolved_owner ON events(owner) WHERE phase!="COMMITTED"')
    fd=os.open(p.parent,os.O_RDONLY|os.O_DIRECTORY)
    try:os.fsync(fd)
    finally:os.close(fd)
   need(self.db.execute('SELECT * FROM meta').fetchall()==[(SCHEMA,world,GEOMETRY)],'foreign stage/world journal')
  except BaseException:self.db.close();raise
 @contextmanager
 def tx(self):
  self.db.execute('BEGIN IMMEDIATE')
  try:yield;self.db.execute('COMMIT')
  except BaseException:self.db.execute('ROLLBACK');raise
 def close(self):self.db.close()
 def enroll(self,host,owner):
  p=stable(host.progress,owner);need(type(p) is Progress and p.valid() and (p.owner,p.world,p.stage,p.revision,p.last_event,p.xp)==(owner,self.world,GEOMETRY,0,None,(0,0,0)) and stable(host.fresh_enrollment_authorized,owner,p) is True,'only independently verified fresh owner, no XP migration')
  with self.tx():need(not self.db.execute('SELECT 1 FROM owners WHERE owner=?',(owner,)).fetchone(),'owner already enrolled');self.db.execute('INSERT INTO owners VALUES(?,?)',(owner,canon(asdict(p))))
 def current(self,owner):
  row=self.db.execute('SELECT progress FROM owners WHERE owner=?',(owner,)).fetchone();return progress_doc(json.loads(row[0])) if row else None
 def begin(self,host,owner,event):
  p=stable(host.paid_final_hit,owner,event);before=stable(host.progress,owner);need(type(p) is PaidGather and (p.owner,p.event,p.world,p.stage)==(owner,event,self.world,GEOMETRY) and stable(host.exclusive_started,owner,event,before) is True,'independent exact final gather STARTED permission required');m=plan(self.book,p,before)
  with self.tx():
   if before.revision>0:
    previous=self.db.execute('SELECT phase,mark FROM events WHERE event=? AND owner=?',(before.last_event,owner)).fetchone();need(previous is not None and previous[0]=='COMMITTED','previous committed gather marker required');prior=mark_doc(previous[1]);need(prior.paid.wear_after_vector==p.wear_before_vector,'unreviewed tool issuance / repair / lost wear transition')
   need(self.current(owner)==before and not self.db.execute('SELECT 1 FROM events WHERE event=? OR (owner=? AND phase!="COMMITTED")',(event,owner)).fetchone(),'old event or unresolved owner');self.db.execute('INSERT INTO events VALUES(?,?,?,?,NULL)',(event,owner,'STARTED',canon(asdict(m))))
  return m
 def recover(self,host,event):
  row=self.db.execute('SELECT phase,mark,file_sha FROM events WHERE event=?',(event,)).fetchone();need(row is not None,'unknown event');m=mark_doc(row[1]);need(plan(self.book,m.paid,m.before)==m,'stored exact mark differs')
  if row[0]=='COMMITTED':
   current=self.current(m.before.owner);need(hv(row[2]) and current is not None and current.revision>=m.after.revision,'missing native committed receipt or rolled-back owner');return current
  proof=stable(host.saved_same_file,m);need(type(proof) is Saved and proof.mark==m and hv(proof.native_file_sha) and all(v is True for v in (proof.same_file,proof.durable,proof.exact_native_output_and_wear,proof.independent_native_marker)) and stable(host.exact_still_frozen,m,proof) is True,'native same-file outcome unresolved: retain owner fence')
  with self.tx():
   row2=self.db.execute('SELECT phase,mark,file_sha FROM events WHERE event=?',(event,)).fetchone();need(row2==row and self.current(m.before.owner)==m.before,'journal changed before settlement');self.db.execute('UPDATE owners SET progress=? WHERE owner=?',(canon(asdict(m.after)),m.before.owner));self.db.execute('UPDATE events SET phase="COMMITTED",file_sha=? WHERE event=?',(proof.native_file_sha,event))
  return m.after
