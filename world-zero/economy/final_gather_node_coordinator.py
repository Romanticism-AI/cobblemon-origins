"""OFF final-stage shared gather stock + full wear + XP in one durable node/order ledger.
The current final 33 staged map has all packs disabled. This candidate never mounts a host.
"""
from dataclasses import dataclass,asdict,replace
from uuid import UUID
from hashlib import md5
from pathlib import Path
from contextlib import contextmanager
from zipfile import ZipFile
from io import BytesIO
import json,sqlite3,os
from final_gather_profession_progress import Book as XPBook,Progress,Wear,PaidGather,Mark,GEOMETRY,PACKSET,h,hv,uid,need,canon,plan
from final_gather_xp_journal import Saved,progress_doc,mark_doc,stable
SCHEMA='origins/final-shared-gather-node/1/cb094'
MARKER='bd72e57894c52d883f1a3345559f08d04226bfdab1a7034319033cea92e93876'
@dataclass(frozen=True)
class Site:
 alias:str;pool:str;origin:int;material:str;wear_key:str;renew:int;source:str;provider:str
class Book:
 def __init__(self,packset,stormfern):
  need(h(packset)==PACKSET and h(stormfern)==MARKER,'exact final33 and separate native Stormfern marker candidate')
  self.xp=XPBook(packset);self.sites={}
  with ZipFile(BytesIO(packset)) as p,ZipFile(BytesIO(stormfern)) as s:
   raw=p.read('REVIEW_ONLY/ORIGINS-Native-Gather-Markers-OFF.zip')
   with ZipFile(BytesIO(raw)) as z:base=json.loads(z.read('origins-native-gather-marker.json'))
   extra=json.loads(s.read('origins-native-stormfern-marker.json'))
   need(base['geometry']==extra['geometry']==GEOMETRY and not base['active'] and not extra['active'] and extra['prior33']==PACKSET,'closed exact candidate markers')
   for alias,v in base['sites'].items():
    if v['realm']==1:material,wear,renew='frostpine_timber','owze_dur',600
    else:need(v['realm']==3,'unexpected native source realm');material,wear,renew='blackglass_copper','owrh_uses3',700
    self.sites[alias]=Site(alias,alias,1,material,wear,renew,v['source'],h(raw))
   for alias,v in extra['sites'].items():self.sites[alias]=Site(alias,v['pool'],v['origin'],'stormfern_fiber','owrh_uses2',500,v['source'],MARKER)
  need(len(self.sites)==12 and len({v.pool for v in self.sites.values()})==9,'exact shared resource graph')
@dataclass(frozen=True)
class Cell:
 digest:str;count:int;key:str|None;grade:int|None
 def valid(self):return hv(self.digest) and type(self.count) is int and 1<=self.count<=64 and ((self.key is None and self.grade is None) or (type(self.key) is str and self.key.replace('_','').isalnum() and type(self.grade) is int and 1<=self.grade<=3))
def inventory_digest(cells):
 need(type(cells) is tuple and len(cells)==41 and all(v is None or type(v) is Cell and v.valid() for v in cells),'exact 41 native cells required');parts=['origins/final-gather-native-inventory/1\n']
 for i,c in enumerate(cells):parts.append(f'{i}='+('-' if c is None else f'{c.digest},{c.count},{c.key or "-"},{c.grade if c.grade is not None else "-"}')+'\n')
 return h(''.join(parts).encode('ascii'))
def commodity(material,grade):
 if material=='frostpine_timber':text='{components:{"minecraft:custom_data":{stillwing:{quality:'+str(grade)+',timber:1b}},"minecraft:custom_model_data":423211,"minecraft:custom_name":'+chr(39)+'"Frostpine Timber · Q'+str(grade)+'"'+chr(39)+'},count:1,id:"minecraft:stick"}'
 elif material=='stormfern_fiber':text='{components:{"minecraft:custom_data":{origins_realm_harvest:{gather:1b,quality:'+str(grade)+',realm:2}},"minecraft:custom_model_data":423231,"minecraft:custom_name":'+chr(39)+'"Stormfern Fiber Q'+str(grade)+'"'+chr(39)+'},count:1,id:"minecraft:string"}'
 else:need(material=='blackglass_copper','unknown native commodity');text='{components:{"minecraft:custom_data":{origins_realm_harvest:{gather:1b,quality:'+str(grade)+',realm:3}},"minecraft:custom_model_data":423233,"minecraft:custom_name":'+chr(39)+'"Blackglass Copper Q'+str(grade)+'"'+chr(39)+'},count:1,id:"minecraft:raw_copper"}'
 return h(b'origins/iceglass-native-unit/1\n'+text.encode())
@dataclass(frozen=True)
class Snapshot:
 progress:Progress;wear:tuple;cells:tuple;selected:int;session:str
@dataclass(frozen=True)
class Hit:
 event:str;owner:str;world:str;session:str;stage:str;alias:str;pool:str;marker:str;serial:str;tick:int;source:str;origin:int;leave_count:int;direct:bool;authenticated:bool;loaded:bool;grounded:bool
@dataclass(frozen=True)
class Intent:
 hit:Hit;before:Snapshot;afterCells:tuple;paid:PaidGather

def event_id(owner,marker,pool,tick):return str(UUID(bytes=md5(f'origins/current-native-gather/1/{GEOMETRY}/{owner}/{marker}/{pool}/{tick}'.encode('ascii')).digest(),version=3))
def snap(d):return Snapshot(progress_doc(d['progress']),tuple(Wear(**v) for v in d['wear']),tuple(None if v is None else Cell(**v) for v in d['cells']),d['selected'],d['session'])
def intent(raw):
 d=json.loads(raw);p=d['paid'];p['wear_before_vector']=tuple(Wear(**v) for v in p['wear_before_vector']);p['wear_after_vector']=tuple(Wear(**v) for v in p['wear_after_vector']);return Intent(Hit(**d['hit']),snap(d['before']),tuple(None if v is None else Cell(**v) for v in d['afterCells']),PaidGather(**p))
class Coordinator:
 _schema=SCHEMA
 def _extra_init(self):pass
 def __init__(self,path,world,book,*,create=False):
  need(uid(world) and type(book) is Book,'exact final world and source required');self.world=world;self.book=book;p=Path(path).absolute();need(not p.is_symlink(),'no final ledger symlink')
  if create:fd=os.open(p,os.O_CREAT|os.O_EXCL|os.O_WRONLY,0o600);os.close(fd)
  need(p.is_file() and p.stat().st_nlink==1 and p.stat().st_mode&0o077==0,'private untouched final ledger required');self.db=sqlite3.connect(p.as_uri()+'?mode=rw',uri=True,isolation_level=None,timeout=5)
  try:
   self.db.execute('PRAGMA journal_mode=DELETE');self.db.execute('PRAGMA synchronous=EXTRA')
   if create:
    with self.tx():
     self.db.execute('CREATE TABLE meta(schema TEXT,world TEXT,last_tick INTEGER)');self.db.execute('INSERT INTO meta VALUES(?,?,0)',(self._schema,world));self.db.execute('CREATE TABLE owners(owner TEXT PRIMARY KEY,progress BLOB,wear BLOB)');self.db.execute('CREATE TABLE nodes(pool TEXT PRIMARY KEY,due INTEGER,holder TEXT,session TEXT,serial TEXT,marker TEXT,origin INTEGER,leaves INTEGER,hits INTEGER,last_tick INTEGER,quality INTEGER)');self.db.executemany('INSERT INTO nodes VALUES(?,0,NULL,NULL,NULL,NULL,0,0,0,0,1)',[(k,) for k in sorted({v.pool for v in book.sites.values()})]);self.db.execute('CREATE TABLE strikes(event TEXT PRIMARY KEY)');self.db.execute('CREATE TABLE cadence(owner TEXT,wear TEXT,next_tick INTEGER,PRIMARY KEY(owner,wear))');self.db.execute('CREATE TABLE orders(event TEXT PRIMARY KEY,owner TEXT,pool TEXT,phase TEXT,intent BLOB,mark BLOB,file_sha TEXT)');self.db.execute('CREATE UNIQUE INDEX unresolved_owner ON orders(owner) WHERE phase!="COMMITTED"');self.db.execute('CREATE UNIQUE INDEX unresolved_pool ON orders(pool) WHERE phase!="COMMITTED"');self._extra_init()
    fd=os.open(p.parent,os.O_RDONLY|os.O_DIRECTORY)
    try:os.fsync(fd)
    finally:os.close(fd)
   need(self.db.execute('SELECT schema,world FROM meta').fetchall()==[(self._schema,world)],'wrong final ledger scope')
  except BaseException:self.db.close();raise
 @contextmanager
 def tx(self):
  self.db.execute('BEGIN IMMEDIATE')
  try:yield;self.db.execute('COMMIT')
  except BaseException:self.db.execute('ROLLBACK');raise
 def close(self):self.db.close()
 def owner(self,who):
  r=self.db.execute('SELECT progress,wear FROM owners WHERE owner=?',(who,)).fetchone();return (progress_doc(json.loads(r[0])),tuple(Wear(**v) for v in json.loads(r[1]))) if r else None
 def availability(self,pool,now):
  need(type(now) is int and 0<=now<=2**63-701,'exact saved world clock required');r=self.db.execute('SELECT due,holder,hits,last_tick FROM nodes WHERE pool=?',(pool,)).fetchone();need(r is not None,'unknown shared stock pool');due,holder,count,last=r
  if self.db.execute('SELECT 1 FROM orders WHERE pool=? AND phase!="COMMITTED"',(pool,)).fetchone() or now<last:return (0,False)
  if now<due:return (3,False)
  if holder is not None and now-last<100:return (2,1<=count<3 and 8<=now-last<=14)
  return (1,False)
 def display_frame(self,now):
  need(type(now) is int and self.db.execute('SELECT last_tick FROM meta').fetchone()[0]<=now<=2**63-701,'exact non-backward saved world display tick required');pools={}
  with self.tx():
   for key, in self.db.execute('SELECT pool FROM nodes ORDER BY pool'):
    state,cue=self.availability(key,now);pools[key]={'state':state,'cue':cue}
  need(len(pools)==9,'exact final shared marker pool roster');return {'schema':'origins/final-gather-display/1','geometry':GEOMETRY,'packset':PACKSET,'stormfernMarker':MARKER,'world':self.world,'tick':now,'pools':pools}
 def enroll(self,host,owner):
  s=stable(host.snapshot,owner);need(type(s) is Snapshot and s.progress.valid() and (s.progress.owner,s.progress.world,s.progress.revision,s.progress.xp)==(owner,self.world,0,(0,0,0)) and stable(host.fresh_authorized,owner,s) is True,'exact fresh enrollment required');inventory_digest(s.cells);need(type(s.wear) is tuple and 1<=len(s.wear)<=3 and tuple(v.key for v in s.wear)==tuple(sorted({v.key for v in s.wear})) and all(type(v) is Wear and v.valid() and (v.owner,v.world)==(owner,self.world) for v in s.wear) and len({v.serial for v in s.wear})==len(s.wear),'exact issued wear vector')
  with self.tx():need(self.owner(owner) is None,'already enrolled');self.db.execute('INSERT INTO owners VALUES(?,?,?)',(owner,canon(asdict(s.progress)),canon([asdict(v) for v in s.wear])))
 def submit(self,host,owner,event):
  h0=stable(host.native_hit,owner,event);need(type(h0) is Hit and (h0.event,h0.owner,h0.world,h0.stage)==(event,owner,self.world,GEOMETRY) and all(uid(v) for v in (event,owner,h0.session,h0.marker,h0.serial)) and type(h0.tick) is int and 0<=h0.tick<=2**63-701 and all(v is True for v in (h0.direct,h0.authenticated,h0.loaded,h0.grounded)),'exact final native hit required');site=self.book.sites.get(h0.alias);need(site is not None and (h0.pool,h0.origin,h0.source)==(site.pool,site.origin,site.source) and type(h0.leave_count) is int and 0<=h0.leave_count<=2147483000 and (site.origin==2 or h0.leave_count==0) and event==event_id(owner,h0.marker,site.pool,h0.tick),'wrong exact alias/shared pool identity')
  s=stable(host.snapshot,owner);need(type(s) is Snapshot and s.session==h0.session and s.progress.owner==owner and s.progress.world==self.world and s.progress.stage==GEOMETRY and type(s.selected) is int and 0<=s.selected<9 and stable(host.verified_source_scope,h0,s,site.provider) is True,'exact typed source and owner snapshot required');before_sha=inventory_digest(s.cells);tools=[v for v in s.wear if v.key==site.wear_key and v.serial==h0.serial and v.uses>=3 and s.cells[s.selected] is not None and v.native_unit_sha==s.cells[s.selected].digest];need(len(tools)==1,'exact issued held tool requires 3 wear');tool=tools[0]
  with self.tx():
   need(self.owner(owner)==(s.progress,s.wear) and self.db.execute('SELECT last_tick FROM meta').fetchone()[0]<=h0.tick,'owner state or world clock changed');need(not self.db.execute('SELECT 1 FROM strikes WHERE event=?',(event,)).fetchone() and not self.db.execute('SELECT 1 FROM orders WHERE phase!="COMMITTED" AND (owner=? OR pool=?)',(owner,site.pool)).fetchone(),'event replay or unresolved shared fence')
   due,holder,session,serial,marker,origin,leave,count,last,q=self.db.execute('SELECT due,holder,session,serial,marker,origin,leaves,hits,last_tick,quality FROM nodes WHERE pool=?',(site.pool,)).fetchone();need(h0.tick>=due,'shared stock recovering');cd=self.db.execute('SELECT next_tick FROM cadence WHERE owner=? AND wear=?',(owner,site.wear_key)).fetchone();need(cd is None or h0.tick>=cd[0],'six tick native cadence')
   if holder is not None and h0.tick-last>=100:holder=None;count=0;q=1
   if holder is not None:need((holder,session,serial,marker,origin,leave)==(owner,h0.session,h0.serial,h0.marker,h0.origin,h0.leave_count),'shared pool reserved by exact first native actor/origin')
   else:holder,session,serial,marker,origin,leave=owner,h0.session,h0.serial,h0.marker,h0.origin,h0.leave_count
   if count and 8<=h0.tick-last<=14:q+=1
   count+=1;need(1<=count<=3 and 1<=q<=3,'invalid shared strike/quality state')
   self.db.execute('INSERT INTO strikes VALUES(?)',(event,));self.db.execute('INSERT INTO cadence VALUES(?,?,?) ON CONFLICT(owner,wear) DO UPDATE SET next_tick=excluded.next_tick',(owner,site.wear_key,h0.tick+6));self.db.execute('UPDATE meta SET last_tick=?',(h0.tick,))
   if count<3:self.db.execute('UPDATE nodes SET holder=?,session=?,serial=?,marker=?,origin=?,leaves=?,hits=?,last_tick=?,quality=? WHERE pool=?',(holder,session,serial,marker,origin,leave,count,h0.tick,q,site.pool));return None
   cells=list(s.cells);digest=commodity(site.material,q);eligible=[i for i,c in enumerate(cells[:36]) if site.material=='blackglass_copper' and c is not None and c.count<64 and (c.digest,c.key,c.grade)==(digest,site.material,q)];slot=eligible[0] if eligible else next((i for i,c in enumerate(cells[:36]) if c is None),None);need(slot is not None,'full inventory; no output/wear/XP/stock spent');prior=cells[slot];cells[slot]=Cell(digest,1 if prior is None else prior.count+1,site.material,q);after=tuple(cells);wear=tuple(replace(v,uses=v.uses-3) if v==tool else v for v in s.wear);source=self.book.xp.source[site.material][3];paid=PaidGather(event,owner,self.world,h0.session,GEOMETRY,site.material,q,h0.tick,due,h0.tick+site.renew,tool.uses,tool.uses-3,s.selected,slot,tool.serial,tool.native_unit_sha,before_sha,inventory_digest(after),source,True,False,False,s.wear,wear);i=Intent(h0,s,after,paid);self.db.execute('INSERT INTO orders VALUES(?,?,?,"PREPARED",?,NULL,NULL)',(event,owner,site.pool,canon(asdict(i))));return i
 def start(self,host,event):
  row=self.db.execute('SELECT phase,intent FROM orders WHERE event=?',(event,)).fetchone();need(row is not None and row[0]=='PREPARED','one final native attempt from PREPARED only');i=intent(row[1]);need(stable(host.exclusive_started,i) is True and stable(host.snapshot,i.hit.owner)==i.before,'independent exact source/freeze and current native inventory required');paid=replace(i.paid,shared_stock_started=True,exclusive_player_freeze=True);m=plan(self.book.xp,paid,i.before.progress)
  with self.tx():need(self.db.execute('SELECT phase,intent FROM orders WHERE event=?',(event,)).fetchone()==row and self.owner(i.hit.owner)==(i.before.progress,i.before.wear),'shared order changed before STARTED');self.db.execute('UPDATE orders SET phase="STARTED",mark=? WHERE event=?',(canon(asdict(m)),event))
  return m
 def recover(self,host,event):
  row=self.db.execute('SELECT phase,intent,mark,file_sha FROM orders WHERE event=?',(event,)).fetchone();need(row is not None and row[0] in ('STARTED','COMMITTED'),'no actual STARTED final gather');i=intent(row[1]);m=mark_doc(row[2]);need(m.paid==replace(i.paid,shared_stock_started=True,exclusive_player_freeze=True) and m.before==i.before.progress and plan(self.book.xp,m.paid,m.before)==m,'stored exact node/XP plan changed')
  if row[0]=='COMMITTED':need(hv(row[3]),'missing exact receipt');return self.owner(m.before.owner)
  proof=stable(host.saved_same_file,m);need(type(proof) is Saved and proof.mark==m and hv(proof.native_file_sha) and all(v is True for v in (proof.same_file,proof.durable,proof.exact_native_output_and_wear,proof.independent_native_marker)) and stable(host.exact_still_frozen,m,proof) is True,'unresolved native same-file receipt; retain node and owner')
  with self.tx():
   need(self.db.execute('SELECT phase,intent,mark,file_sha FROM orders WHERE event=?',(event,)).fetchone()==row and self.owner(m.before.owner)==(m.before,m.paid.wear_before_vector),'final node/order changed before settlement');self.db.execute('UPDATE owners SET progress=?,wear=? WHERE owner=?',(canon(asdict(m.after)),canon([asdict(v) for v in m.paid.wear_after_vector]),m.before.owner));self.db.execute('UPDATE nodes SET due=?,holder=NULL,session=NULL,serial=NULL,marker=NULL,origin=0,leaves=0,hits=0,last_tick=0,quality=1 WHERE pool=?',(m.paid.after_due,i.hit.pool));self.db.execute('UPDATE orders SET phase="COMMITTED",file_sha=? WHERE event=?',(proof.native_file_sha,event))
  return m.after,m.paid.wear_after_vector
