"""Corrected native marker one-shot spawn ledger, separate from any player inventory.
A native observation is not a durable saved entity receipt and cannot admit hits.
"""
from dataclasses import dataclass,asdict
from pathlib import Path
from contextlib import contextmanager
from hmac import digest,compare_digest
import sqlite3,os,json
from corrected_lockbank_source import Book,SCHEMA,h,canonical,need,SOURCE,TAG
from corrected_owner_fence import uid,sh
from final_gather_xp_journal import stable
NATIVE='origins/corrected-native-lockbank-marker-saved/1'
OFFLINE='origins/corrected-lockbank-offline-marker-candidate/1'
OFFLINE_REVIEW='origins/corrected-lockbank-offline-marker-review/1'
@dataclass(frozen=True)
class Seat:
 world:str;deployment:str;stage:str;geometry:str;packset:str;runtime:str;source:str;marker:str;nonce:str;generation:int;issued:int;expires:int
 def valid(self,b):
  return type(b) is Book and (self.stage,self.geometry,self.packset,self.source)==(b.sources.stage,b.sources.geometry,b.sources.packset,b.identity) and all(uid(x) for x in (self.world,self.deployment,self.marker,self.nonce)) and len({self.world,self.deployment,self.marker,self.nonce})==4 and sh(self.runtime) and type(self.generation) is int and self.generation==1 and type(self.issued) is int and type(self.expires) is int and 0<=self.issued<=self.expires<=self.issued+80<2**63
 def fields(self):return dict(schema=SCHEMA,legacy=SOURCE,**asdict(self))
def seal(seat,key):return digest(key,(SCHEMA+'\0').encode()+canonical(seat.fields()),'sha256')
def saved(seat,inserted,file_sha,entity_sha):
 return dict(schema=NATIVE,source=seat.source,seatSha=h(canonical(seat.fields())),marker=seat.marker,tag=TAG,position=[1398.13,67,318.5],width=0.65,height=1.2,response=True,inserted=inserted,entityFileSha=file_sha,entitySha=entity_sha)
class Journal:
 def __init__(self,path,b,world,deployment,runtime,key,native_key,*,create=False,offline_review_key=None):
  need(type(b) is Book and all(uid(x) for x in (world,deployment)) and world!=deployment and sh(runtime) and all(type(x) is bytes and len(x)==32 and any(x) for x in (key,native_key)) and key!=native_key,'exact independent corrected marker runtime keys')
  need(offline_review_key is None or type(offline_review_key)is bytes and len(offline_review_key)==32 and any(offline_review_key) and offline_review_key not in (key,native_key),'independent reviewed Lockbank OFF marker key')
  self.offline_review_key=offline_review_key;self.book=b;self.key=key;self.native=native_key;self.scope=(world,deployment,runtime,b.identity);p=Path(path).absolute();need(not p.is_symlink(),'no symlink')
  if create:fd=os.open(p,os.O_CREAT|os.O_EXCL|os.O_WRONLY,0o600);os.close(fd)
  need(p.is_file() and p.stat().st_nlink==1 and p.stat().st_mode&0o077==0,'private marker store');self.db=sqlite3.connect(p.as_uri()+'?mode=rw',uri=True,isolation_level=None);self.db.execute('PRAGMA journal_mode=DELETE');self.db.execute('PRAGMA synchronous=EXTRA')
  if create:
   with self.tx():
    self.db.execute('CREATE TABLE meta(world TEXT,deployment TEXT,runtime TEXT,source TEXT)');self.db.execute('INSERT INTO meta VALUES(?,?,?,?)',self.scope)
    self.db.execute('CREATE TABLE marker(id INTEGER PRIMARY KEY CHECK(id=1),seat BLOB,seal BLOB,phase TEXT,started INTEGER,observed INTEGER,raw BLOB,tag BLOB)')
   fd=os.open(p.parent,os.O_DIRECTORY);os.fsync(fd);os.close(fd)
  need(self.db.execute('SELECT * FROM meta').fetchall()==[self.scope],'foreign/historical scope')
  has=self.db.execute("SELECT 1 FROM sqlite_master WHERE type='table' AND name='offline_review_pin'").fetchone()
  if create and offline_review_key is not None:
   with self.tx():self.db.execute('CREATE TABLE offline_review_pin(pin TEXT PRIMARY KEY)');self.db.execute('INSERT INTO offline_review_pin VALUES(?)',(h(offline_review_key),))
   has=True
  need((has is None)==(offline_review_key is None) and (has is None or self.db.execute('SELECT pin FROM offline_review_pin').fetchall()==[(h(offline_review_key),)]),'no historical marker policy migration/repin')
 @contextmanager
 def tx(self):
  self.db.execute('BEGIN IMMEDIATE')
  try:yield;self.db.execute('COMMIT')
  except BaseException:self.db.execute('ROLLBACK');raise
 def close(self):self.db.close()
 def exact(self,s,t):
  need(type(s) is Seat and s.valid(self.book) and (s.world,s.deployment,s.runtime,s.source)==self.scope and type(t) is bytes and len(t)==32 and compare_digest(t,seal(s,self.key)),'exact corrected marker seat and independent signature')
 def row(self,s,t):
  self.exact(s,t);r=self.db.execute('SELECT seat,seal,phase,started,observed,raw,tag FROM marker WHERE id=1').fetchone();need(r is not None and r[:2]==(canonical(s.fields()),t),'unknown or different marker seat');return r
 def prepare(self,host,s,t):
  self.exact(s,t);need(stable(host.corrected_marker_activation_and_shape,s) is True,'exact actually authorized native-only source')
  with self.tx():need(self.db.execute('SELECT rowid FROM marker').fetchone() is None,'single physical marker already reserved; no automatic respawn');self.db.execute("INSERT INTO marker VALUES(1,?,?,'PREPARED',NULL,NULL,NULL,NULL)",(canonical(s.fields()),t))
 def claim(self,host,s,t,now):
  r=self.row(s,t);need(r[2]=='PREPARED' and type(now) is int and s.issued<=now<=s.expires and stable(host.corrected_marker_activation_and_shape,s) is True and stable(host.exact_marker_absent,s) is True,'exact one-shot native insertion')
  with self.tx():need(self.row(s,t)==r,'altered native marker reservation');self.db.execute("UPDATE marker SET phase='STARTED',started=? WHERE id=1",(now,))
  return True
 def observe(self,host,s,t,now):
  r=self.row(s,t);need(r[2]=='STARTED' and type(now) is int and r[3]<=now<=s.expires and stable(host.exact_marker_live,s) is True,'native actual one marker insertion must be present')
  with self.tx():need(self.row(s,t)==r,'altered native marker');self.db.execute("UPDATE marker SET phase='OBSERVED',observed=? WHERE id=1",(now,))
 def quarantine(self,s,t):
  r=self.row(s,t);need(r[2] in ('STARTED','OBSERVED','QUARANTINED'),'no native insertion to quarantine')
  with self.tx():need(self.row(s,t)==r,'changed marker reservation');self.db.execute("UPDATE marker SET phase='QUARANTINED' WHERE id=1")
 def recover(self,host,s,t,raw,tag):
  r=self.row(s,t);need(r[2] in ('OBSERVED','QUARANTINED') and type(r[4]) is int and type(raw) is bytes and len(raw)<=4096 and type(tag) is bytes and len(tag)==32 and compare_digest(tag,digest(self.native,(NATIVE+'\0').encode()+raw,'sha256')),'actual independent saved native entity proof required')
  d=json.loads(raw);file=d.get('entityFileSha');entity=d.get('entitySha');need(sh(file) and sh(entity) and canonical(saved(s,r[4],file,entity))==raw and stable(host.exact_marker_saved_entity,s,file,entity) is True,'exact same marker position/UUID/native type/durable file')
  with self.tx():need(self.row(s,t)==r,'altered native marker prior');self.db.execute("UPDATE marker SET phase='DURABLE',raw=?,tag=? WHERE id=1",(raw,tag))
  return h(raw)
 def _offline(self,s,t,raw,tag):
  self.exact(s,t);need(self.offline_review_key is not None and type(raw)is bytes and len(raw)<=8192 and type(tag)is bytes and len(tag)==32 and compare_digest(tag,digest(self.offline_review_key,(OFFLINE_REVIEW+'\0').encode()+raw,'sha256')),'independently reviewed OFF Lockbank marker')
  d=json.loads(raw);need(canonical(d)==raw and set(d)=={'schema','geometry','state','seat','tag','region','regionSha','entitySha'} and d['schema']==OFFLINE and d['state']=='OFF_REVIEW_REQUIRED' and d['geometry']==s.geometry and d['seat']==s.fields() and d['tag']==t.hex() and d['region']=='r.2.0.mca' and sh(d['regionSha']) and sh(d['entitySha']),'exact reviewed Lockbank companion bytes/seat')
  return d
 def import_reviewed_offline(self,s,t,raw,tag,world_dir,other_marker_ids,*,stopped=False):
  need(stopped is True and type(other_marker_ids) in (list,tuple) and len(set(other_marker_ids))==len(other_marker_ids) and all(map(uid,other_marker_ids)) and not {s.marker,s.nonce}.intersection(other_marker_ids),'explicit stopped candidate, separate approved marker identities')
  d=self._offline(s,t,raw,tag);root=Path(world_dir).absolute();entity=root/'entities';p=entity/d['region'];need(root.resolve()==root and entity.resolve()==entity and p.is_file() and not p.is_symlink() and p.stat().st_nlink==1 and p.stat().st_size<=64*1024*1024 and h(p.read_bytes())==d['regionSha'],'exact independently reviewed installed single Lockbank region bytes')
  with self.tx():need(self.db.execute('SELECT id FROM marker').fetchone() is None,'cannot overwrite prior live or OFF marker');self.db.execute("INSERT INTO marker VALUES(1,?,?,'DURABLE',NULL,NULL,?,?)",(canonical(s.fields()),t,raw,tag))
  return self.durable(s,t)
 def durable(self,s,t):
  r=self.row(s,t)
  if r[2]=='DURABLE' and r[3] is None and r[4] is None:
   d=self._offline(s,t,r[5],r[6]);return h(canonical([OFFLINE_REVIEW,h(r[5]),h(canonical(s.fields())),d['regionSha'],d['entitySha']]))
  need(r[2]=='DURABLE' and type(r[4]) is int and type(r[5]) is bytes and type(r[6]) is bytes and compare_digest(r[6],digest(self.native,(NATIVE+'\0').encode()+r[5],'sha256')),'no durable exact native marker')
  d=json.loads(r[5]);need(sh(d.get('entityFileSha')) and sh(d.get('entitySha')) and r[5]==canonical(saved(s,r[4],d['entityFileSha'],d['entitySha'])),'changed immutable native marker save')
  return h(r[5])
