"""Separate exact paid Lockbank Prospector Pick order. OFF until native writer,
independently earned discovery, real graded material ledger and shared owner
fence are all composed. No conversion of starter training tool/XP."""
from dataclasses import dataclass,asdict,replace
from pathlib import Path
from hmac import digest,compare_digest
from corrected_owner_fence import Plan,Settlement,canonical,need,uid,sh
from corrected_starter_harvest import Cell,inventory_digest,commodity
from corrected_lockbank_discovery import Journal as Discovery,h
from corrected_lockbank_paid import tool_text
from stage33_cook_paid import fingerprint
import json,os,sqlite3
DOMAIN='origins/corrected-lockbank-paid-pick-issuer/1'
WIRE=DOMAIN+'/native'
KEYS=('stormfern_fiber','stormfern_wrap')
def material_unit(k,g):
 from corrected_starter_parts import part_digest
 return commodity(k,g) if k==KEYS[0] else part_digest(k,g)
@dataclass(frozen=True)
class Request:
 owner:str;world:str;deployment:str;session:str;nonce:str;serial:str;tick:int;selected:int;profileSha:str;originPaidSha:str;discovery:str;stationSha:str;level:int
@dataclass(frozen=True)
class Order:
 request:Request;before:tuple;after:tuple;slot:int;debits:tuple;custody:str
def project(q,cells,custody):
 need(type(q)is Request and all(uid(x) for x in (q.owner,q.world,q.deployment,q.session,q.nonce,q.serial)) and len({q.owner,q.world,q.deployment,q.session,q.nonce,q.serial})==6 and type(q.tick)is int and 0<=q.tick<2**63-80 and type(q.selected)is int and 0<=q.selected<9 and all(map(sh,(q.profileSha,q.originPaidSha,q.discovery,q.stationSha,custody))) and type(q.level)is int and 3<=q.level<=10,'exact corrected paid Zapdos pick order')
 inventory_digest(cells);slots=[i for i,c in enumerate(cells[:36]) if c is None];need(slots,'exact existing empty inventory slot');cells=list(cells);debits=[]
 def count(k):return sum(c.count for c in cells[:36] if c and c.key==k and c.grade==1 and c.digest==material_unit(k,1))
 need(count(KEYS[0])>=2 and count(KEYS[1])>=2,'exact Q1 Fiber×2 and Wrap×2 (one Wrap reserve)')
 original=tuple(cells)
 for k,n in ((KEYS[0],2),(KEYS[1],1)):
  for i,c in enumerate(cells[:36]):
   if n and c and (c.key,c.grade,c.digest)==(k,1,material_unit(k,1)):
    take=min(n,c.count);debits.append((i,k,1,take));cells[i]=None if c.count==take else replace(c,count=c.count-take);n-=take
  need(n==0,'exact grade payment')
 cells[slots[0]]=Cell(fingerprint(tool_text(q.owner,q.serial,12)),1,None,None)
 return Order(q,original,tuple(cells),slots[0],tuple(debits),custody)
def intent(source,t):return h(canonical(dict(schema=DOMAIN,source=source,order=asdict(t))))
def fields(source,t,p,tick):
 q=t.request;need(type(p)is Plan and p.valid() and p.lane=='TOOL_ISSUE' and (p.owner,p.world,p.deployment,p.session,p.nonce,p.observed,p.intent)==(q.owner,q.world,q.deployment,q.session,q.nonce,q.tick,intent(source,t)) and type(tick)is int and q.tick<=tick<=min(q.tick+40,p.expires+40),'exact distinct corrected paid pick order scope')
 return dict(schema=WIRE,source=source,plan=p.body(),serial=q.serial,slot=t.slot,selected=q.selected,profileSha=q.profileSha,originPaidSha=q.originPaidSha,discovery=q.discovery,stationSha=q.stationSha,level=q.level,custody=t.custody,tick=tick,uses=12,debits=t.debits,beforeSha=inventory_digest(t.before),afterSha=inventory_digest(t.after))
def decode(raw):
 d=json.loads(raw);q=Request(**d['request']);t=project(q,tuple(None if c is None else Cell(**c) for c in d['before']),d['custody']);need(canonical(asdict(t))==raw,'changed exact paid pick order');return t
class Journal:
 def __init__(self,path,discovery,material,key,*,create=False):
  from corrected_starter_material_budget import MaterialBudget
  need(type(discovery)is Discovery and type(material)is MaterialBudget and discovery.scope[:2]==(material.shared.world,material.shared.deployment) and discovery.book.stage==material.shared.stage and discovery.book.geometry==material.shared.geometry and discovery.book.packset==material.shared.packset and type(key)is bytes and len(key)==32 and any(key) and key not in (discovery.key,material.h.issue.key,material.h.hit_key,material.h.native_key,material.p.key,material.w._key,material.r.craft_key,material.r.repair_key,*material.shared.keys.values(),material.shared._coordinator),'independent exact paid Lockbank issuer')
  self.discovery=discovery;self.material=material;self.shared=material.shared;self.key=key
  self.source=h(canonical(dict(schema=DOMAIN,discovery=discovery.book.identity,lockbank=discovery.book.lockbank.identity,stage=self.shared.stage,geometry=self.shared.geometry,packset=self.shared.packset,recipe='origins_workshop:lockbank_prospector_pick/q1',inputs=((KEYS[0],1,2),(KEYS[1],1,1)),reserve=((KEYS[1],1,1),),uses=12,court=(672,79,290),inventory='main-36')))
  p=Path(path).absolute();need(not p.is_symlink(),'private exact Lockbank issuer journal')
  if create:fd=os.open(p,os.O_CREAT|os.O_EXCL|os.O_WRONLY,0o600);os.close(fd)
  need(p.is_file() and p.stat().st_nlink==1 and p.stat().st_mode&0o077==0,'private paid Lockbank issuer');self.db=sqlite3.connect(p.as_uri()+'?mode=rw',uri=True,isolation_level=None,timeout=5);self.db.execute('PRAGMA synchronous=EXTRA')
  identity=canonical(dict(source=self.source,scope=discovery.scope,keyPin=h(key)))
  if create:self.db.execute('CREATE TABLE meta(identity BLOB)');self.db.execute('INSERT INTO meta VALUES(?)',(identity,));self.db.execute('CREATE TABLE orders(owner PRIMARY KEY,nonce UNIQUE,serial UNIQUE,plan BLOB,orderRaw BLOB,phase TEXT,started INTEGER,saved INTEGER,raw BLOB,tag BLOB,file TEXT UNIQUE,receipt TEXT UNIQUE)')
  need(self.db.execute('SELECT identity FROM meta').fetchall()==[(identity,)],'no historical issuer repin')
 def close(self):self.db.close()
 def tx(self):return __import__('contextlib').contextmanager(self._tx)()
 def _tx(self):
  self.db.execute('BEGIN IMMEDIATE')
  try:yield;self.db.execute('COMMIT')
  except BaseException:self.db.execute('ROLLBACK');raise
 def preview(self,host,q):
  from final_gather_xp_journal import stable
  need(self.material.lockbank_issuer is self and self.material.lockbank_grade_issuer is None and (q.world,q.deployment)==(self.shared.world,self.shared.deployment) and self.discovery.receipt(q.owner)==q.discovery and stable(host.exact_native_lockbank_issuer_gate,q,self.source) is True,'actual independently earned Reedglass discovery and paid Zapdos native court')
  stock,evidence=self.material.ledger(q.owner);need(stock.get((KEYS[0],1),0)>=2 and stock.get((KEYS[1],1),0)>=2,'independently earned exact Q1 Fiber and two Wraps required')
  custody=h(canonical(dict(source=self.source,material=evidence,owner=q.owner,nonce=q.nonce,counts=((KEYS[0],1,2),(KEYS[1],1,2)))))
  return project(q,stable(host.native_lockbank_issuer_inventory,q),custody)
 def prepare(self,host,q,p):
  t=self.preview(host,q);fields(self.source,t,p,q.tick);need((p.stage,p.geometry,p.packset)==(self.shared.stage,self.shared.geometry,self.shared.packset) and self.shared.outstanding(q.owner) is None,'exact no outstanding paid member source')
  with self.tx():need(self.db.execute('SELECT 1 FROM orders WHERE owner=? OR nonce=? OR serial=?',(q.owner,q.nonce,q.serial)).fetchone() is None,'one paid Prospector Pick per actor, no repeat or alias');self.db.execute("INSERT INTO orders VALUES(?,?,?,?,?,'PREPARED',NULL,NULL,NULL,NULL,NULL,NULL)",(q.owner,q.nonce,q.serial,canonical(p.body()),canonical(asdict(t))))
  return t
 def row(self,p):
  r=self.db.execute('SELECT phase,plan,orderRaw,started,saved,raw,tag,file,receipt FROM orders WHERE nonce=?',(p.nonce,)).fetchone();need(r is not None and r[1]==canonical(p.body()),'exact immutable paid pick order');t=decode(r[2]);fields(self.source,t,p,t.request.tick);return r,t
 def start(self,host,p):
  from final_gather_xp_journal import stable
  r,t=self.row(p);held=self.shared.outstanding(p.owner);need(r[0]=='PREPARED' and held is not None and held[:2]==(p,'started') and self.preview(host,t.request)==t and stable(host.exact_native_lockbank_issuer_frozen,t,p) is True,'exact paid pick owner frozen before write')
  with self.tx():need(self.row(p)==(r,t),'changed paid pick order');self.db.execute("UPDATE orders SET phase='STARTED',started=? WHERE nonce=?",(held[2],p.nonce))
  return t
 def verify(self,p,t,tick,raw,tag):
  need(type(raw)is bytes and 1<=len(raw)<=8192 and type(tag)is bytes and len(tag)==32 and compare_digest(tag,digest(self.key,(WIRE+'\0').encode()+raw,'sha256')),'actual independently signed same-file paid Lockbank issuer');d=json.loads(raw);file=d.pop('nativeFileSha');need(sh(file) and canonical(dict(d,nativeFileSha=file))==raw and canonical(d)==canonical(fields(self.source,t,p,tick)),'exact same-file paid issuer receipt');return Settlement(p,h(raw),file,tick)
 def recover(self,host,p):
  from final_gather_xp_journal import stable
  r,t=self.row(p);held=self.shared.outstanding(p.owner);need(r[0]=='STARTED' and held is not None and held[:2]==(p,'started') and held[2]==r[3],'exact started paid issuer')
  tick=stable(host.native_lockbank_issuer_saved_tick,t);raw,tag=stable(host.native_lockbank_issuer_saved_wire,t);v=self.verify(p,t,tick,raw,tag);need(r[3]<=tick<=r[3]+40 and stable(host.native_lockbank_issuer_inventory,t.request)==t.after and stable(host.native_lockbank_issuer_same_file,t,p,v.native_file) is True,'actual native debits, unique tool and saved receipt same file')
  with self.tx():need(self.row(p)==(r,t),'changed paid issuer order');self.db.execute("UPDATE orders SET phase='COMMITTED',saved=?,raw=?,tag=?,file=?,receipt=? WHERE nonce=?",(tick,raw,tag,v.native_file,v.receipt,p.nonce))
  return v
 def durable(self,p):
  r,t=self.row(p);need(r[0]=='COMMITTED','actual native paid issuer receipt required');v=self.verify(p,t,r[4],r[5],r[6]);need((v.native_file,v.receipt)==r[7:9] and r[3]<=r[4]<=r[3]+40,'exact retained paid issuer receipt');return v
 def released(self,owner):
  out=[]
  for raw, in self.db.execute("SELECT plan FROM orders WHERE owner=? AND phase='COMMITTED'",(owner,)):
   d=json.loads(raw);d.pop('schema');p=Plan(**d);v=self.durable(p);permit=self.shared.release_permit(p)
   if permit is not None:
    need(permit.payload==canonical(dict(plan=p.body(),phase='SETTLED',tick=v.settled_tick,receipt=v.receipt)),'exact independently released paid pick');out.append((p,self.row(p)[1],v))
  return tuple(out)
