"""Exact native Reedglass Sluice discovery for the corrected Lockbank issuer.
No old scoreboard/tag authority, no free pick, no fabricated paid receipt."""
from corrected_owner_fence import WOODLAND,canonical,need,uid,sh
from corrected_lockbank_source import Book as LockbankBook,h
from dataclasses import dataclass,asdict
from pathlib import Path
from zipfile import ZipFile
from io import BytesIO
from hmac import digest,compare_digest
from hashlib import sha256
from offline_anvil import parse_chunk
from galespine_lee_spall import records,payload,chunk_key
import json,sqlite3,os,math
DOMAIN='origins/corrected-lockbank-native-discovery/1'
PINS={'provider':'8df946d6661eb2c6c8c7a36e37a530488cc6bfbc80cc1cdb34d85589fac24404','check':'fd115a8a9937b920e363bc2e4c965b898a46410ad877b047af8ca545bebc700d','scan':'b34c0d8ff900619a18a960e96471aaa85cbeb72e326967eaec9eb8ef9bb7f014','found':'dff3b096a57faaf1fec799cf6b57d108af221f83e66a08cff010e8b411cabf1e'}
CENTER=(1534.5,69.1,672.5);GUARDS=((1534,68,672,'minecraft:stone_bricks'),(1534,69,672,'minecraft:air'),(1534,70,672,'minecraft:air'))
class Book:
 def __init__(self,terrain,providers):
  self.lockbank=LockbankBook(WOODLAND,terrain,providers);s=self.lockbank.sources;self.stage=s.stage;self.geometry=s.geometry;self.packset=s.packset
  with ZipFile(BytesIO(providers)) as z:raw=z.read('REVIEW_ONLY/Providers/ORIGINS-Canonical-Discovery-OFF.zip')
  need(h(raw)==PINS['provider'],'exact historical discovery source remains OFF')
  with ZipFile(BytesIO(raw)) as z:
   root='data/origins_canonical_discovery/function/'
   for key,name in [('check','check/reedglass_sluice.mcfunction'),('scan','scan.mcfunction'),('found','found/reedglass_sluice.mcfunction')]:need(h(z.read(root+name))==PINS[key],'exact canonical Reedglass discovery source')
  with ZipFile(BytesIO(terrain)) as z:
   meta=json.loads(z.read('geometry-receipt.json'));name='region/r.2.1.mca';region=z.read(name);need(h(region)==meta['regions'][name]['sha256'],'exact initial authored discovery region');packets=records(region)
   for x,y,zv,material in GUARDS:
    cx,cz=x//16,zv//16;chunk=parse_chunk(payload(packets[chunk_key(cx,cz)]),cx,cz,extra_dry={'moss_block'},persistent_spruce=True,wetland_plants=True,cook_plants=True,commercial_shelf=True,stormfern_hosts=True)
    need(chunk.get((x%16,y,zv%16),'minecraft:air')==material,'actual authored native Reedglass discovery block')
  self.identity=h(canonical(dict(schema=DOMAIN,stage=self.stage,geometry=self.geometry,packset=self.packset,lockbank=self.lockbank.identity,site='reedglass_sluice',center=CENTER,distance=2.25,guards=GUARDS,providers=PINS)))
@dataclass(frozen=True)
class Observation:
 owner:str;session:str;world:str;deployment:str;boot:str;stage:str;geometry:str;packset:str;runtime:str;source:str;profileSha:str;originPaidSha:str;level:int;observed:int;callback:int;position:tuple
 def fields(self):return dict(schema=DOMAIN,**asdict(self))
 def valid(self,b,scope,boot):
  try:
   p=tuple(float.fromhex(x) for x in self.position)
   return type(b)is Book and (self.stage,self.geometry,self.packset,self.source)==(b.stage,b.geometry,b.packset,b.identity) and (self.world,self.deployment,self.runtime)==scope and self.boot==boot and all(uid(x) for x in (self.owner,self.session,self.world,self.deployment,self.boot)) and len({self.owner,self.session,self.world,self.deployment,self.boot})==5 and all(map(sh,(self.runtime,self.profileSha,self.originPaidSha))) and type(self.level)is int and 3<=self.level<=10 and type(self.observed)is int and 0<=self.observed<2**63-80 and type(self.callback)is int and self.callback>=0 and len(p)==3 and all(math.isfinite(x) for x in p) and sum((x-y)**2 for x,y in zip(p,CENTER))<=2.25**2
  except (TypeError,ValueError,OverflowError):return False
class Journal:
 def __init__(self,path,book,world,deployment,runtime,key,*,create=False):
  need(type(book)is Book and world!=deployment and uid(world) and uid(deployment) and sh(runtime) and type(key)is bytes and len(key)==32 and any(key),'exact independent native discovery authority')
  self.book=book;self.scope=(world,deployment,runtime);self.key=key
  p=Path(path).absolute();need(not p.is_symlink(),'private native discovery journal')
  if create:fd=os.open(p,os.O_CREAT|os.O_EXCL|os.O_WRONLY,0o600);os.close(fd)
  need(p.is_file() and p.stat().st_nlink==1 and p.stat().st_mode&0o077==0,'private native discovery journal');self.db=sqlite3.connect(p.as_uri()+'?mode=rw',uri=True,isolation_level=None,timeout=5);self.db.execute('PRAGMA synchronous=EXTRA')
  identity=canonical(dict(scope=self.scope,source=book.identity,keyPin=h(key)))
  if create:self.db.execute('CREATE TABLE meta(identity BLOB)');self.db.execute('INSERT INTO meta VALUES(?)',(identity,));self.db.execute('CREATE TABLE survey(owner PRIMARY KEY,raw BLOB,tag BLOB,receipt TEXT UNIQUE)')
  need(self.db.execute('SELECT identity FROM meta').fetchall()==[(identity,)],'no historical discovery repin')
 def close(self):self.db.close()
 def _verify(self,raw,tag):
  need(type(raw)is bytes and 1<=len(raw)<=4096 and type(tag)is bytes and len(tag)==32 and compare_digest(tag,digest(self.key,(DOMAIN+'\0').encode()+raw,'sha256')),'actual independently signed native Reedglass discovery')
  d=json.loads(raw);need(d.pop('schema')==DOMAIN,'exact discovery domain');d['position']=tuple(d['position']);o=Observation(**d);need(o.valid(self.book,self.scope,o.boot) and raw==canonical(o.fields()),'exact native discovery wire');return o
 def ingest(self,raw,tag,current_boot,tick):
  o=self._verify(raw,tag);need(o.boot==current_boot and type(tick)is int and o.observed<=tick<=o.observed+20,'exact current boot and native discovery clock')
  self.db.execute('BEGIN IMMEDIATE')
  try:
   prior=self.db.execute('SELECT raw,tag,receipt FROM survey WHERE owner=?',(o.owner,)).fetchone()
   if prior is not None:need(self._verify(prior[0],prior[1]).owner==o.owner and prior[2]==h(prior[0]),'changed earned first discovery');result=prior[2]
   else:result=h(raw);self.db.execute('INSERT INTO survey VALUES(?,?,?,?)',(o.owner,raw,tag,result))
   self.db.execute('COMMIT');return result
  except BaseException:self.db.execute('ROLLBACK');raise
 def drain(self,spool,boot,tick,limit=16):
  from corrected_profession_worker import Spool
  import re
  need(type(spool)is Spool and spool.worker.live is not None and spool.worker.live.boot==boot and self.scope[:2]==(spool.worker.shared.world,spool.worker.shared.deployment),'actual exact private live profession worker clock')
  spool.exact();out=[];paths=sorted(p for p in spool.root.glob('*.lockbank-discovery') if not (spool.root/(p.stem+'.lockbank-discovery-ack')).exists());need(len(paths)<=128,'bounded exact native discovery spool')
  for p in paths[:limit]:
   if not re.fullmatch(r'[0-9a-f]{64}\.lockbank-discovery',p.name):continue
   try:
    env=spool._read(p.name);d=json.loads(env);need(set(d)=={'raw','tag'} and canonical(d)==env,'exact canonical native discovery event envelope');raw=bytes.fromhex(d['raw']);tag=bytes.fromhex(d['tag']);need(h(raw)==p.stem,'exact event content address');receipt=self.ingest(raw,tag,boot,tick);spool._write(p.stem+'.lockbank-discovery-ack',canonical(dict(receipt=receipt)));out.append((p.stem,'accepted',receipt))
   except (OSError,ValueError,KeyError,TypeError) as denied:out.append((p.stem,'held',str(denied)))
  return tuple(out)
 def receipt(self,owner):
  need(uid(owner),'exact native owner');r=self.db.execute('SELECT raw,tag,receipt FROM survey WHERE owner=?',(owner,)).fetchone()
  if r is None:return None
  need(self._verify(r[0],r[1]).owner==owner and r[2]==h(r[0]),'exact independently earned discovery retained');return r[2]
