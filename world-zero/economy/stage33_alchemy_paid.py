"""OFF Stage33 regional Alchemist reserve-preserving native craft + XP continuity.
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
SCHEMA='origins/stage33-alchemy-paid/1';WIRE='origins/stage33-native-alchemy-paid/1';DOMAIN=(WIRE+'\0').encode()
CURVE=(0,16,40,80,132,196,272,360,460,576)
from stage33_cook_paid import texts,fingerprint,sh,h
from final_gather_node_coordinator import commodity
SALVE='93fe1dea1abc0521e11fa0bf9dae1f680be112bfd6f6fa301a551b8d3b0e298c';CHALK='83950a1c3a1252be25cf944e5761943f49cce8151da0579a8ce7425c4229f069'
PINS={1:('ORIGINS-Meltwater-Lantern-Salve-Q2-OFF.zip',SALVE),3:('ORIGINS-Blackglass-Survey-Chalk-OFF.zip',CHALK)}
@dataclass(frozen=True)
class Recipe:
 realm:int;quality:int;raw:str;raw_cost:int;material:str;material_grade:int;raw_reserve:int;material_reserve:int;output:str;xp:int;bonus:int;source:str
def output(r,q):
 key,name=('meltwater_lantern_salve','Meltwater Lantern Salve') if r==1 else ('blackglass_survey_chalk','Blackglass Survey Chalk')
 return '{components:{"minecraft:custom_data":{origins_alchemy:{quality:'+str(q)+',recipe:"'+key+'"}},"minecraft:custom_name":'+chr(39)+'"'+name+' Q'+str(q)+'"'+chr(39)+',"minecraft:max_stack_size":1},count:1,id:"minecraft:paper"}'
def recipes():
 return {
  (1,1):Recipe(1,1,fingerprint(texts(1,1)[0]),1,'frostpine_timber',1,2,2,fingerprint(output(1,1)),6,6,SALVE),
  (1,2):Recipe(1,2,fingerprint(texts(1,1)[0]),2,'frostpine_timber',2,2,2,fingerprint(output(1,2)),9,0,SALVE),
  (3,2):Recipe(3,2,fingerprint(texts(3,2)[0]),1,'blackglass_copper',1,3,3,fingerprint(output(3,2)),8,8,CHALK),
 }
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
  for realm,(name,pin) in PINS.items():
    raw=members[name];need(h(raw)==pin,'wrong exact regional Alchemy member')
    with ZipFile(BytesIO(raw)) as f:
     need(len(f.namelist())==len(set(f.namelist())),'duplicate exact Alchemy member')
     if realm==1:
      q1=json.loads(f.read('origins-meltwater-lantern-salve.json'));q2=json.loads(f.read('origins-meltwater-lantern-salve-q2.json'))
      need(q1['active'] is False and (q1['protectedPith'],q1['protectedTimber'],q1['paidXp'],q1['firstXpBonus'],q1['localPracticeCap'],q1['nightVisionSeconds'],q1['activePlayerCooldownTicks'])==(2,2,6,6,3,18,1200) and q2['active'] is False and (q2['prerequisitePaidQ1'],q2['protectedQ1Pith'],q2['protectedAnyTimber'],q2['costQ1Pith'],q2['costQ2Timber'],q2['nightVisionSeconds'],q2['paidXp'],q2['distinctFirstBonus'])==(2,2,2,2,1,28,9,False),'exact Salve reserves, XP, practice or effect changed')
      pre='data/origins_private_lantern_salve/function/'
      for q in (1,2):
       name='' if q==1 else 'q2/';craft=f.read(pre+name+'craft.mcfunction');deliver=f.read(pre+name+'deliver.mcfunction');paid=f.read(pre+name+'paid.mcfunction')
       need(craft.count(b'run clear @s')==6 and deliver.count(b'run item replace entity @s')==36 and b'owcpx_alch_xp' in paid and b'owrp_1_alch matches 0..2' in paid and b'run function origins_professions:craft_profession/commit/alch' in paid,'exact Salve material exchange or practice changed')
     else:
      m=json.loads(f.read('origins-blackglass-survey-chalk.json'));need(m['active'] is False and (m['paidAlchemistXp'],m['firstBonus'],m['reserveQ2Sootcap'],m['reserveAllGradeCopper'])==(8,8,3,3),'exact Chalk reserve or first XP changed')
      pre='data/origins_blackglass_survey_chalk/function/';need(f.read(pre+'craft.mcfunction').count(b'run clear @s')==6 and f.read(pre+'deliver.mcfunction').count(b'run item replace entity @s')==36,'exact Chalk output and debit scope changed')
  self.recipes=recipes()
@dataclass(frozen=True)
class Progress:
 xp:int=0;first:tuple=();practice:tuple=(0,0,0);q1paid:int=0
 def valid(self):
  return type(self.xp) is int and 0<=self.xp<=576 and type(self.first) is tuple and self.first==tuple(sorted(set(self.first))) and all(type(x) is int and x in PINS for x in self.first) and type(self.practice) is tuple and len(self.practice)==3 and self.practice[1:]==(0,0) and type(self.practice[0]) is int and 0<=self.practice[0]<=3 and type(self.q1paid) is int and 0<=self.q1paid<=2 and self.q1paid<=self.practice[0] and (self.q1paid!=1 or self.practice[0]==1) and (1 in self.first)==(self.practice[0]>0) and (self.q1paid>0)==(self.practice[0]>0)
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
 request:Request;recipe:Recipe;gate:Gate;before:Snapshot;after:Snapshot;slot:int;award:int;debits:tuple
def project(book,r,b,g):
 need(type(book) is Book and type(r) is Request and type(b) is Snapshot and type(g) is Gate and g.request==r and all(uid(x) for x in (r.owner,r.world,r.session,r.nonce)) and len({r.owner,r.world,r.session,r.nonce})==4 and (r.owner,r.world,r.session)==(b.owner,b.world,b.session) and type(r.tick) is int and 0<=r.tick<2**63-41 and type(r.realm) is int and type(r.quality) is int and (r.realm,r.quality) in book.recipes and type(b.revision) is int and 0<=b.revision<2**63-1 and (b.last_nonce is None if b.revision==0 else uid(b.last_nonce)) and b.last_nonce!=r.nonce and type(b.selected) is int and 0<=b.selected<9 and type(b.progress) is Progress and b.progress.valid() and all(sh(x) for x in (g.custody_sha,g.station_sha,g.profile_sha)) and all(x is True for x in (g.authenticated,g.old_writers_off,g.earned_native_source)),'exact independently verified Alchemy owner/current native material source required')
 inventory_digest(b.cells);v=book.recipes[r.realm,r.quality];p=b.progress
 need((r.realm,r.quality)!=(1,2) or p.q1paid==2,'two genuinely paid Q1 Salves required before Q2')
 raw=lambda c:c is not None and (c.digest,c.key,c.grade)==(v.raw,None,None)
 mat=lambda c:c is not None and c.key==v.material and c.grade in (1,2,3) and c.digest==commodity(v.material,c.grade)
 need(sum(c.count for c in b.cells if raw(c))>=v.raw_cost+v.raw_reserve and sum(c.count for c in b.cells if mat(c))>=1+v.material_reserve and any(mat(c) and c.grade==v.material_grade for c in b.cells),'preserve exact Cook and repair reserves; exact grade binder required')
 slots=[i for i,c in enumerate(b.cells[:36]) if c is None];need(slots,'exact source requires pre-existing free main inventory slot')
 cells=list(b.cells);debits=[]
 for n,pred in ((v.raw_cost,raw),(1,lambda c:mat(c) and c.grade==v.material_grade)):
  for i,c in enumerate(cells):
   if n and pred(c):
    take=min(n,c.count);debits.append((i,take));cells[i]=None if take==c.count else replace(c,count=c.count-take);n-=take
  need(n==0,'exact native debit short')
 cells[slots[0]]=Cell(v.output,1,None,None)
 xs=list(p.practice);q1=p.q1paid
 if r.realm==1:
  xs[0]=min(3,xs[0]+1)
  if r.quality==1:q1=min(2,q1+1)
 n=min(576,p.xp+v.xp+(v.bonus if r.realm not in p.first else 0));after=replace(b,revision=b.revision+1,last_nonce=r.nonce,cells=tuple(cells),progress=Progress(n,tuple(sorted(set(p.first)|{r.realm})),tuple(xs),q1))
 return Transition(r,v,g,b,after,slots[0],n-p.xp,tuple(debits))
def payload(t):return canonical(asdict(t))
def progress(d):return Progress(d['xp'],tuple(d['first']),tuple(d['practice']),d['q1paid'])
def decode(book,raw):
 d=json.loads(raw);r=Request(**d['request']);b=d['before'];s=Snapshot(**{**b,'cells':tuple(None if c is None else Cell(**c) for c in b['cells']),'progress':progress(b['progress'])});g=Gate(**{**d['gate'],'request':r});t=project(book,r,s,g);need(payload(t)==raw,'changed immutable Alchemy order');return t
@dataclass(frozen=True)
class Wire:
 raw:bytes;tag:bytes
def fields(t,s,tick):
 r=t.request;need(type(s) is SharedPlan and s.valid() and s.lane=='ALCHEMY' and s.intent==h(payload(t)) and (s.owner,s.world,s.session,s.nonce)==(r.owner,r.world,r.session,r.nonce) and type(tick) is int and s.observed<=r.tick<=tick<=s.expires+40,'exact shared ALCHEMY scope required')
 return dict(schema=WIRE,geometry=GEOMETRY,stage=STAGE,packset=PACKSET,source=t.recipe.source,owner=r.owner,world=r.world,session=r.session,deployment=s.deployment,nonce=r.nonce,tick=tick,realm=r.realm,quality=r.quality,revision=t.after.revision,priorNonce=t.before.last_nonce or '',selected=t.before.selected,slot=t.slot,debits=list(t.debits),sharedRevision=s.revision,fencePlanSha=h(canonical(s.body())),intent=s.intent,gateSha=h(canonical(asdict(t.gate))),beforeSha=inventory_digest(t.before.cells),afterSha=inventory_digest(t.after.cells),beforeProgress=asdict(t.before.progress),afterProgress=asdict(t.after.progress),award=t.award)
def verify(t,s,tick,wire,key):
 need(type(wire) is Wire and type(wire.raw) is bytes and 1<=len(wire.raw)<=8192 and type(wire.tag) is bytes and len(wire.tag)==32 and compare_digest(wire.tag,digest(key,DOMAIN+wire.raw,'sha256')),'exact authenticated Alchemy same-file wire required')
 d=json.loads(wire.raw);need(type(d) is dict and canonical(d)==wire.raw,'noncanonical native Alchemy proof');file=d.pop('nativeFileSha',None);need(sh(file) and canonical(d)==canonical(fields(t,s,tick)),'wrong native Alchemy food/XP projection');return Settlement(s,h(wire.raw),file,tick)
class Journal:
 def __init__(self,path,book,shared,key,*,create=False):
  need(type(book) is Book and type(shared) is OwnerFenceJournal and type(key) is bytes and len(key)==32 and any(key) and key not in (*shared.keys.values(),shared._coordinator),'independent source/ALCHEMY/native key required');self.book=book;self.shared=shared;self.key=key;p=Path(path).absolute();need(not p.is_symlink(),'no Alchemy journal symlink')
  if create:fd=os.open(p,os.O_CREAT|os.O_EXCL|os.O_WRONLY,0o600);os.close(fd)
  need(p.is_file() and p.stat().st_nlink==1 and p.stat().st_mode&0o077==0,'private Alchemy ledger required');self.db=sqlite3.connect(p.as_uri()+'?mode=rw',uri=True,isolation_level=None,timeout=5)
  try:
   self.db.execute('PRAGMA journal_mode=DELETE');self.db.execute('PRAGMA synchronous=EXTRA')
   if create:
    with self.tx():
     self.db.execute('CREATE TABLE meta(schema TEXT,world TEXT,deployment TEXT,stage TEXT)');self.db.execute('INSERT INTO meta VALUES(?,?,?,?)',(SCHEMA,shared.world,shared.deployment,STAGE));self.db.execute('CREATE TABLE owners(owner TEXT PRIMARY KEY,revision INTEGER,nonce TEXT,progress BLOB)');self.db.execute("CREATE TABLE orders(nonce TEXT PRIMARY KEY,owner TEXT,phase TEXT CHECK(phase IN ('PREPARED','STARTED','COMMITTED')),payload BLOB,scope BLOB,started INTEGER,saved INTEGER,raw BLOB,tag BLOB,file TEXT UNIQUE,receipt TEXT UNIQUE)");self.db.execute("CREATE UNIQUE INDEX pending_owner ON orders(owner) WHERE phase!='COMMITTED'")
    fd=os.open(p.parent,os.O_RDONLY|os.O_DIRECTORY)
    try:os.fsync(fd)
    finally:os.close(fd)
   need(self.db.execute('SELECT * FROM meta').fetchall()==[(SCHEMA,shared.world,shared.deployment,STAGE)],'foreign historical Alchemy ledger')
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
  b=stable(host.snapshot,owner);need(type(b) is Snapshot and (b.owner,b.world,b.revision,b.last_nonce,b.progress)==(owner,self.shared.world,0,None,Progress()) and stable(host.fresh_enrollment_authorized,owner,b) is True,'fresh exact native Alchemy account required')
  with self.tx():need(self.current(owner) is None,'duplicated Alchemy enrollment');self.db.execute('INSERT INTO owners VALUES(?,0,NULL,?)',(owner,canonical(asdict(Progress()))))
 def prepare(self,host,r,s,g):
  t=project(self.book,r,stable(host.snapshot,r.owner),g);fields(t,s,r.tick)
  need((s.deployment,s.world)==(self.shared.deployment,self.shared.world) and stable(host.exact_current_alchemy_gate,t) is True,'native current paid ingredient, court, profile not independently verified')
  with self.tx():
   need(self.current(r.owner)==(t.before.revision,t.before.last_nonce,t.before.progress) and self.shared.outstanding(r.owner) is None and self.db.execute("SELECT 1 FROM orders WHERE nonce=? OR (owner=? AND phase!='COMMITTED')",(r.nonce,r.owner)).fetchone() is None,'outstanding Alchemy order or owner action')
   self.db.execute("INSERT INTO orders VALUES(?,?,'PREPARED',?,?,NULL,NULL,NULL,NULL,NULL,NULL)",(r.nonce,r.owner,payload(t),canonical(s.body())))
  return t
 def row(self,s):
  r=self.db.execute('SELECT phase,payload,scope,started,saved,raw,tag,file,receipt FROM orders WHERE nonce=?',(s.nonce,)).fetchone();need(r is not None and r[2]==canonical(s.body()),'missing immutable Alchemy order');t=decode(self.book,r[1]);fields(t,s,t.request.tick);return r,t
 def start(self,host,s):
  r,t=self.row(s);held=self.shared.outstanding(s.owner);need(r[0]=='PREPARED' and held is not None and held[0]==s and held[1]=='started' and stable(host.snapshot,s.owner)==t.before and stable(host.exact_current_alchemy_gate,t) is True and stable(host.exact_alchemy_frozen,t,s) is True,'no exact actual shared STARTED Alchemy owner scope')
  with self.tx():
   need(self.row(s)==(r,t) and self.current(s.owner)==(t.before.revision,t.before.last_nonce,t.before.progress) and self.shared.outstanding(s.owner)==held,'changed Alchemy owner before native mutation');self.db.execute("UPDATE orders SET phase='STARTED',started=? WHERE nonce=?",(held[2],s.nonce))
  return t
 def durable(self,s):
  r,t=self.row(s);need(r[0]=='COMMITTED' and type(r[3]) is int and type(r[4]) is int and r[3]<=r[4]<=min(r[3]+40,s.expires+40),'no committed exact native Alchemy evidence');v=verify(t,s,r[4],Wire(r[5],r[6]),self.key);need((v.native_file,v.receipt)==r[7:9],'changed durable Alchemy receipt');return v
 def recover(self,host,s):
  r,t=self.row(s)
  if r[0]=='COMMITTED':return self.durable(s)
  held=self.shared.outstanding(s.owner);need(r[0]=='STARTED' and held is not None and held[0]==s and held[1] in ('started','quarantined') and held[2]==r[3],'missing exact native Alchemy dispatch')
  tick=stable(host.native_alchemy_tick,t);need(type(tick) is int and r[3]<=tick<=min(r[3]+40,s.expires+40),'wrong native save tick');wire=stable(host.native_alchemy_wire,t);v=verify(t,s,tick,wire,self.key)
  need(stable(host.exact_alchemy_same_file_frozen,t,s,v.native_file) is True and stable(host.snapshot,s.owner)==t.after,'changed native Alchemy same-file inventory and XP')
  with self.tx():
   need(self.row(s)==(r,t) and self.current(s.owner)==(t.before.revision,t.before.last_nonce,t.before.progress) and self.shared.outstanding(s.owner)==held,'changed Alchemy head during commit');self.db.execute('UPDATE owners SET revision=?,nonce=?,progress=? WHERE owner=?',(t.after.revision,s.nonce,canonical(asdict(t.after.progress)),s.owner));self.db.execute("UPDATE orders SET phase='COMMITTED',saved=?,raw=?,tag=?,file=?,receipt=? WHERE nonce=?",(tick,wire.raw,wire.tag,v.native_file,v.receipt,s.nonce))
  return v
 def level(self,owner):
  current=self.current(owner);need(current is not None,'unknown Alchemy');released=prior=Progress();rev=0;nonce=None;seen=set()
  for raw, in self.db.execute("SELECT scope FROM orders WHERE owner=? AND phase='COMMITTED' ORDER BY rowid",(owner,)):
   d=json.loads(raw);d.pop('schema');d.pop('stage');s=SharedPlan(**d);_,t=self.row(s);v=self.durable(s);need((t.before.revision,t.before.last_nonce,t.before.progress)==(rev,nonce,prior),'changed Alchemy chain');rev=t.after.revision;nonce=s.nonce;prior=t.after.progress;permit=self.shared.release_permit(s)
   if permit is None:need(self.shared.outstanding(owner) is not None and self.shared.outstanding(owner)[0]==s and rev==current[0],'unreleased Alchemy outside current owner fence')
   else:need(permit.payload==canonical(dict(plan=s.body(),phase='SETTLED',tick=v.settled_tick,receipt=v.receipt)),'wrong exact Alchemy release');released=prior;seen.add(nonce)
  need((rev,nonce,prior)==current and seen=={n for n, in self.shared.db.execute("SELECT nonce FROM owner_operation WHERE owner=? AND lane='ALCHEMY' AND state='settled'",(owner,))},'missing exact independent Alchemy receipt')
  return released.xp,bisect_right(CURVE,released.xp),released.practice

def combined_levels(workshop,alchemy,owner):
 """Read-only authoritative shared-fence progression; never a second XP writer."""
 from stage33_workshop_paid import Journal as WorkshopJournal
 need(type(workshop) is WorkshopJournal and type(alchemy) is Journal and workshop.shared is alchemy.shared,'exact same shared Workshop and Alchemy owner scope required')
 totals,_=workshop.levels(owner);extra,_,_=alchemy.level(owner);xp=(totals[0],totals[1],min(CURVE[-1],totals[2]+extra));return xp,tuple(bisect_right(CURVE,n) for n in xp)
