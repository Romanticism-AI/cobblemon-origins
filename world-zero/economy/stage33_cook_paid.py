"""OFF Stage33 regional Cook exact single-slot food + first-paid XP continuity.
No historical score migration, guessed recipes or active native host.
"""
from dataclasses import dataclass,asdict,replace
from pathlib import Path
from io import BytesIO
from zipfile import ZipFile
from hashlib import sha256
from hmac import digest,compare_digest
from contextlib import contextmanager
from bisect import bisect_right
import json,sqlite3,os,sys
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'runtime'))
from stage33_owner_fence import OwnerFenceJournal,Plan as SharedPlan,Settlement,canonical,uid
from final_gather_xp_journal import stable
from final_gather_node_coordinator import Cell,inventory_digest,need
GEOMETRY='cb094dbb983a16ec2381f7ba904d0d0c5e4965dca66744402ec6c1d7f3d4ee4e'
STAGE='591330e68676e97ac9180e520cd548e8dcd0670d282e059b9e38258c5c44ed4a'
PACKSET='27f7a1e54471d5f8c13b428e946c6a40fc538e920029bba175592ddf6af1f4bc'
SCHEMA='origins/stage33-cook-paid/1';WIRE='origins/stage33-native-cook-paid/1';DOMAIN=(WIRE+'\0').encode()
CURVE=(0,16,40,80,132,196,272,360,460,576)
PINS={1:('Shore-Field-Cook-Scoped-XP-OFF.zip','f5a9c5857db1089647a04881b5f137f1cd2e02ad3a4a885aa04692427b7404da',2,(1,)),2:('ORIGINS-Rushwater-Siltbud-Cook-LINKED-OFF.zip','0e5049291985ea536d7cba8b67f4085de88ec6fe50386f05b96764e1e425917c',2,(1,2)),3:('ORIGINS-Ember-Scrape-Sootcap-Cook-OFF.zip','3d0ccf723ef4b0d0f450910ee369727bd4cbb214d535628154743491c8a01886',3,(1,2,3))}
def h(raw):return sha256(raw).hexdigest()
def sh(x):return type(x) is str and len(x)==64 and x!='0'*64 and all(c in '0123456789abcdef' for c in x)
def fingerprint(s):return h(b'origins/iceglass-native-unit/1\n'+s.encode())
def texts(realm,q):
 name=lambda n:'"minecraft:custom_name":'+chr(39)+'"'+n+'"'+chr(39)
 if realm==1:
  return ('{components:{"minecraft:custom_data":{origins_seed:{key:"river_pith",quality:1}}},count:1,id:"minecraft:wheat"}','{components:{"minecraft:custom_data":{origins_craft:{key:"meltwater_cake",quality:1}},"minecraft:custom_model_data":423245,'+name('Meltwater Trail Cake Q1')+'},count:1,id:"minecraft:bread"}')
 if realm==2:
  return ('{components:{"minecraft:custom_data":{origins_rushwater:{quality:%d,siltbud:1b}},'%q+name(f'Rushwater Siltbud Q{q}')+'},count:1,id:"minecraft:fern"}','{components:{"minecraft:custom_data":{origins_rushwater:{quality:%d,ration:1b}},'%q+name(f'Rushwater Trail Ration Q{q}')+',"minecraft:food":{nutrition:%d,saturation:%sf}},count:1,id:"minecraft:bread"}'%(q+1,('0.4','0.6')[q-1]))
 return ('{components:{"minecraft:custom_data":{origins_ember_scrape:{quality:%d,sootcap:1b}},'%q+name(f'Sootcap Q{q}')+'},count:1,id:"minecraft:nether_sprouts"}','{components:{"minecraft:custom_data":{origins_ember_scrape:{crumble:1b,quality:%d}},'%q+name(f'Cinder Cap Crumble Q{q}')+',"minecraft:food":{eat_seconds:2.4f,nutrition:%d,saturation:%sf}},count:1,id:"minecraft:cookie"}'%(q,('1.0','1.2','1.4')[q-1]))
@dataclass(frozen=True)
class Recipe:
 realm:int;quality:int;cost:int;raw:str;food:str;xp:int;bonus:int;source:str
def recipes():
 return {(r,q):Recipe(r,q,c,*map(fingerprint,texts(r,q)),(6 if r==2 else 8)+2*(q-1),6 if r==2 else 8,pin) for r,(_,pin,c,qs) in PINS.items() for q in qs}
class Book:
 def __init__(self,stage):
  names={v[0] for v in PINS.values()}
  if type(stage) is dict:
   need(set(stage)==names and all(type(x) is bytes for x in stage.values()),'exact complete standalone member set required');members=stage
  else:
   need(type(stage) is bytes and h(stage) in (STAGE,PACKSET),'exact immutable final stage/provider archive or complete exact standalone members required')
   prefix='ORIGINS-Staged-Physical-33-OFF/datapacks/' if h(stage)==STAGE else 'REVIEW_ONLY/'
   with ZipFile(BytesIO(stage)) as z:
    need(len(z.namelist())==len(set(z.namelist())),'duplicate exact stage archive member');members={name:z.read(prefix+name) for name in names}
  for realm,(name,pin,cost,qualities) in PINS.items():
    raw=members[name];need(h(raw)==pin,'wrong exact regional Cook member')
    with ZipFile(BytesIO(raw)) as f:
     need(len(f.namelist())==len(set(f.namelist())),'duplicate Cook member')
     meta=json.loads(f.read('origins-regional-cook-single-slot-exchange.json'))
     need(meta['realm']==realm and meta['qualities']==list(qualities) and meta['exactStackCost']==cost and meta['schema']=='origins/regional-cook-single-slot-exchange/1' and meta['active'] is False and meta['rawAndOutputSameSlot'] is True and meta['emptySlotRequired'] is False and meta['inventoryMutatingCommandsPerOrderMaximum']==1 and meta['fullInventoryPossibleWithExactStack'] is True and meta['crossSaveXpCrashAtomic'] is False,'wrong exact same-slot Cook source')
     names=[n for n in f.namelist() if n.endswith('.mcfunction') and ('/cook/place/' in n if realm==1 else '/cook/deliver/' in n)]
     need(len(names)==(36 if realm==1 else len(qualities)) and sum(f.read(n).count(b'run item replace entity @s') for n in names)==36*len(qualities),'canonical per-slot output roster differs')
     pre='data/'+{1:'origins_private_shore_pith',2:'origins_private_rushwater_cook',3:'origins_private_ember_scrape_cook'}[realm]+'/function/'
     gain,first,practice={1:('owcx_gain','owcpx_f60','owxsh_pract'),2:('owrc_gain','owrc_first','owrp_2_cook'),3:('owsc_gain','owsc_first','owrp_3_cook')}[realm]
     if realm==1:
      actual=f.read(pre+'cook/profession/derive.mcfunction')
      expected=('scoreboard players set @s owcpx_cook_lv 1\n'+''.join(f'execute if score @s owcpx_cook_xp matches {n}.. run scoreboard players set @s owcpx_cook_lv {i}\n' for i,n in enumerate(CURVE[1:],2))).encode()
      need(actual==expected,'exact Cook progression curve differs')
      # exact Shore XP objective identifiers derive from canonical source below.
      award=f.read(pre+'cook/profession/award.mcfunction')
      need(b'scoreboard players set @s owcx_gain 8' in award and b'execute if score @s owcpx_f60 matches 0 run scoreboard players add @s owcx_gain 8' in award and b'scoreboard players operation @s owcpx_cook_xp +=' in award and b'execute if score @s owcpx_cook_xp matches 577.. run scoreboard players set @s owcpx_cook_xp 576' in award and b'execute if score @s owxsh_pract matches 0..2 run scoreboard players add @s owxsh_pract 1' in f.read(pre+'cook/order.mcfunction'),'exact Shore practice or paid XP cap changed')
     else:
      for q in qualities:
       r=recipes()[realm,q];award=f.read(pre+f'cook/award/{q}.mcfunction')
       need(f'scoreboard players set @s {gain} {r.xp}'.encode() in award and f'execute if score @s {first} matches 0 run scoreboard players add @s {gain} {r.bonus}'.encode() in award and f'execute if score @s {practice} matches 0..2 run scoreboard players add @s {practice} 1'.encode() in award and b'execute if score @s owcpx_cook_xp matches 577.. run scoreboard players set @s owcpx_cook_xp 576' in award,'exact paid Cook grade/first/practice/XP source differs')

  self.recipes=recipes()
@dataclass(frozen=True)
class Progress:
 xp:int=0;first:tuple=();practice:tuple=(0,0,0)
 def valid(self):return type(self.xp) is int and 0<=self.xp<=576 and type(self.first) is tuple and self.first==tuple(sorted(set(self.first))) and all(type(x) is int and x in PINS for x in self.first) and type(self.practice) is tuple and len(self.practice)==3 and all(type(p) is int and 0<=p<=3 and ((i+1 in self.first)==(p>0)) for i,p in enumerate(self.practice))
@dataclass(frozen=True)
class Snapshot:
 owner:str;world:str;session:str;revision:int;last_nonce:str|None;selected:int;cells:tuple;progress:Progress
@dataclass(frozen=True)
class Request:
 owner:str;world:str;session:str;nonce:str;tick:int;realm:int;quality:int
@dataclass(frozen=True)
class Gate:
 request:Request;custody_sha:str;station_sha:str;profile_sha:str;authenticated:bool;old_writers_off:bool;earned_native_source:bool
@dataclass(frozen=True)
class Transition:
 request:Request;recipe:Recipe;gate:Gate;before:Snapshot;after:Snapshot;slot:int;award:int
def project(book,r,b,g):
 need(type(book) is Book and type(r) is Request and type(b) is Snapshot and type(g) is Gate and g.request==r and all(uid(x) for x in (r.owner,r.world,r.session,r.nonce)) and len({r.owner,r.world,r.session,r.nonce})==4 and (r.owner,r.world,r.session)==(b.owner,b.world,b.session) and type(r.tick) is int and 0<=r.tick<2**63-41 and type(r.realm) is int and type(r.quality) is int and (r.realm,r.quality) in book.recipes and type(b.revision) is int and 0<=b.revision<2**63-1 and (b.last_nonce is None if b.revision==0 else uid(b.last_nonce)) and b.last_nonce!=r.nonce and type(b.selected) is int and 0<=b.selected<9 and type(b.progress) is Progress and b.progress.valid() and all(sh(x) for x in (g.custody_sha,g.station_sha,g.profile_sha)) and all(x is True for x in (g.authenticated,g.old_writers_off,g.earned_native_source)),'exact current native paid Cook request, owner and source required')
 inventory_digest(b.cells);v=book.recipes[r.realm,r.quality];slots=[i for i,c in enumerate(b.cells[:36]) if c is not None and (c.digest,c.count,c.key,c.grade)==(v.raw,v.cost,None,None)];need(slots,'split exact authentic same quality Cook ingredient stack')
 cells=list(b.cells);cells[slots[0]]=Cell(v.food,1,None,None);p=b.progress;xs=list(p.practice);xs[r.realm-1]=min(3,xs[r.realm-1]+1);n=min(576,p.xp+v.xp+(v.bonus if r.realm not in p.first else 0));after=replace(b,revision=b.revision+1,last_nonce=r.nonce,cells=tuple(cells),progress=Progress(n,tuple(sorted(set(p.first)|{r.realm})),tuple(xs)))
 return Transition(r,v,g,b,after,slots[0],n-p.xp)
def payload(t):return canonical(asdict(t))
def progress(d):return Progress(d['xp'],tuple(d['first']),tuple(d['practice']))
def decode(book,raw):
 d=json.loads(raw);r=Request(**d['request']);b=d['before'];s=Snapshot(**{**b,'cells':tuple(None if c is None else Cell(**c) for c in b['cells']),'progress':progress(b['progress'])});g=Gate(**{**d['gate'],'request':r});t=project(book,r,s,g);need(payload(t)==raw,'changed immutable Cook order');return t
@dataclass(frozen=True)
class Wire:
 raw:bytes;tag:bytes
def fields(t,s,tick):
 r=t.request;need(type(s) is SharedPlan and s.valid() and s.lane=='COOK' and s.intent==h(payload(t)) and (s.owner,s.world,s.session,s.nonce)==(r.owner,r.world,r.session,r.nonce) and type(tick) is int and s.observed<=r.tick<=tick<=s.expires+40,'exact shared COOK scope required')
 return dict(schema=WIRE,geometry=GEOMETRY,stage=STAGE,packset=PACKSET,source=t.recipe.source,owner=r.owner,world=r.world,session=r.session,deployment=s.deployment,nonce=r.nonce,tick=tick,realm=r.realm,quality=r.quality,revision=t.after.revision,priorNonce=t.before.last_nonce or '',selected=t.before.selected,slot=t.slot,sharedRevision=s.revision,fencePlanSha=h(canonical(s.body())),intent=s.intent,gateSha=h(canonical(asdict(t.gate))),beforeSha=inventory_digest(t.before.cells),afterSha=inventory_digest(t.after.cells),beforeProgress=asdict(t.before.progress),afterProgress=asdict(t.after.progress),award=t.award)
def verify(t,s,tick,wire,key):
 need(type(wire) is Wire and type(wire.raw) is bytes and 1<=len(wire.raw)<=8192 and type(wire.tag) is bytes and len(wire.tag)==32 and compare_digest(wire.tag,digest(key,DOMAIN+wire.raw,'sha256')),'exact authenticated Cook same-file wire required')
 d=json.loads(wire.raw);need(type(d) is dict and canonical(d)==wire.raw,'noncanonical native Cook proof');file=d.pop('nativeFileSha',None);need(sh(file) and canonical(d)==canonical(fields(t,s,tick)),'wrong native Cook food/XP projection');return Settlement(s,h(wire.raw),file,tick)
class Journal:
 def __init__(self,path,book,shared,key,*,create=False):
  need(type(book) is Book and type(shared) is OwnerFenceJournal and type(key) is bytes and len(key)==32 and any(key) and key not in (*shared.keys.values(),shared._coordinator),'independent source/COOK/native key required');self.book=book;self.shared=shared;self.key=key;p=Path(path).absolute();need(not p.is_symlink(),'no Cook journal symlink')
  if create:fd=os.open(p,os.O_CREAT|os.O_EXCL|os.O_WRONLY,0o600);os.close(fd)
  need(p.is_file() and p.stat().st_nlink==1 and p.stat().st_mode&0o077==0,'private Cook ledger required');self.db=sqlite3.connect(p.as_uri()+'?mode=rw',uri=True,isolation_level=None,timeout=5)
  try:
   self.db.execute('PRAGMA journal_mode=DELETE');self.db.execute('PRAGMA synchronous=EXTRA')
   if create:
    with self.tx():
     self.db.execute('CREATE TABLE meta(schema TEXT,world TEXT,deployment TEXT,stage TEXT)');self.db.execute('INSERT INTO meta VALUES(?,?,?,?)',(SCHEMA,shared.world,shared.deployment,STAGE));self.db.execute('CREATE TABLE owners(owner TEXT PRIMARY KEY,revision INTEGER,nonce TEXT,progress BLOB)');self.db.execute("CREATE TABLE orders(nonce TEXT PRIMARY KEY,owner TEXT,phase TEXT CHECK(phase IN ('PREPARED','STARTED','COMMITTED')),payload BLOB,scope BLOB,started INTEGER,saved INTEGER,raw BLOB,tag BLOB,file TEXT UNIQUE,receipt TEXT UNIQUE)");self.db.execute("CREATE UNIQUE INDEX pending_owner ON orders(owner) WHERE phase!='COMMITTED'")
    fd=os.open(p.parent,os.O_RDONLY|os.O_DIRECTORY)
    try:os.fsync(fd)
    finally:os.close(fd)
   need(self.db.execute('SELECT * FROM meta').fetchall()==[(SCHEMA,shared.world,shared.deployment,STAGE)],'foreign historical Cook ledger')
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
  p=progress(json.loads(row[2]));need(p.valid() and canonical(asdict(p))==row[2],'invalid durable Cook progress');return row[0],row[1],p
 def enroll(self,host,owner):
  b=stable(host.snapshot,owner);need(type(b) is Snapshot and (b.owner,b.world,b.revision,b.last_nonce,b.progress)==(owner,self.shared.world,0,None,Progress()) and stable(host.fresh_enrollment_authorized,owner,b) is True,'fresh exact native Cook account required')
  with self.tx():need(self.current(owner) is None,'duplicated Cook enrollment');self.db.execute('INSERT INTO owners VALUES(?,0,NULL,?)',(owner,canonical(asdict(Progress()))))
 def prepare(self,host,r,s,g):
  t=project(self.book,r,stable(host.snapshot,r.owner),g);fields(t,s,r.tick)
  need((s.deployment,s.world)==(self.shared.deployment,self.shared.world) and stable(host.exact_current_cook_gate,t) is True,'native current paid ingredient, court, profile not independently verified')
  with self.tx():
   need(self.current(r.owner)==(t.before.revision,t.before.last_nonce,t.before.progress) and self.shared.outstanding(r.owner) is None and self.db.execute("SELECT 1 FROM orders WHERE nonce=? OR (owner=? AND phase!='COMMITTED')",(r.nonce,r.owner)).fetchone() is None,'outstanding Cook order or owner action')
   self.db.execute("INSERT INTO orders VALUES(?,?,'PREPARED',?,?,NULL,NULL,NULL,NULL,NULL,NULL)",(r.nonce,r.owner,payload(t),canonical(s.body())))
  return t
 def row(self,s):
  r=self.db.execute('SELECT phase,payload,scope,started,saved,raw,tag,file,receipt FROM orders WHERE nonce=?',(s.nonce,)).fetchone();need(r is not None and r[2]==canonical(s.body()),'missing immutable Cook order');t=decode(self.book,r[1]);fields(t,s,t.request.tick);return r,t
 def start(self,host,s):
  r,t=self.row(s);held=self.shared.outstanding(s.owner);need(r[0]=='PREPARED' and held is not None and held[0]==s and held[1]=='started' and stable(host.snapshot,s.owner)==t.before and stable(host.exact_current_cook_gate,t) is True and stable(host.exact_cook_frozen,t,s) is True,'no exact actual shared STARTED Cook owner scope')
  with self.tx():
   need(self.row(s)==(r,t) and self.current(s.owner)==(t.before.revision,t.before.last_nonce,t.before.progress) and self.shared.outstanding(s.owner)==held,'changed Cook owner before native mutation');self.db.execute("UPDATE orders SET phase='STARTED',started=? WHERE nonce=?",(held[2],s.nonce))
  return t
 def durable(self,s):
  r,t=self.row(s);need(r[0]=='COMMITTED' and type(r[3]) is int and type(r[4]) is int and r[3]<=r[4]<=min(r[3]+40,s.expires+40),'no committed exact native Cook evidence');v=verify(t,s,r[4],Wire(r[5],r[6]),self.key);need((v.native_file,v.receipt)==r[7:9],'changed durable Cook receipt');return v
 def recover(self,host,s):
  r,t=self.row(s)
  if r[0]=='COMMITTED':return self.durable(s)
  held=self.shared.outstanding(s.owner);need(r[0]=='STARTED' and held is not None and held[0]==s and held[1] in ('started','quarantined') and held[2]==r[3],'missing exact native Cook dispatch')
  tick=stable(host.native_cook_tick,t);need(type(tick) is int and r[3]<=tick<=min(r[3]+40,s.expires+40),'wrong native save tick');wire=stable(host.native_cook_wire,t);v=verify(t,s,tick,wire,self.key)
  need(stable(host.exact_cook_same_file_frozen,t,s,v.native_file) is True and stable(host.snapshot,s.owner)==t.after,'changed native Cook same-file inventory and XP')
  with self.tx():
   need(self.row(s)==(r,t) and self.current(s.owner)==(t.before.revision,t.before.last_nonce,t.before.progress) and self.shared.outstanding(s.owner)==held,'changed Cook head during commit');self.db.execute('UPDATE owners SET revision=?,nonce=?,progress=? WHERE owner=?',(t.after.revision,s.nonce,canonical(asdict(t.after.progress)),s.owner));self.db.execute("UPDATE orders SET phase='COMMITTED',saved=?,raw=?,tag=?,file=?,receipt=? WHERE nonce=?",(tick,wire.raw,wire.tag,v.native_file,v.receipt,s.nonce))
  return v
 def level(self,owner):
  current=self.current(owner);need(current is not None,'unknown Cook');released=prior=Progress();rev=0;nonce=None;seen=set()
  for raw, in self.db.execute("SELECT scope FROM orders WHERE owner=? AND phase='COMMITTED' ORDER BY rowid",(owner,)):
   d=json.loads(raw);d.pop('schema');d.pop('stage');s=SharedPlan(**d);_,t=self.row(s);v=self.durable(s);need((t.before.revision,t.before.last_nonce,t.before.progress)==(rev,nonce,prior),'changed Cook chain');rev=t.after.revision;nonce=s.nonce;prior=t.after.progress;permit=self.shared.release_permit(s)
   if permit is None:need(self.shared.outstanding(owner) is not None and self.shared.outstanding(owner)[0]==s and rev==current[0],'unreleased Cook outside current owner fence')
   else:need(permit.payload==canonical(dict(plan=s.body(),phase='SETTLED',tick=v.settled_tick,receipt=v.receipt)),'wrong exact Cook release');released=prior;seen.add(nonce)
  need((rev,nonce,prior)==current and seen=={n for n, in self.shared.db.execute("SELECT nonce FROM owner_operation WHERE owner=? AND lane='COOK' AND state='settled'",(owner,))},'missing exact independent Cook receipt')
  return released.xp,bisect_right(CURVE,released.xp),released.practice
