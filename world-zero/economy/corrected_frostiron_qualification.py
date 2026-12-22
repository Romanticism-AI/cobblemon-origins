"""Distinct read-only actual corrected three shelf sample qualification.
No ore, coins, XP, inventory, old scoreboard qualification, or native launch.
"""
from dataclasses import dataclass,asdict
from pathlib import Path
from hashlib import md5
from uuid import UUID
from contextlib import contextmanager
import sqlite3,os,json
from corrected_frostiron_source import Book
from corrected_owner_fence import CorrectedOwnerFenceJournal,canonical,uid,sh,need
from corrected_frostiron_paid import Wire,signed,h,stable
HIT='origins/corrected-frostiron-qualification/1/hit';PROOF='origins/corrected-frostiron-qualification/1/proof'
FACES=('west','lee','upper')
@dataclass(frozen=True)
class Hit:
 owner:str;world:str;deployment:str;session:str;event:str;marker:str;markerProof:str;face:str;tick:int;leave:int;level:int;originProof:str;profileProof:str
def event(book,q):return str(UUID(bytes=md5(f'{HIT}/{book.identity}/{q.owner}/{q.session}/{q.face}/{q.marker}/{q.tick}'.encode('ascii')).digest(),version=3))
def fields(book,q):return dict(schema=HIT,source=book.identity,stage=book.stage,geometry=book.geometry,packset=book.packset,**asdict(q))
def valid(book,q):
 return type(q)is Hit and all(uid(x) for x in (q.owner,q.world,q.deployment,q.session,q.event,q.marker)) and len({q.owner,q.world,q.deployment,q.session,q.event,q.marker})==6 and all(sh(x) for x in (q.markerProof,q.originProof,q.profileProof)) and q.face in FACES and type(q.tick)is int and 0<=q.tick<2**63-80 and type(q.leave)is int and q.leave>=0 and type(q.level)is int and 6<=q.level<=10 and q.event==event(book,q)
class Journal:
 def __init__(self,path,book,shared,key,*,marker_journal=None,create=False):
  need(type(book)is Book and type(shared)is CorrectedOwnerFenceJournal and (book.stage,book.geometry,book.packset)==(shared.stage,shared.geometry,shared.packset) and type(key)is bytes and len(key)==32 and any(key) and key not in (*shared.keys.values(),shared._coordinator),'exact separate qualification key and scope')
  self.book=book;self.shared=shared;self.key=key;self.marker_journal=marker_journal
  if marker_journal is not None:
   from corrected_resource_marker_journal import Journal as MarkerJournal
   need(type(marker_journal)is MarkerJournal and (marker_journal.book.stage,marker_journal.book.geometry,marker_journal.book.packset)==(shared.stage,shared.geometry,shared.packset) and marker_journal.scope[:2]==(shared.world,shared.deployment) and marker_journal.book.books['FROSTIRON_SAMPLE'].identity==book.identity and key not in (marker_journal.key,marker_journal.native),'exact separately saved qualification marker source')
  p=Path(path).absolute();need(not p.is_symlink(),'private qualification path')
  if create:fd=os.open(p,os.O_CREAT|os.O_EXCL|os.O_WRONLY,0o600);os.close(fd)
  need(p.is_file() and p.stat().st_nlink==1 and p.stat().st_mode&0o077==0,'private qualification journal required');self.db=sqlite3.connect(p.as_uri()+'?mode=rw',uri=True,isolation_level=None,timeout=5);self.db.execute('PRAGMA synchronous=EXTRA')
  if create:
   with self.tx():
    self.db.execute('CREATE TABLE meta(scope,world,deployment,clock)');self.db.execute('INSERT INTO meta VALUES(?,?,?,0)',(book.identity,shared.world,shared.deployment))
    self.db.execute('CREATE TABLE faces(face PRIMARY KEY,owner,session,marker,markerProof,leave,events,last)');self.db.executemany('INSERT INTO faces VALUES(?,NULL,NULL,NULL,NULL,NULL,?,0)',[(k,canonical([])) for k in FACES]);self.db.execute('CREATE TABLE hits(event PRIMARY KEY,raw UNIQUE,tag)')
    self.db.execute('CREATE TABLE proofs(owner,face,events,proof UNIQUE,PRIMARY KEY(owner,face))')
   fd=os.open(p.parent,os.O_DIRECTORY);os.fsync(fd);os.close(fd)
  need(self.db.execute('SELECT scope,world,deployment FROM meta').fetchall()==[(book.identity,shared.world,shared.deployment)],'foreign qualification scope')
 @contextmanager
 def tx(self):
  self.db.execute('BEGIN IMMEDIATE')
  try:yield;self.db.execute('COMMIT')
  except BaseException:self.db.execute('ROLLBACK');raise
 def close(self):self.db.close()
 def _hit(self,e):
  r=self.db.execute('SELECT raw,tag FROM hits WHERE event=?',(e,)).fetchone();need(r is not None,'missing exact native shelf strike');d=json.loads(r[0]);q=Hit(**{k:d[k] for k in Hit.__dataclass_fields__});need(valid(self.book,q) and q.event==e and (q.world,q.deployment)==(self.shared.world,self.shared.deployment),'foreign exact native shelf strike');
  if self.marker_journal is not None:need(self.marker_journal.resolve('FROSTIRON_SAMPLE',q.face,q.marker,q.markerProof) is not None,'exact prior native sample marker')
  return q,signed(HIT,fields(self.book,q),Wire(*r),self.key)
 def _proof(self,owner,face,events):
  hits=[self._hit(e) for e in events];q=hits[-1][0]
  need(len(hits)==3 and q.owner==owner and q.face==face and all((x.owner,x.face,x.session,x.marker,x.markerProof,x.leave)==(owner,face,q.session,q.marker,q.markerProof,q.leave) for x,_ in hits) and all(5<=b[0].tick-a[0].tick<80 for a,b in zip(hits,hits[1:])),'actual exclusive three native empty-hand qualification strikes')
  return h(canonical(dict(schema=PROOF,source=self.book.identity,owner=owner,world=q.world,deployment=q.deployment,face=face,events=events,signatures=[s for _,s in hits])))
 def observe(self,host,q,w):
  need(valid(self.book,q) and (q.world,q.deployment)==(self.shared.world,self.shared.deployment) and self.shared.outstanding(q.owner) is None and stable(host.exact_native_qualification_hit,q,self.book.identity) is True,'actual signed direct native shelf sample and qualified realm/profile')
  signed(HIT,fields(self.book,q),w,self.key)
  if self.marker_journal is not None:need(self.marker_journal.resolve("FROSTIRON_SAMPLE",q.face,q.marker,q.markerProof) is not None,"exact durable native sample marker")
  with self.tx():
   need(self.db.execute('SELECT clock FROM meta').fetchone()[0]<=q.tick and self.db.execute('SELECT 1 FROM hits WHERE event=?',(q.event,)).fetchone() is None and self.db.execute('SELECT 1 FROM proofs WHERE owner=? AND face=?',(q.owner,q.face)).fetchone() is None,'stale, duplicate or completed sample')
   owner,session,marker,markProof,leave,events,last=self.db.execute('SELECT owner,session,marker,markerProof,leave,events,last FROM faces WHERE face=?',(q.face,)).fetchone();events=json.loads(events)
   if owner is not None and (q.tick-last>=80 or (owner==q.owner and (session,marker,markProof,leave)!=(q.session,q.marker,q.markerProof,q.leave))):owner=None;events=[]
   if owner is not None:need((owner,session,marker,markProof,leave)==(q.owner,q.session,q.marker,q.markerProof,q.leave) and q.tick-last>=5,'exclusive sample first striker')
   self.db.execute('INSERT INTO hits VALUES(?,?,?)',(q.event,w.raw,w.tag));self.db.execute('UPDATE meta SET clock=?',(q.tick,));events.append(q.event)
   if len(events)==3:
    proof=self._proof(q.owner,q.face,events);self.db.execute('INSERT INTO proofs VALUES(?,?,?,?)',(q.owner,q.face,canonical(events),proof));self.db.execute('UPDATE faces SET owner=NULL,session=NULL,marker=NULL,markerProof=NULL,leave=NULL,events=?,last=? WHERE face=?',(canonical([]),q.tick,q.face));return proof
   self.db.execute('UPDATE faces SET owner=?,session=?,marker=?,markerProof=?,leave=?,events=?,last=? WHERE face=?',(q.owner,q.session,q.marker,q.markerProof,q.leave,canonical(events),q.tick,q.face));return None
 def qualifications(self,owner):
  rows={k:(json.loads(e),p) for k,e,p in self.db.execute('SELECT face,events,proof FROM proofs WHERE owner=?',(owner,))}
  if set(rows)!=set(FACES):return ()
  for k,(events,proof) in rows.items():need(self._proof(owner,k,events)==proof,'changed durable qualification proof')
  return tuple(rows[k][1] for k in FACES)
