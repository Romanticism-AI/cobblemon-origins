"""Fresh corrected starter-tool and first-field stock proposal.
Original canonical carrier/name/model preserved; physical owner/serial NBT added
to prevent swapping an unowned legacy item into a new corrected custody claim.
"""
from pathlib import Path
from zipfile import ZipFile
from io import BytesIO
from dataclasses import dataclass,asdict,replace
from contextlib import contextmanager
from hmac import digest,compare_digest
from uuid import UUID
import sys,os,json,sqlite3
from corrected_profession_sources import CorrectedSources,GEOMETRY,PACKSET,h,canonical,need
from corrected_owner_fence import CorrectedOwnerFenceJournal,Plan,Settlement,uid,sh
from final_gather_node_coordinator import Cell,inventory_digest,commodity
from final_gather_xp_journal import stable
from stage33_cook_paid import fingerprint
from stage33_gather_continuity import TOOLS as ORIGINAL
ISSUER='795be15eb27267a04643477bc9e2ec7cc8a58947a6b1ab7de711dad9311d25d3'
SCHEMA='origins/corrected-starter-acquisition/1';WIRE=SCHEMA+'/native'
KEYS={1:'owze_dur',2:'owrh_uses2',3:'owrh_uses3'}
REALM={1:'articuno',2:'zapdos',3:'moltres'}
MATS={1:'frostpine_timber',2:'stormfern_fiber',3:'blackglass_copper'}
COURTS={1:(-1176,116,-502,'polished_andesite'),2:(672,79,290,'andesite'),3:(-896,104,673,'polished_tuff')}
def uuid_nbt(v):
 n=UUID(v).int;v=[(n>>k)&0xffffffff for k in (96,64,32,0)];return '[I;'+','.join(str(x if x<2**31 else x-2**32) for x in v)+']'
def tool_text(realm,owner,serial):
 need(realm in KEYS and uid(owner) and uid(serial) and owner!=serial,'exact issued native owner/serial')
 text=ORIGINAL[KEYS[realm]][2];i=text.index('{',text.index('minecraft:custom_data')+1);custom='origins_issued:{owner:'+uuid_nbt(owner)+',realm:'+str(realm)+',schema:1,serial:'+uuid_nbt(serial)+'}'
 # Native NBT sorts compound keys lexically: origins_issued before legacy stillwing/realm_harvest.
 return text[:i+1]+custom+','+text[i+1:]
def tool_sha(realm,owner,serial):return fingerprint(tool_text(realm,owner,serial))
class Book:
 def __init__(self,stage,terrain,providers):
  self.sources=CorrectedSources(stage,terrain,providers)
  with ZipFile(BytesIO(providers)) as z:
   raw=z.read('REVIEW_ONLY/Providers/ORIGINS-Canonical-Tools-OFF.zip');need(h(raw)==ISSUER,'exact canonical original tool source')
  with ZipFile(BytesIO(raw)) as z:
   for realm,name in REALM.items():
    pre='data/origins_canonical_tool_issue/function/';q=z.read(pre+'issue/'+name+'.mcfunction');court=z.read(pre+'court/'+name+'.mcfunction');x,y,zv,floor=COURTS[realm]
    need(q.count(b'run item replace entity @s')==36 and b'tag=!owxt.issued' in q and f'block {x} {y-1} {zv} minecraft:{floor}'.encode() in court and f'function origins_canonical_arrival:pad/{name}'.encode() in court,'canonical native issue court/custody rules changed')
  self.identity=h(canonical(dict(schema=SCHEMA,stage=self.sources.stage,geometry=self.sources.geometry,packset=self.sources.packset,issuer=ISSUER,ownerTag='origins_issued/1',courts=COURTS)))
@dataclass(frozen=True)
class Tool:
 owner:str;realm:int;serial:str;nativeUnitSha:str;issuerWitness:str;uses:int;revision:int;last:str
 def valid(self):return uid(self.owner) and self.realm in KEYS and uid(self.serial) and self.owner!=self.serial and self.nativeUnitSha==tool_sha(self.realm,self.owner,self.serial) and sh(self.issuerWitness) and type(self.uses) is int and 0<=self.uses<=12 and type(self.revision) is int and self.revision>=1 and uid(self.last)
@dataclass(frozen=True)
class Issue:
 owner:str;world:str;deployment:str;session:str;nonce:str;realm:int;role:int;serial:str;tick:int;selected:int;originClassProof:str;issuerWitness:str
@dataclass(frozen=True)
class Order:
 request:Issue;before:tuple;after:tuple;slot:int;tool:Tool
@dataclass(frozen=True)
class Wire:raw:bytes;tag:bytes
def project(q,cells):
 need(type(q) is Issue and all(uid(v) for v in (q.owner,q.world,q.deployment,q.session,q.nonce,q.serial)) and len({q.owner,q.world,q.deployment,q.session,q.nonce,q.serial})==6 and q.realm in KEYS and type(q.role) is int and 1<=q.role<=6 and type(q.tick) is int and 0<=q.tick<2**63-100 and type(q.selected) is int and 0<=q.selected<=8 and sh(q.originClassProof) and sh(q.issuerWitness),'exact corrected authenticated class and native tool issue')
 inventory_digest(cells);free=[i for i,c in enumerate(cells[:36]) if c is None];need(free,'preexisting vacant starter tool slot')
 t=Tool(q.owner,q.realm,q.serial,tool_sha(q.realm,q.owner,q.serial),q.issuerWitness,12,1,q.nonce);need(t.valid() and all(c is None or c.digest!=t.nativeUnitSha for c in cells),'duplicate corrected issued tool')
 a=list(cells);a[free[0]]=Cell(t.nativeUnitSha,1,None,None);return Order(q,cells,tuple(a),free[0],t)
def intent(book,t):return h(canonical(dict(schema=SCHEMA,source=book.identity,order=asdict(t))))
def fields(book,t,s,tick):
 q=t.request;need(type(s) is Plan and s.valid() and (s.stage,s.geometry,s.packset,s.owner,s.world,s.deployment,s.session,s.nonce,s.lane)==(book.sources.stage,book.sources.geometry,book.sources.packset,q.owner,q.world,q.deployment,q.session,q.nonce,'TOOL_ISSUE') and s.intent==intent(book,t) and s.observed<=q.tick<=tick<=q.tick+40,'exact corrected TOOL_ISSUE scope')
 return dict(schema=WIRE,source=book.identity,issuer=ISSUER,stage=s.stage,geometry=s.geometry,packset=s.packset,world=q.world,deployment=q.deployment,owner=q.owner,session=q.session,nonce=q.nonce,realm=q.realm,role=q.role,serial=q.serial,requestTick=q.tick,tick=tick,selected=q.selected,slot=t.slot,originClassProof=q.originClassProof,issuerWitness=q.issuerWitness,toolUnitSHA=t.tool.nativeUnitSha,wearAfter=12,inventoryBefore=inventory_digest(t.before),inventoryAfter=inventory_digest(t.after),sharedRevision=s.revision,fencePlanSha=h(canonical(s.body())),intent=s.intent)
def verify(book,t,s,tick,wire,key):
 need(type(wire) is Wire and type(wire.raw) is bytes and len(wire.raw)<=8192 and type(wire.tag) is bytes and len(wire.tag)==32 and compare_digest(wire.tag,digest(key,(WIRE+'\0').encode()+wire.raw,'sha256')),'exact signed corrected native starter issue')
 d=json.loads(wire.raw);file=d.pop('nativeFileSha',None);need(sh(file) and d==fields(book,t,s,tick),'exact same file starter tool issue');return Settlement(s,h(wire.raw),file,tick)
def decode(raw):
 d=json.loads(raw);q=Issue(**d['request']);cells=tuple(None if c is None else Cell(**c) for c in d['before']);t=project(q,cells);need(canonical(asdict(t))==raw,'changed immutable corrected tool issue');return t
class Journal:
 def __init__(self,path,book,shared,key,*,create=False):
  need(type(book) is Book and type(shared) is CorrectedOwnerFenceJournal and (book.sources.stage,book.sources.geometry,book.sources.packset)==(shared.stage,shared.geometry,shared.packset) and type(key) is bytes and len(key)==32 and any(key) and key not in (*shared.keys.values(),shared._coordinator),'fresh corrected acquisition scope and independent key');self.book=book;self.shared=shared;self.key=key;p=Path(path).absolute();need(not p.is_symlink(),'no journal symlink')
  if create:fd=os.open(p,os.O_CREAT|os.O_EXCL|os.O_WRONLY,0o600);os.close(fd)
  need(p.is_file() and p.stat().st_nlink==1 and p.stat().st_mode&0o077==0,'private exact tool ledger');self.db=sqlite3.connect(p.as_uri()+'?mode=rw',uri=True,isolation_level=None,timeout=5);self.db.execute('PRAGMA journal_mode=DELETE');self.db.execute('PRAGMA synchronous=EXTRA')
  if create:
   with self.tx():
    self.db.execute('CREATE TABLE meta(scope TEXT,world TEXT,deployment TEXT)');self.db.execute('INSERT INTO meta VALUES(?,?,?)',(book.identity,shared.world,shared.deployment))
    self.db.execute('CREATE TABLE issue(owner TEXT PRIMARY KEY,serial TEXT UNIQUE,issuer TEXT UNIQUE,nonce TEXT UNIQUE,document BLOB,scope BLOB,phase TEXT,started INTEGER,saved INTEGER,raw BLOB,tag BLOB,file TEXT UNIQUE,receipt TEXT UNIQUE)')
   fd=os.open(p.parent,os.O_DIRECTORY);os.fsync(fd);os.close(fd)
  need(self.db.execute('SELECT * FROM meta').fetchall()==[(book.identity,shared.world,shared.deployment)],'foreign historical acquisition')
 @contextmanager
 def tx(self):
  self.db.execute('BEGIN IMMEDIATE')
  try:yield;self.db.execute('COMMIT')
  except BaseException:self.db.execute('ROLLBACK');raise
 def close(self):self.db.close()
 def prepare(self,host,q,s):
  need(stable(host.exact_corrected_native_origin_class_and_issue_court,q,self.book.identity) is True and stable(host.exact_no_native_issued_or_historical_starter,q) is True,'actual corrected class, court, no prior issuer');t=project(q,stable(host.exact_starter_inventory,q));fields(self.book,t,s,q.tick)
  with self.tx():
   need((q.world,q.deployment)==(self.shared.world,self.shared.deployment) and self.shared.outstanding(q.owner) is None and self.db.execute('SELECT 1 FROM issue WHERE owner=? OR serial=? OR issuer=? OR nonce=?',(q.owner,q.serial,q.issuerWitness,q.nonce)).fetchone() is None,'duplicate or foreign initial issuer')
   self.db.execute("INSERT INTO issue VALUES(?,?,?,?,?,?,'PREPARED',NULL,NULL,NULL,NULL,NULL,NULL)",(q.owner,q.serial,q.issuerWitness,q.nonce,canonical(asdict(t)),canonical(s.body())))
  return t
 def row(self,s):
  r=self.db.execute('SELECT phase,document,scope,started,saved,raw,tag,file,receipt FROM issue WHERE owner=?',(s.owner,)).fetchone();need(r is not None and r[2]==canonical(s.body()),'exact corrected initial tool issue absent');t=decode(r[1]);fields(self.book,t,s,t.request.tick);return r,t
 def start(self,host,s):
  r,t=self.row(s);held=self.shared.outstanding(s.owner);need(r[0]=='PREPARED' and held is not None and held[0]==s and held[1]=='started' and stable(host.exact_corrected_native_origin_class_and_issue_court,t.request,self.book.identity) is True and stable(host.exact_no_native_issued_or_historical_starter,t.request) is True and stable(host.exact_starter_inventory,t.request)==t.before and stable(host.exact_starter_issue_frozen,t,s) is True,'actual shared native STARTED starter tool')
  with self.tx():need(self.row(s)==(r,t),'changed prior starter issue');self.db.execute("UPDATE issue SET phase='STARTED',started=? WHERE owner=?",(held[2],s.owner))
  return t
 def durable(self,s):
  r,t=self.row(s);need(r[0]=='COMMITTED' and type(r[3]) is int and type(r[4]) is int and r[3]<=r[4]<=r[3]+40,'durable actual native tool issue absent');v=verify(self.book,t,s,r[4],Wire(r[5],r[6]),self.key);need((v.native_file,v.receipt)==r[7:9],'changed durable native starter receipt');return v
 def recover(self,host,s):
  r,t=self.row(s)
  if r[0]=='COMMITTED':return self.durable(s)
  held=self.shared.outstanding(s.owner);need(r[0]=='STARTED' and held is not None and held[0]==s and held[1] in ('started','quarantined') and held[2]==r[3],'actual native issue dispatch absent')
  tick=stable(host.exact_starter_saved_tick,t);need(type(tick) is int and r[3]<=tick<=r[3]+40,'exact native starter saved clock');w=stable(host.exact_starter_native_wire,t);v=verify(self.book,t,s,tick,w,self.key)
  need(stable(host.exact_starter_inventory,t.request)==t.after and stable(host.exact_starter_issue_same_file,t,s,v.native_file) is True,'exact actual native tool same-file')
  with self.tx():need(self.row(s)==(r,t) and self.shared.outstanding(s.owner)==held,'changed exact native issue');self.db.execute("UPDATE issue SET phase='COMMITTED',saved=?,raw=?,tag=?,file=?,receipt=? WHERE owner=?",(tick,w.raw,w.tag,v.native_file,v.receipt,s.owner))
  return v
 def custody(self,owner):
  row=self.db.execute("SELECT scope FROM issue WHERE owner=? AND phase='COMMITTED'",(owner,)).fetchone();need(row is not None,'no corrected earned starter tool')
  d=json.loads(row[0]);d.pop('schema');s=Plan(**d);_,t=self.row(s);v=self.durable(s);permit=self.shared.release_permit(s);need(permit is not None and permit.payload==canonical(dict(plan=s.body(),phase='SETTLED',tick=v.settled_tick,receipt=v.receipt)),'unreleased corrected initial tool');return dict(owner=owner,realm=t.tool.realm,toolSerial=t.tool.serial,toolUnitSHA=t.tool.nativeUnitSha,toolIssueSHA=v.receipt,wearBefore=12,source=self.book.identity)
