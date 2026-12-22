"""OFF Stage33 Alchemy exact offhand field application and durable cooldown continuity.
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
SCHEMA='origins/stage33-alchemy-use/1';WIRE='origins/stage33-native-alchemy-use/1';DOMAIN=(WIRE+'\0').encode()
CURVE=(0,16,40,80,132,196,272,360,460,576)
from stage33_alchemy_paid import Book as PaidBook,recipes,fingerprint,h,sh
from stage33_gather_continuity import tool_digest
SALVE_STANDS={'pith_west':(-1289,105,-441),'pith_south':(-1287,105,-440)}
CHALK_STANDS={'basalt_shoulder':(-1077,99,664),'calcite_rib':(-1032,94,713),'dry_fan':(-968,91,675)}
NIGHT='minecraft:night_vision'
def night(ticks):return Effect(NIGHT,'{duration:'+str(ticks)+',id:"minecraft:night_vision",show_icon:0b,show_particles:0b}')
class Book:
 def __init__(self,archive):
  paid=PaidBook(archive);self.recipes=paid.recipes
  names={'ORIGINS-Meltwater-Lantern-Salve-Q2-OFF.zip','ORIGINS-Blackglass-Survey-Chalk-OFF.zip'}
  if type(archive) is dict:members=archive
  else:
   prefix='ORIGINS-Staged-Physical-33-OFF/datapacks/' if h(archive)==STAGE else 'REVIEW_ONLY/'
   with ZipFile(BytesIO(archive)) as z:members={n:z.read(prefix+n) for n in names}
  with ZipFile(BytesIO(members['ORIGINS-Meltwater-Lantern-Salve-Q2-OFF.zip'])) as z:
   p='data/origins_private_lantern_salve/function/'
   for q,t in [(1,18),(2,28)]:
    body=z.read(p+('' if q==1 else 'q2/')+'apply.mcfunction')
    need(f'effect give @s minecraft:night_vision {t} 0 true'.encode() in body and b'active_effects[{id:"minecraft:night_vision"}]' in body and b'owml_cd 1200' in body and b'run item modify entity @s weapon.offhand' in body,'exact Salve actual native effect/cooldown source changed')
   need(b'scoreboard players remove @a[scores={owml_cd=1..}] owml_cd 1' in z.read(p+'tick.mcfunction'),'Salve cooldown was not active-player ticks')
  with ZipFile(BytesIO(members['ORIGINS-Blackglass-Survey-Chalk-OFF.zip'])) as z:
   p='data/origins_blackglass_survey_chalk/function/';pay=z.read(p+'pay.mcfunction')
   need(b'owmc_due 1200' in pay and b'owmc_dur = @s owrp_leaves' in pay and b'item modify entity @s weapon.offhand' in pay and b'owmc_due > #local owmc_time' in z.read(p+'show.mcfunction') and all(k.encode() in z.read(p+'report.mcfunction') for k in CHALK_STANDS),'exact private Chalk survey window and source changed')
@dataclass(frozen=True)
class Progress:
 salve_due_active:int=0;chalk_due_world:int=0;chalk_session:str|None=None;chalk_leave:int=0;last_active:int=0
 def valid(self):return type(self.salve_due_active) is int and 0<=self.salve_due_active<=2147483647 and type(self.chalk_due_world) is int and 0<=self.chalk_due_world<2**63 and type(self.chalk_leave) is int and 0<=self.chalk_leave<=2147483000 and type(self.last_active) is int and 0<=self.last_active<=2147483647 and (self.chalk_session is None and self.chalk_leave==0 if self.chalk_due_world==0 else uid(self.chalk_session))
@dataclass(frozen=True)
class Effect:
 id:str;snbt:str
 def valid(self):return type(self.id) is str and ':' in self.id and type(self.snbt) is str and 1<=len(self.snbt)<=16384 and f'id:"{self.id}"' in self.snbt
def effects_sha(effects):
 need(type(effects) is tuple and len(effects)<=128 and all(type(x) is Effect and x.valid() for x in effects) and tuple(x.id for x in effects)==tuple(sorted(set(x.id for x in effects))),'exact complete ordered native effect serializations')
 return h(canonical([asdict(x) for x in effects]))
@dataclass(frozen=True)
class Snapshot:
 owner:str;world:str;session:str;revision:int;last_nonce:str|None;selected:int;cells:tuple;progress:Progress;effects:tuple
@dataclass(frozen=True)
class Request:
 owner:str;world:str;session:str;nonce:str;tick:int;realm:int;quality:int;site:str;active_ticks:int;leave_count:int;main_serial:str|None
@dataclass(frozen=True)
class Gate:
 request:Request;custody_sha:str;station_sha:str;profile_sha:str;authenticated:bool;old_writers_off:bool;earned_native_source:bool
@dataclass(frozen=True)
class Transition:
 request:Request;recipe:object;gate:Gate;before:Snapshot;after:Snapshot;duration:int
def project(book,r,b,g):
 need(type(book) is Book and type(r) is Request and type(b) is Snapshot and type(g) is Gate and g.request==r and all(uid(x) for x in (r.owner,r.world,r.session,r.nonce)) and len({r.owner,r.world,r.session,r.nonce})==4 and (r.owner,r.world,r.session)==(b.owner,b.world,b.session) and type(r.tick) is int and 0<=r.tick<2**63-1201 and type(r.realm) is int and type(r.quality) is int and (r.realm,r.quality) in book.recipes and type(b.revision) is int and 0<=b.revision<2**63-1 and (b.last_nonce is None if b.revision==0 else uid(b.last_nonce)) and b.last_nonce!=r.nonce and type(b.selected) is int and 0<=b.selected<9 and type(b.progress) is Progress and b.progress.valid() and type(r.active_ticks) is int and b.progress.last_active<=r.active_ticks<=2147482447 and type(r.leave_count) is int and 0<=r.leave_count<=2147483000 and all(sh(x) for x in (g.custody_sha,g.station_sha,g.profile_sha)) and all(x is True for x in (g.authenticated,g.old_writers_off,g.earned_native_source)),'exact actual current Alchemy field owner, active clock and source required')
 inventory_digest(b.cells);effects_sha(b.effects);v=book.recipes[r.realm,r.quality];off=b.cells[40];need(type(off) is Cell and (off.digest,off.count,off.key,off.grade)==(v.output,1,None,None),'exact single paid alchemical offhand required')
 p=b.progress;aftereffects=b.effects
 if r.realm==1:
  need(r.site in SALVE_STANDS and r.main_serial is None and r.active_ticks>=p.salve_due_active and all(e.id!=NIGHT for e in b.effects),'Salve exact dry bank, active-player cooldown or existing Night Vision blocks use')
  duration=360 if r.quality==1 else 560;aftereffects=tuple(sorted((*b.effects,night(duration)),key=lambda e:e.id));p=replace(p,salve_due_active=r.active_ticks+1200,last_active=r.active_ticks)
 else:
  need(r.site in CHALK_STANDS and uid(r.main_serial) and b.cells[b.selected]==Cell(tool_digest('owrh_uses3'),1,None,None) and r.tick>=p.chalk_due_world,'Chalk requires exact issued Ashford Pick and actual Blackglass stand after cooldown')
  duration=1200;p=replace(p,chalk_due_world=r.tick+duration,chalk_session=r.session,chalk_leave=r.leave_count,last_active=r.active_ticks)
 cells=list(b.cells);cells[40]=None;after=replace(b,revision=b.revision+1,last_nonce=r.nonce,cells=tuple(cells),progress=p,effects=aftereffects)
 return Transition(r,v,g,b,after,duration)
def payload(t):return canonical(asdict(t))
def progress(d):return Progress(**d)
def decode(book,raw):
 d=json.loads(raw);r=Request(**d['request']);b=d['before'];s=Snapshot(**{**b,'cells':tuple(None if c is None else Cell(**c) for c in b['cells']),'progress':progress(b['progress']),'effects':tuple(Effect(**e) for e in b['effects'])});g=Gate(**{**d['gate'],'request':r});t=project(book,r,s,g);need(payload(t)==raw,'changed immutable Alchemy field-use order');return t
@dataclass(frozen=True)
class Wire:
 raw:bytes;tag:bytes
def fields(t,s,tick):
 r=t.request;need(type(s) is SharedPlan and s.valid() and s.lane=='ALCHEMY_USE' and s.intent==h(payload(t)) and (s.owner,s.world,s.session,s.nonce)==(r.owner,r.world,r.session,r.nonce) and type(tick) is int and s.observed<=r.tick==tick<=s.expires,'exact shared ALCHEMY_USE scope required')
 return dict(schema=WIRE,geometry=GEOMETRY,stage=STAGE,packset=PACKSET,source=t.recipe.source,owner=r.owner,world=r.world,session=r.session,deployment=s.deployment,nonce=r.nonce,tick=tick,realm=r.realm,quality=r.quality,site=r.site,activeTicks=r.active_ticks,leaveCount=r.leave_count,mainSerial=r.main_serial or '',revision=t.after.revision,priorNonce=t.before.last_nonce or '',selected=t.before.selected,slot=40,sharedRevision=s.revision,fencePlanSha=h(canonical(s.body())),intent=s.intent,gateSha=h(canonical(asdict(t.gate))),beforeSha=inventory_digest(t.before.cells),afterSha=inventory_digest(t.after.cells),beforeProgress=asdict(t.before.progress),afterProgress=asdict(t.after.progress),duration=t.duration,effectsBefore=effects_sha(t.before.effects),effectsAfter=effects_sha(t.after.effects))
def verify(t,s,tick,wire,key):
 need(type(wire) is Wire and type(wire.raw) is bytes and 1<=len(wire.raw)<=8192 and type(wire.tag) is bytes and len(wire.tag)==32 and compare_digest(wire.tag,digest(key,DOMAIN+wire.raw,'sha256')),'exact authenticated Alchemy field same-file wire required')
 d=json.loads(wire.raw);need(type(d) is dict and canonical(d)==wire.raw,'noncanonical native Alchemy field proof');file=d.pop('nativeFileSha',None);need(sh(file) and canonical(d)==canonical(fields(t,s,tick)),'wrong native Alchemy field food/XP projection');return Settlement(s,h(wire.raw),file,tick)
class Journal:
 def __init__(self,path,book,shared,key,*,create=False):
  need(type(book) is Book and type(shared) is OwnerFenceJournal and type(key) is bytes and len(key)==32 and any(key) and key not in (*shared.keys.values(),shared._coordinator),'independent source/ALCHEMY_USE/native key required');self.book=book;self.shared=shared;self.key=key;p=Path(path).absolute();need(not p.is_symlink(),'no Alchemy field journal symlink')
  if create:fd=os.open(p,os.O_CREAT|os.O_EXCL|os.O_WRONLY,0o600);os.close(fd)
  need(p.is_file() and p.stat().st_nlink==1 and p.stat().st_mode&0o077==0,'private Alchemy field ledger required');self.db=sqlite3.connect(p.as_uri()+'?mode=rw',uri=True,isolation_level=None,timeout=5)
  try:
   self.db.execute('PRAGMA journal_mode=DELETE');self.db.execute('PRAGMA synchronous=EXTRA')
   if create:
    with self.tx():
     self.db.execute('CREATE TABLE meta(schema TEXT,world TEXT,deployment TEXT,stage TEXT)');self.db.execute('INSERT INTO meta VALUES(?,?,?,?)',(SCHEMA,shared.world,shared.deployment,STAGE));self.db.execute('CREATE TABLE owners(owner TEXT PRIMARY KEY,revision INTEGER,nonce TEXT,progress BLOB)');self.db.execute("CREATE TABLE orders(nonce TEXT PRIMARY KEY,owner TEXT,phase TEXT CHECK(phase IN ('PREPARED','STARTED','COMMITTED')),payload BLOB,scope BLOB,started INTEGER,saved INTEGER,raw BLOB,tag BLOB,file TEXT UNIQUE,receipt TEXT UNIQUE)");self.db.execute("CREATE UNIQUE INDEX pending_owner ON orders(owner) WHERE phase!='COMMITTED'")
    fd=os.open(p.parent,os.O_RDONLY|os.O_DIRECTORY)
    try:os.fsync(fd)
    finally:os.close(fd)
   need(self.db.execute('SELECT * FROM meta').fetchall()==[(SCHEMA,shared.world,shared.deployment,STAGE)],'foreign historical Alchemy field ledger')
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
  p=progress(json.loads(row[2]));need(p.valid() and canonical(asdict(p))==row[2],'invalid durable Alchemy field progress');return row[0],row[1],p
 def enroll(self,host,owner):
  b=stable(host.snapshot,owner);need(type(b) is Snapshot and (b.owner,b.world,b.revision,b.last_nonce,b.progress)==(owner,self.shared.world,0,None,Progress()) and stable(host.fresh_enrollment_authorized,owner,b) is True,'fresh exact native Alchemy field account required')
  with self.tx():need(self.current(owner) is None,'duplicated Alchemy field enrollment');self.db.execute('INSERT INTO owners VALUES(?,0,NULL,?)',(owner,canonical(asdict(Progress()))))
 def prepare(self,host,r,s,g):
  t=project(self.book,r,stable(host.snapshot,r.owner),g);fields(t,s,r.tick)
  need((s.deployment,s.world)==(self.shared.deployment,self.shared.world) and stable(host.exact_current_alchemy_use_gate,t) is True,'native current paid ingredient, court, profile not independently verified')
  with self.tx():
   need(self.current(r.owner)==(t.before.revision,t.before.last_nonce,t.before.progress) and self.shared.outstanding(r.owner) is None and self.db.execute("SELECT 1 FROM orders WHERE nonce=? OR (owner=? AND phase!='COMMITTED')",(r.nonce,r.owner)).fetchone() is None,'outstanding Alchemy field order or owner action')
   self.db.execute("INSERT INTO orders VALUES(?,?,'PREPARED',?,?,NULL,NULL,NULL,NULL,NULL,NULL)",(r.nonce,r.owner,payload(t),canonical(s.body())))
  return t
 def row(self,s):
  r=self.db.execute('SELECT phase,payload,scope,started,saved,raw,tag,file,receipt FROM orders WHERE nonce=?',(s.nonce,)).fetchone();need(r is not None and r[2]==canonical(s.body()),'missing immutable Alchemy field order');t=decode(self.book,r[1]);fields(t,s,t.request.tick);return r,t
 def start(self,host,s):
  r,t=self.row(s);held=self.shared.outstanding(s.owner);need(r[0]=='PREPARED' and held is not None and held[0]==s and held[1]=='started' and stable(host.snapshot,s.owner)==t.before and stable(host.exact_current_alchemy_use_gate,t) is True and stable(host.exact_alchemy_use_frozen,t,s) is True,'no exact actual shared STARTED Alchemy field owner scope')
  with self.tx():
   need(self.row(s)==(r,t) and self.current(s.owner)==(t.before.revision,t.before.last_nonce,t.before.progress) and self.shared.outstanding(s.owner)==held,'changed Alchemy field owner before native mutation');self.db.execute("UPDATE orders SET phase='STARTED',started=? WHERE nonce=?",(held[2],s.nonce))
  return t
 def durable(self,s):
  r,t=self.row(s);need(r[0]=='COMMITTED' and type(r[3]) is int and type(r[4]) is int and r[3]<=r[4]<=min(r[3]+40,s.expires+40),'no committed exact native Alchemy field evidence');v=verify(t,s,r[4],Wire(r[5],r[6]),self.key);need((v.native_file,v.receipt)==r[7:9],'changed durable Alchemy field receipt');return v
 def recover(self,host,s):
  r,t=self.row(s)
  if r[0]=='COMMITTED':return self.durable(s)
  held=self.shared.outstanding(s.owner);need(r[0]=='STARTED' and held is not None and held[0]==s and held[1] in ('started','quarantined') and held[2]==r[3],'missing exact native Alchemy field dispatch')
  tick=stable(host.native_alchemy_use_tick,t);need(type(tick) is int and r[3]<=tick<=min(r[3]+40,s.expires+40),'wrong native save tick');wire=stable(host.native_alchemy_use_wire,t);v=verify(t,s,tick,wire,self.key)
  need(stable(host.exact_alchemy_use_same_file_frozen,t,s,v.native_file) is True and stable(host.snapshot,s.owner)==t.after,'changed native Alchemy field same-file inventory and XP')
  with self.tx():
   need(self.row(s)==(r,t) and self.current(s.owner)==(t.before.revision,t.before.last_nonce,t.before.progress) and self.shared.outstanding(s.owner)==held,'changed Alchemy field head during commit');self.db.execute('UPDATE owners SET revision=?,nonce=?,progress=? WHERE owner=?',(t.after.revision,s.nonce,canonical(asdict(t.after.progress)),s.owner));self.db.execute("UPDATE orders SET phase='COMMITTED',saved=?,raw=?,tag=?,file=?,receipt=? WHERE nonce=?",(tick,wire.raw,wire.tag,v.native_file,v.receipt,s.nonce))
  return v
 def released(self,owner):
  current=self.current(owner);need(current is not None,'unknown Alchemy field');released=prior=Progress();rev=0;nonce=None;seen=set()
  for raw, in self.db.execute("SELECT scope FROM orders WHERE owner=? AND phase='COMMITTED' ORDER BY rowid",(owner,)):
   d=json.loads(raw);d.pop('schema');d.pop('stage');s=SharedPlan(**d);_,t=self.row(s);v=self.durable(s);need((t.before.revision,t.before.last_nonce,t.before.progress)==(rev,nonce,prior),'changed Alchemy field chain');rev=t.after.revision;nonce=s.nonce;prior=t.after.progress;permit=self.shared.release_permit(s)
   if permit is None:need(self.shared.outstanding(owner) is not None and self.shared.outstanding(owner)[0]==s and rev==current[0],'unreleased Alchemy field outside current owner fence')
   else:need(permit.payload==canonical(dict(plan=s.body(),phase='SETTLED',tick=v.settled_tick,receipt=v.receipt)),'wrong exact Alchemy field release');released=prior;seen.add(nonce)
  need((rev,nonce,prior)==current and seen=={n for n, in self.shared.db.execute("SELECT nonce FROM owner_operation WHERE owner=? AND lane='ALCHEMY_USE' AND state='settled'",(owner,))},'missing exact independent Alchemy field receipt')
  return released

def private_survey(journal,nodes,host,owner,session,world_tick,leave_count):
 """Read-only paid Chalk display; no stock claim or other owner identity."""
 from stage33_gather_node_bridge import Nodes
 need(type(journal) is Journal and type(nodes) is Nodes and nodes.wear.shared is journal.shared and uid(owner) and uid(session) and type(world_tick) is int and 0<=world_tick<=2**63-1201 and type(leave_count) is int and 0<=leave_count<=2147483000,'exact same shared source and survey identity required')
 head=journal.released(owner)
 if journal.shared.outstanding(owner) is not None:return None
 current=journal.current(owner);need(current is not None and current[2]==head and current[0]>0 and uid(current[1]),"exact released current Chalk marker required")
 if head.chalk_session!=session or head.chalk_leave!=leave_count or not (0<head.chalk_due_world-world_tick<=1200) or stable(host.exact_private_chalk_view,owner,session,world_tick,leave_count) is not True:return None
 frame=nodes.display_frame(world_tick);pools=frame['pools'];need(set(CHALK_STANDS)<=set(pools),'actual canonical Blackglass node roster missing')
 result={}
 for k in CHALK_STANDS:
  visible=stable(host.exact_private_chalk_shape,owner,session,k,world_tick) is True
  # Shared node availability ABI: 0 unseen, 1 ready, 2 held, 3 resting.
  # Canonical Chalk HUD ABI: 0 unseen, 1 ready, 2 resting, 3 held.
  state=pools[k]['state'];need(type(state) is int and 0<=state<=3,'unknown actual Blackglass stock state')
  result[k]=(0,1,3,2)[state] if visible else 0
 return dict(schema="origins/stage33-private-chalk-display/1",stage=STAGE,geometry=GEOMETRY,owner=owner,world=journal.shared.world,deployment=journal.shared.deployment,session=session,tick=world_tick,expires=head.chalk_due_world,leaveCount=leave_count,revision=current[0],nonce=current[1],headSha=h(canonical(asdict(head))),states=result)

CHALK_DISPLAY_DOMAIN=b'origins/stage33-private-chalk-display/1\0'
def signed_private_survey(journal,nodes,host,owner,session,world_tick,leave_count,key):
 need(type(key) is bytes and len(key)==32 and any(key) and key not in (journal.key,*journal.shared.keys.values(),journal.shared._coordinator),'independent private Chalk display key required')
 frame=private_survey(journal,nodes,host,owner,session,world_tick,leave_count)
 if frame is None:return None
 raw=canonical(frame);return Wire(raw,digest(key,CHALK_DISPLAY_DOMAIN+raw,'sha256'))
