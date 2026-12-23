"""Separate actual paid-pick supervised direct-hit certification, no material or XP.
Requires independently released issuer and exact reviewed physical marker."""
from corrected_lockbank_issuer import Journal as Issuer
from corrected_lockbank_grade_issuer import Journal as GradeIssuer
from corrected_lockbank_marker_journal import Journal as Marker,Seat as MarkerSeat
from corrected_lockbank_paid import Head,tool_text
from corrected_owner_fence import canonical,need,uid,sh
from stage33_cook_paid import fingerprint,h
from dataclasses import dataclass,asdict
from pathlib import Path
from hashlib import md5
from hmac import digest,compare_digest
from uuid import UUID
import json,sqlite3,os
DOMAIN='origins/corrected-lockbank-supervised-practical/1'
@dataclass(frozen=True)
class Hit:
 owner:str;session:str;world:str;deployment:str;boot:str;stage:str;geometry:str;packset:str;runtime:str;source:str;marker:str;markerProof:str;serial:str;paidToolProof:str;discovery:str;event:str;tick:int;callback:int;selected:int;toolDigest:str
 def fields(self):return dict(schema=DOMAIN,**asdict(self))
def event(q):return str(UUID(bytes=md5(f'{DOMAIN}/{q.stage}/{q.geometry}/{q.owner}/{q.marker}/{q.serial}/{q.tick}'.encode()).digest(),version=3))
class Journal:
 def __init__(self,path,issuer,marker,seat,tag,key,*,create=False):
  need(type(issuer) in (Issuer,GradeIssuer),"explicit old or separate reviewed grade-confirmed issuer");discovery=issuer.discovery if type(issuer)is Issuer else issuer.quotes.issuer.discovery
  need(type(marker)is Marker and type(seat)is MarkerSeat and discovery.scope[:3]==marker.scope[:3] and discovery.book.lockbank.identity==marker.book.identity and type(key)is bytes and len(key)==32 and any(key) and key not in (issuer.key,discovery.key,marker.key,marker.native,*issuer.shared.keys.values(),issuer.shared._coordinator),'independent exact supervised practical source')
  marker.exact(seat,tag);self.issuer=issuer;self.marker=marker;self.seat=seat;self.tag=tag;self.key=key
  self.source=h(canonical(dict(schema=DOMAIN,issuer=issuer.source,marker=marker.book.identity,scope=marker.scope,stance=(1398,67,318),cadence=(8,14),hits=3,noAward=True)))
  p=Path(path).absolute();need(not p.is_symlink(),'private exact practical journal')
  if create:fd=os.open(p,os.O_CREAT|os.O_EXCL|os.O_WRONLY,0o600);os.close(fd)
  need(p.is_file() and p.stat().st_nlink==1 and p.stat().st_mode&0o077==0,'private practical journal');self.db=sqlite3.connect(p.as_uri()+'?mode=rw',uri=True,isolation_level=None,timeout=5);self.db.execute('PRAGMA synchronous=EXTRA')
  identity=canonical(dict(source=self.source,seat=seat.fields(),keyPin=h(key)))
  if create:
   self.db.execute('CREATE TABLE meta(identity BLOB)');self.db.execute('INSERT INTO meta VALUES(?)',(identity,));self.db.execute('CREATE TABLE events(event PRIMARY KEY,owner TEXT,raw BLOB,tag BLOB)');self.db.execute('CREATE TABLE progress(owner PRIMARY KEY,serial UNIQUE,session,boot,first,last,hits BLOB,receipt TEXT UNIQUE)')
  need(self.db.execute('SELECT identity FROM meta').fetchall()==[(identity,)],'no old supervised practical migration')
 def close(self):self.db.close()
 def _verify(self,raw,tag):
  need(type(raw)is bytes and 1<=len(raw)<=4096 and type(tag)is bytes and len(tag)==32 and compare_digest(tag,digest(self.key,(DOMAIN+'\0').encode()+raw,'sha256')),'actual independently signed native supervised strike')
  d=json.loads(raw);need(d.pop('schema')==DOMAIN,'exact supervised domain');q=Hit(**d);need(canonical(q.fields())==raw and all(uid(x) for x in (q.owner,q.session,q.world,q.deployment,q.boot,q.marker,q.serial,q.event)) and len({q.owner,q.session,q.world,q.deployment,q.boot,q.marker,q.serial,q.event})==8 and all(map(sh,(q.stage,q.geometry,q.packset,q.runtime,q.source,q.markerProof,q.paidToolProof,q.discovery,q.toolDigest))) and (q.stage,q.geometry,q.packset,q.world,q.deployment,q.runtime,q.marker,q.source)==(self.seat.stage,self.seat.geometry,self.seat.packset,self.seat.world,self.seat.deployment,self.seat.runtime,self.seat.marker,self.source) and q.event==event(q) and type(q.tick)is int and 0<=q.tick<2**63-80 and type(q.callback)is int and q.callback>=0 and type(q.selected)is int and 0<=q.selected<9 and q.toolDigest==fingerprint(tool_text(q.owner,q.serial,12)),'exact native paid pick and scoped marker strike')
  return q
 def _issued(self,q):
  paid=self.issuer.released(q.owner);need(len(paid)==1,'actual independently released paid Prospector Pick required');_,t,v=paid[0];request=t.request if type(self.issuer)is Issuer else t.quote.request;need((request.serial,request.discovery,v.receipt)==(q.serial,q.discovery,q.paidToolProof) and self.marker.durable(self.seat,self.tag)==q.markerProof,'exact independently earned discovery, paid issuer and durable marker source');return t,v
 def ingest(self,raw,tag,boot,tick):
  q=self._verify(raw,tag);self._issued(q);need(q.boot==boot and type(tick)is int and q.tick<=tick<=q.tick+20,'exact current native practical boot/clock')
  self.db.execute('BEGIN IMMEDIATE')
  try:
   prior=self.db.execute('SELECT raw,tag FROM events WHERE event=?',(q.event,)).fetchone()
   if prior is not None:
    need(prior==(raw,tag),'changed original supervised event');result=self.receipt(q.owner)
   else:
    row=self.db.execute('SELECT serial,session,boot,first,last,hits,receipt FROM progress WHERE owner=?',(q.owner,)).fetchone();need(row is None or row[0]==q.serial and row[6] is None,'actual practical already certified or foreign serial')
    need(row is None or (row[1],row[2])!=(q.session,q.boot) or q.tick>row[4],'same session supervised tick must strictly advance')
    hits=[] if row is None or (row[1],row[2])!=(q.session,q.boot) or not 8<=q.tick-row[4]<=14 else json.loads(row[5])
    if not hits:first=q.tick
    else:first=row[3]
    hits.append(q.event);self.db.execute('INSERT INTO events VALUES(?,?,?,?)',(q.event,q.owner,raw,tag));result=h(canonical(dict(source=self.source,owner=q.owner,serial=q.serial,marker=q.marker,paid=q.paidToolProof,discovery=q.discovery,hits=hits,first=first,last=q.tick))) if len(hits)==3 else None
    self.db.execute('INSERT INTO progress VALUES(?,?,?,?,?,?,?,?) ON CONFLICT(owner) DO UPDATE SET session=excluded.session,boot=excluded.boot,first=excluded.first,last=excluded.last,hits=excluded.hits,receipt=excluded.receipt',(q.owner,q.serial,q.session,q.boot,first,q.tick,canonical(hits),result))
   self.db.execute('COMMIT');return result
  except BaseException:self.db.execute('ROLLBACK');raise
 def receipt(self,owner):
  r=self.db.execute('SELECT serial,session,boot,first,last,hits,receipt FROM progress WHERE owner=?',(owner,)).fetchone()
  if r is None or r[6] is None:return None
  ids=json.loads(r[5]);need(len(ids)==3 and len(set(ids))==3,'exact supervised sequence');rows=[]
  for id in ids:
   row=self.db.execute('SELECT raw,tag FROM events WHERE event=? AND owner=?',(id,owner)).fetchone();need(row is not None,'missing original native supervised strike');q=self._verify(*row);self._issued(q);rows.append(q)
  q=rows[-1];need(all((x.owner,x.session,x.boot,x.serial,x.marker,x.paidToolProof,x.discovery)==(owner,r[1],r[2],r[0],q.marker,q.paidToolProof,q.discovery) for x in rows) and all(8<=y.tick-x.tick<=14 for x,y in zip(rows,rows[1:])) and (rows[0].tick,q.tick)==r[3:5] and r[6]==h(canonical(dict(source=self.source,owner=q.owner,serial=q.serial,marker=q.marker,paid=q.paidToolProof,discovery=q.discovery,hits=ids,first=r[3],last=r[4]))),'changed independently certified supervised sequence');return r[6]
 def enrollment_head(self,owner):
  practical=self.receipt(owner);need(practical is not None,'actual three supervised taps before paid harvest');paid=self.issuer.released(owner);need(len(paid)==1,'actual released paid issuer');_,t,v=paid[0];request=t.request if type(self.issuer)is Issuer else t.quote.request;return Head(owner,request.serial,v.receipt,practical,request.discovery,12)
