"""Corrected native marker one-shot spawn ledger, separate from any player inventory.
A native observation is not a durable saved entity receipt and cannot admit hits.
"""
from dataclasses import dataclass,asdict
from pathlib import Path
from contextlib import contextmanager
from hmac import digest,compare_digest
import sqlite3,os,json
from corrected_food_source import Book as FoodBook,h,canonical,need
from corrected_starter_harvest_source import Book as StarterBook
SCHEMA="origins/corrected-native-resource-marker-source/1"
from corrected_owner_fence import uid,sh
from final_gather_xp_journal import stable
NATIVE='origins/corrected-native-resource-marker-saved/1'
OFFLINE='origins/corrected-offline-resource-marker-candidate/1'
OFFLINE_REVIEW='origins/corrected-offline-resource-marker-review/1'
@dataclass(frozen=True)
class Seat:
 world:str;deployment:str;stage:str;geometry:str;packset:str;runtime:str;source:str;kind:str;site:str;marker:str;nonce:str;generation:int;issued:int;expires:int
 def valid(self,b):
  return type(b) is Book and self.kind in b.books and self.source==b.books[self.kind].identity and self.site in b.books[self.kind].sites and (self.stage,self.geometry,self.packset)==(b.stage,b.geometry,b.packset) and all(uid(x) for x in (self.world,self.deployment,self.marker,self.nonce)) and len({self.world,self.deployment,self.marker,self.nonce})==4 and sh(self.runtime) and type(self.generation) is int and self.generation==1 and type(self.issued) is int and type(self.expires) is int and 0<=self.issued<=self.expires<=self.issued+80<2**63
 def fields(self):return dict(schema=SCHEMA,**asdict(self))
def seal(seat,key):return digest(key,(SCHEMA+'\0').encode()+canonical(seat.fields()),'sha256')
class Book:
 def __init__(self,food,starter,commercial=None):
  need(type(food) is FoodBook and type(starter) is StarterBook and (food.sources.stage,food.sources.geometry,food.sources.packset)==(starter.sources.stage,starter.sources.geometry,starter.sources.packset),'exact selected corrected two physical resource rosters')
  self.stage=food.sources.stage;self.geometry=food.sources.geometry;self.packset=food.sources.packset;self.books={'FOOD':food,'STARTER':starter};self.identity=h(canonical(dict(schema=SCHEMA,stage=self.stage,geometry=self.geometry,packset=self.packset,food=food.identity,starter=starter.identity)))
  if commercial is not None:
   from corrected_frostiron_source import Book as CommercialBook
   from types import SimpleNamespace
   need(type(commercial)is CommercialBook and (commercial.stage,commercial.geometry,commercial.packset)==(self.stage,self.geometry,self.packset),'exact corrected Woodland commercial marker source')
   coords={'west':(-1680.84,117.0,-1655.5),'lee':(-1677.84,117.0,-1656.5),'upper':(-1670.5,118.0,-1653.16)}
   self.books['FROSTIRON_SAMPLE']=SimpleNamespace(identity=commercial.identity,sites={k:SimpleNamespace(center=v,realm=1) for k,v in coords.items()})
   self.books['FROSTIRON_COMMERCIAL']=SimpleNamespace(identity=commercial.identity,sites={'commercial':SimpleNamespace(center=(-1692.81,85.18,-1966.5),realm=1)})
   self.identity=h(canonical(dict(schema=SCHEMA,stage=self.stage,geometry=self.geometry,packset=self.packset,food=food.identity,starter=starter.identity,commercial=commercial.identity)))
def saved(book,seat,inserted,file_sha,entity_sha):
 site=book.books[seat.kind].sites[seat.site];food=seat.kind=='FOOD';frost=seat.kind in ('FROSTIRON_SAMPLE','FROSTIRON_COMMERCIAL')
 tag=('origins.corrected.frostiron.' if frost else 'owfood.corrected.' if food else 'owstarter.corrected.')+seat.site
 width=(.36 if seat.kind=='FROSTIRON_COMMERCIAL' else .52) if frost else (0.55 if site.realm==1 else 0.52) if food else (0.55 if site.realm==2 else 0.5)
 height=(1.0 if seat.kind=='FROSTIRON_COMMERCIAL' else 1.2) if frost else (1.2 if site.realm==1 else 0.9) if food else 1.25
 return dict(schema=NATIVE,source=seat.source,seatSha=h(canonical(seat.fields())),kind=seat.kind,site=seat.site,marker=seat.marker,tag=tag,position=list(site.center),width=width,height=height,response=True,inserted=inserted,entityFileSha=file_sha,entitySha=entity_sha)
class Journal:
 def __init__(self,path,b,world,deployment,runtime,key,native_key,*,create=False,offline_review_key=None):
  need(type(b) is Book and all(uid(x) for x in (world,deployment)) and world!=deployment and sh(runtime) and all(type(x) is bytes and len(x)==32 and any(x) for x in (key,native_key)) and key!=native_key,'exact independent corrected marker runtime keys')
  need(offline_review_key is None or type(offline_review_key)is bytes and len(offline_review_key)==32 and any(offline_review_key) and offline_review_key not in (key,native_key),'independent reviewed OFF companion key')
  self.offline_review_key=offline_review_key
  self.book=b;self.key=key;self.native=native_key;self.scope=(world,deployment,runtime,b.identity);p=Path(path).absolute();need(not p.is_symlink(),'no symlink')
  if create:fd=os.open(p,os.O_CREAT|os.O_EXCL|os.O_WRONLY,0o600);os.close(fd)
  need(p.is_file() and p.stat().st_nlink==1 and p.stat().st_mode&0o077==0,'private marker store');self.db=sqlite3.connect(p.as_uri()+'?mode=rw',uri=True,isolation_level=None);self.db.execute('PRAGMA journal_mode=DELETE');self.db.execute('PRAGMA synchronous=EXTRA')
  if create:
   with self.tx():
    self.db.execute('CREATE TABLE meta(world TEXT,deployment TEXT,runtime TEXT,source TEXT)');self.db.execute('INSERT INTO meta VALUES(?,?,?,?)',self.scope)
    self.db.execute('CREATE TABLE marker(site TEXT PRIMARY KEY,marker TEXT UNIQUE,nonce TEXT UNIQUE,seat BLOB,seal BLOB,phase TEXT,started INTEGER,observed INTEGER,raw BLOB,tag BLOB)')
   fd=os.open(p.parent,os.O_DIRECTORY);os.fsync(fd);os.close(fd)
  need(self.db.execute('SELECT * FROM meta').fetchall()==[self.scope],'foreign/historical scope')
  has=self.db.execute("SELECT 1 FROM sqlite_master WHERE type='table' AND name='offline_review_pin'").fetchone()
  if create and offline_review_key is not None:
   with self.tx():self.db.execute('CREATE TABLE offline_review_pin(pin TEXT PRIMARY KEY)');self.db.execute('INSERT INTO offline_review_pin VALUES(?)',(h(offline_review_key),))
   has=True
  need((has is None)==(offline_review_key is None) and (has is None or self.db.execute('SELECT pin FROM offline_review_pin').fetchall()==[(h(offline_review_key),)]),'no automatic OFF candidate authority migration/repin')
 @contextmanager
 def tx(self):
  self.db.execute('BEGIN IMMEDIATE')
  try:yield;self.db.execute('COMMIT')
  except BaseException:self.db.execute('ROLLBACK');raise
 def close(self):self.db.close()
 def exact(self,s,t):
  need(type(s) is Seat and s.valid(self.book) and (s.world,s.deployment,s.runtime,self.book.identity)==self.scope and type(t) is bytes and len(t)==32 and compare_digest(t,seal(s,self.key)),'exact corrected marker seat and independent signature')
 def row(self,s,t):
  self.exact(s,t);r=self.db.execute('SELECT seat,seal,phase,started,observed,raw,tag FROM marker WHERE site=?',(s.kind+":"+s.site,)).fetchone();need(r is not None and r[:2]==(canonical(s.fields()),t),'unknown or different marker seat');return r
 def prepare(self,host,s,t):
  self.exact(s,t);need(stable(host.corrected_marker_activation_and_shape,s) is True,'exact actually authorized native-only source')
  with self.tx():need(self.db.execute('SELECT 1 FROM marker WHERE site=? OR marker=? OR nonce=?',(s.kind+":"+s.site,s.marker,s.nonce)).fetchone() is None,'single physical marker already reserved; no automatic respawn');self.db.execute("INSERT INTO marker VALUES(?,?,?,?,?,'PREPARED',NULL,NULL,NULL,NULL)",(s.kind+":"+s.site,s.marker,s.nonce,canonical(s.fields()),t))
 def claim(self,host,s,t,now):
  r=self.row(s,t);need(r[2]=='PREPARED' and type(now) is int and s.issued<=now<=s.expires and stable(host.corrected_marker_activation_and_shape,s) is True and stable(host.exact_marker_absent,s) is True,'exact one-shot native insertion')
  with self.tx():need(self.row(s,t)==r,'altered native marker reservation');self.db.execute("UPDATE marker SET phase='STARTED',started=? WHERE site=?",(now,s.kind+":"+s.site))
  return True
 def observe(self,host,s,t,now):
  r=self.row(s,t);need(r[2]=='STARTED' and type(now) is int and r[3]<=now<=s.expires and stable(host.exact_marker_live,s) is True,'native actual one marker insertion must be present')
  with self.tx():need(self.row(s,t)==r,'altered native marker');self.db.execute("UPDATE marker SET phase='OBSERVED',observed=? WHERE site=?",(now,s.kind+":"+s.site))
 def quarantine(self,s,t):
  r=self.row(s,t);need(r[2] in ('STARTED','OBSERVED','QUARANTINED'),'no native insertion to quarantine')
  with self.tx():need(self.row(s,t)==r,'changed marker reservation');self.db.execute("UPDATE marker SET phase='QUARANTINED' WHERE site=?",(s.kind+":"+s.site,))
 def recover(self,host,s,t,raw,tag):
  r=self.row(s,t);need(r[2] in ('OBSERVED','QUARANTINED') and type(r[4]) is int and type(raw) is bytes and len(raw)<=4096 and type(tag) is bytes and len(tag)==32 and compare_digest(tag,digest(self.native,(NATIVE+'\0').encode()+raw,'sha256')),'actual independent saved native entity proof required')
  d=json.loads(raw);file=d.get('entityFileSha');entity=d.get('entitySha');need(sh(file) and sh(entity) and canonical(saved(self.book,s,r[4],file,entity))==raw and stable(host.exact_marker_saved_entity,s,file,entity) is True,'exact same marker position/UUID/native type/durable file')
  with self.tx():need(self.row(s,t)==r,'altered native marker prior');self.db.execute("UPDATE marker SET phase='DURABLE',raw=?,tag=? WHERE site=?",(raw,tag,s.kind+":"+s.site))
  return h(raw)
 def import_reviewed_offline(self,raw,tag,world_dir,approved,*,stopped=False):
  """Separate signed reviewed offline candidate. No live insertion is claimed.
  Requires exact installed immutable companion, all 22 seats and explicit
  stopped-world deployment. Never overwrites an existing journal row."""
  need(stopped is True and self.offline_review_key is not None and type(raw)is bytes and 1<=len(raw)<=100000 and type(tag)is bytes and len(tag)==32 and compare_digest(tag,digest(self.offline_review_key,(OFFLINE_REVIEW+'\0').encode()+raw,'sha256')),'explicit separately reviewed offline companion')
  d=json.loads(raw);need(canonical(d)==raw and set(d)=={'schema','geometry','state','entityRegions','markers'} and d['schema']==OFFLINE and d['geometry']==self.book.geometry and d['state']=='OFF_REVIEW_REQUIRED' and type(d['markers'])is list and len(d['markers'])==22,'exact reviewed offline candidate wire')
  actual={s.kind+':'+s.site:(s,t) for s,t in approved};need(len(actual)==22 and set(actual)=={kind+':'+site for kind,b in self.book.books.items() for site in b.sites},'exact independently authorized complete candidate roster')
  root=Path(world_dir).absolute();entity=root/'entities';need(root.is_dir() and root.resolve()==root and entity.is_dir() and entity.resolve()==entity,'exact stopped deployed entity companion')
  files=d['entityRegions'];need(type(files)is dict and len(files)>0 and all(sh(v) for v in files.values()),'exact companion file roster')
  import re
  need(set(files)=={p.name for p in entity.iterdir()} and all(re.fullmatch(r'r\.-?[0-9]+\.-?[0-9]+\.mca',x) for x in files),'no additional or wrong companion regions')
  for name,sha in files.items():
   p=entity/name;need(p.is_file() and not p.is_symlink() and p.stat().st_nlink==1 and p.stat().st_size<=64*1024*1024 and h(p.read_bytes())==sha,'exact reviewed installed companion bytes')
  pending=[]
  for row in d['markers']:
   sd=dict(row['seat']);sd.pop('schema');s=Seat(**sd);t=bytes.fromhex(row['tag']);self.exact(s,t);need(actual.pop(s.kind+':'+s.site)==(s,t),'exact independently authorized candidate seat')
   self._offline_row(raw,tag,s,t);pending.append((s,t))
  need(not actual,'all authorized candidate markers')
  with self.tx():
   for s,t in pending:
    need(self.db.execute('SELECT 1 FROM marker WHERE site=? OR marker=? OR nonce=?',(s.kind+':'+s.site,s.marker,s.nonce)).fetchone() is None,'existing marker cannot be overwritten by offline candidate')
    self.db.execute("INSERT INTO marker VALUES(?,?,?,?,?,'DURABLE',NULL,NULL,?,?)",(s.kind+':'+s.site,s.marker,s.nonce,canonical(s.fields()),t,raw,tag))
  return len(pending)
 def _offline_row(self,raw,tag,s,t):
  need(self.offline_review_key is not None and type(raw)is bytes and 1<=len(raw)<=100000 and type(tag)is bytes and len(tag)==32 and compare_digest(tag,digest(self.offline_review_key,(OFFLINE_REVIEW+'\0').encode()+raw,'sha256')),'retained independent OFF review')
  d=json.loads(raw);need(canonical(d)==raw and d.get('schema')==OFFLINE and d.get('geometry')==self.book.geometry and d.get('state')=='OFF_REVIEW_REQUIRED','exact OFF candidate geometry')
  rows=[r for r in d['markers'] if r['seat']==s.fields()]
  need(len(rows)==1,'exact retained offline seat');row=rows[0]
  import math
  x,_,z=self.book.books[s.kind].sites[s.site].center
  region=f'r.{math.floor(x/512)}.{math.floor(z/512)}.mca'
  need(set(row)=={'seat','tag','region','entitySha'} and row['region']==region and row['tag']==t.hex() and sh(row['entitySha']) and sh(d['entityRegions'].get(row['region'])),'exact retained offline native entity proof')
  return h(canonical([OFFLINE_REVIEW,h(raw),h(canonical(s.fields())),d['entityRegions'][row['region']],row['entitySha']]))
 def durable(self,s,t):
  r=self.row(s,t)
  if r[2]=='DURABLE' and r[3] is None and r[4] is None:return self._offline_row(r[5],r[6],s,t)
  need(r[2]=='DURABLE' and type(r[4]) is int and type(r[5]) is bytes and type(r[6]) is bytes and compare_digest(r[6],digest(self.native,(NATIVE+'\0').encode()+r[5],'sha256')),'no durable exact native marker')
  d=json.loads(r[5]);need(sh(d.get('entityFileSha')) and sh(d.get('entitySha')) and r[5]==canonical(saved(self.book,s,r[4],d['entityFileSha'],d['entitySha'])),'changed immutable native marker save')
  return h(r[5])
 def resolve(self,kind,site,marker,proof):
  """Typed read-only actual saved marker authority; never synthesize a proof."""
  r=self.db.execute('SELECT seat,seal FROM marker WHERE site=? AND marker=? AND phase=?',(kind+':'+site,marker,'DURABLE')).fetchone();need(r is not None,'actual durable corrected resource marker missing')
  d=json.loads(r[0]);d.pop('schema');s=Seat(**d);need(s.kind==kind and s.site==site and s.marker==marker and self.durable(s,r[1])==proof,'wrong exact actual saved marker receipt');return s
