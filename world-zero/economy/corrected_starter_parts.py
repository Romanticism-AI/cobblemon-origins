"""Fresh first service repair supply: exact paid materials; basic kit one-off
pre-service source, otherwise join ordinary corrected Workshop actual receipts.
"""
from corrected_starter_harvest import Journal as HarvestJournal,Head,Wire,Cell,inventory_digest,commodity,h,canonical,need,stable,Plan,Settlement,uid,sh,signed
from corrected_workshop_paid import Journal as WorkshopJournal
from dataclasses import dataclass,asdict,replace
from pathlib import Path
from contextlib import contextmanager
from uuid import UUID
from hmac import digest
import os,json,sqlite3
from stage33_cook_paid import fingerprint
from stage33_gather_continuity import part_digest
def paid_workshop_scopes(workshop,shared,owner,before_tick=None):
 """Read-only exact historical cutoff. Never trust mutable local observed tick.
 Authenticate each independently settled common plan first; require complete
 local committed roster. Unreleased local rows still receive original deep
 verification, even if their asserted observation is in the future.
 """
 local=workshop.db.execute("SELECT nonce,scope FROM orders WHERE owner=? AND phase='COMMITTED' ORDER BY rowid",(owner,)).fetchall()
 def parse(nonce,raw):
  d=json.loads(raw);d.pop('schema');p=Plan(**d);need(p.valid() and p.owner==owner and p.lane=='WORKSHOP' and p.nonce==nonce and canonical(p.body())==raw,'exact canonical paid Workshop scope');return p
 local_by={n:raw for n,raw in local};need(len(local_by)==len(local),'duplicate committed Workshop nonce')
 def common_rows():
  head=shared.db.execute("SELECT revision,tick FROM owner_head WHERE owner=?",(owner,)).fetchone()or(0,0)
  revisions=[r for r, in shared.db.execute("SELECT revision FROM owner_operation WHERE owner=? AND state='settled' ORDER BY revision",(owner,))]
  need(type(head[0]) is int and head[0]>=0 and len(revisions)==head[0] and all(r==i+1 for i,r in enumerate(revisions)),'incomplete common settled owner revision history')
  # Include signed plan/settlement identity even if a mutable index column
  # was damaged, so changing an old Workshop row's indexed owner/lane
  # cannot hide its debit behind the historical cutoff.
  rows=shared.db.execute("""SELECT nonce,owner,lane,revision,plan FROM owner_operation WHERE state='settled' AND
    ((owner=? AND lane='WORKSHOP') OR
     (json_extract(CAST(plan AS TEXT),'$.owner')=? AND json_extract(CAST(plan AS TEXT),'$.lane')='WORKSHOP') OR
     (json_extract(CAST(receipt AS TEXT),'$.plan.owner')=? AND json_extract(CAST(receipt AS TEXT),'$.plan.lane')='WORKSHOP')) ORDER BY revision""",(owner,owner,owner)).fetchall()
  return head,tuple(revisions),rows
 head,revisions,outer=common_rows();released={}
 for n,index_owner,index_lane,index_revision,raw in outer:
  p=parse(n,raw);need((index_owner,index_lane,index_revision)==(p.owner,p.lane,p.revision),'changed indexed common paid Workshop scope');permit=shared.release_permit(p)
  # release_permit authenticates stored SETTLE HMAC and exact full Plan,
  # including observed and owner scope. A missing/tampered local old row
  # cannot disappear behind a forged future tick.
  need(permit is not None and json.loads(permit.payload).get('phase')=='SETTLED' and local_by.get(n)==raw,'missing exact local/common settled Workshop scope');released[n]=p
 need(len(released)==len(outer),'duplicate settled Workshop nonce')
 result=[];prior_revision=0
 for n,raw in local:
  p=parse(n,raw);need(p.revision>prior_revision,"regressed local paid Workshop chronology");prior_revision=p.revision
  if before_tick is not None and p.observed>before_tick and released.get(n)==p:continue
  result.append(p)
 need(local==workshop.db.execute("SELECT nonce,scope FROM orders WHERE owner=? AND phase='COMMITTED' ORDER BY rowid",(owner,)).fetchall() and (head,revisions,outer)==common_rows(),'changed historical Workshop scope roster')
 return tuple(result)
KIT_SOURCE='f4b00920093cefc3209b8f9cdb5760d4f7199b3b368df13f695a1e6b206600b8'
KIT_TEXT='{components:{"minecraft:custom_data":{stillwing:{kit:1b}},"minecraft:custom_model_data":423212,"minecraft:custom_name":\'"Stillwing Repair Kit"\',"minecraft:max_stack_size":1},count:1,id:"minecraft:paper"}'
KIT=fingerprint(KIT_TEXT);SCHEMA='origins/corrected-first-repair-kit/1';WIRE=SCHEMA+'/native'
@dataclass(frozen=True)
class Request:
 owner:str;world:str;deployment:str;session:str;nonce:str;tick:int;selected:int;fieldProof:str
@dataclass(frozen=True)
class Order:
 request:Request;head:Head;inventoryBefore:tuple;inventoryAfter:tuple;slot:int;debits:tuple;creditsAfter:tuple
def project(q,head,cells):
 need(type(q) is Request and all(uid(v) for v in (q.owner,q.world,q.deployment,q.session,q.nonce)) and len({q.owner,q.world,q.deployment,q.session,q.nonce})==5 and type(q.tick) is int and 0<=q.tick<2**63-100 and type(q.selected) is int and 0<=q.selected<=8 and sh(q.fieldProof) and type(head) is Head and head.owner==q.owner and head.realm==1 and head.uses<=3 and sum(head.stock)>=2,'exact first FIELD worn Articuno tool and earned Timber required')
 inventory_digest(cells);free=[i for i,c in enumerate(cells[:36]) if c is None];need(free,'preexisting vacant output slot');need(cells[q.selected]==Cell(head.toolSha,1,None,None),'exact currently held physically owned tool')
 a=list(cells);credits=list(head.stock);take=2;debits=[]
 for grade in (1,2,3):
  for i,c in enumerate(a[:36]):
   if take and credits[grade-1] and c is not None and (c.digest,c.key,c.grade)==(commodity('frostpine_timber',grade),'frostpine_timber',grade):
    n=min(take,credits[grade-1],c.count);take-=n;credits[grade-1]-=n;debits.append((i,grade,n));a[i]=None if n==c.count else replace(c,count=c.count-n)
 need(take==0,'two genuine earned Timber present, no historical stock conversion');slot=free[0];a[slot]=Cell(KIT,1,None,None);return Order(q,head,cells,tuple(a),slot,tuple(debits),tuple(credits))
def source(harvest):
 need(harvest.book.sources.pins.get("ORIGINS-Canonical-Repair-Kit-OFF.zip")==KIT_SOURCE,"exact reviewed two-Timber basic kit source")
 return h(canonical(dict(schema=SCHEMA,scope=harvest.book.identity,provider=KIT_SOURCE,part=KIT,requiresFIELD=True,cost=2,priorServiceRequired=False,firstOnly=True,professionXp=0)))
def fields(harvest,t,s,tick):
 q=t.request;need(type(s) is Plan and s.valid() and (s.stage,s.geometry,s.packset,s.owner,s.world,s.deployment,s.session,s.nonce,s.lane)==(harvest.shared.stage,harvest.shared.geometry,harvest.shared.packset,q.owner,q.world,q.deployment,q.session,q.nonce,'STARTER_REPAIR_CRAFT') and s.intent==h(canonical(dict(source=source(harvest),order=asdict(t)))) and s.observed<=q.tick<=tick<=q.tick+40,'exact corrected first paid repair craft')
 return dict(schema=WIRE,source=source(harvest),provider=KIT_SOURCE,stage=s.stage,geometry=s.geometry,packset=s.packset,world=q.world,deployment=q.deployment,owner=q.owner,session=q.session,nonce=q.nonce,tick=tick,requestTick=q.tick,fieldProof=q.fieldProof,serial=t.head.serial,toolSha=t.head.toolSha,issueSha=t.head.issueSha,wear=t.head.uses,selected=q.selected,slot=t.slot,debits=t.debits,stockBefore=t.head.stock,stockAfter=t.creditsAfter,partSha=KIT,inventoryBefore=inventory_digest(t.inventoryBefore),inventoryAfter=inventory_digest(t.inventoryAfter),sharedRevision=s.revision,fencePlanSha=h(canonical(s.body())),intent=s.intent)
def verify(harvest,t,s,tick,w,key):
 d=json.loads(w.raw);file=d.get('nativeFileSha');need(sh(file),'native exact saved player file');doc=fields(harvest,t,s,tick);doc['nativeFileSha']=file;signed(WIRE,doc,w,key);return Settlement(s,h(w.raw),file,tick)
def decode(raw):
 d=json.loads(raw);q=Request(**d['request']);head=Head(**{**d['head'],'stock':tuple(d['head']['stock'])});t=project(q,head,tuple(None if c is None else Cell(**c) for c in d['inventoryBefore']));need(canonical(asdict(t))==raw,'changed first repair Kit order');return t
class Journal:
 def __init__(self,path,harvest,workshop,key,*,service_keys=None,create=False):
  need(type(harvest) is HarvestJournal and (workshop is None or type(workshop) is WorkshopJournal and workshop.shared is harvest.shared) and type(key) is bytes and len(key)==32 and any(key) and key not in (harvest.hit_key,harvest.native_key,harvest.issue.key,*harvest.shared.keys.values(),harvest.shared._coordinator),'exact corrected earned material/workshop source and distinct native key');self.harvest=harvest;self.workshop=workshop;self.service_keys=service_keys;self.shared=harvest.shared;self.key=key;p=Path(path).absolute();need(not p.is_symlink(),'no symlink')
  if create:fd=os.open(p,os.O_CREAT|os.O_EXCL|os.O_WRONLY,0o600);os.close(fd)
  need(p.is_file() and p.stat().st_nlink==1 and p.stat().st_mode&0o077==0,'private first part source');self.db=sqlite3.connect(p.as_uri()+'?mode=rw',uri=True,isolation_level=None,timeout=5);self.db.execute('PRAGMA journal_mode=DELETE');self.db.execute('PRAGMA synchronous=EXTRA')
  if create:
   with self.tx():
    self.db.execute('CREATE TABLE meta(source TEXT,world TEXT,deployment TEXT)');self.db.execute('INSERT INTO meta VALUES(?,?,?)',(source(harvest),self.shared.world,self.shared.deployment));self.db.execute('CREATE TABLE kit(owner TEXT PRIMARY KEY,nonce TEXT UNIQUE,doc BLOB,scope BLOB,phase TEXT,started INTEGER,saved INTEGER,raw BLOB,tag BLOB,file TEXT UNIQUE,receipt TEXT UNIQUE)');self.db.execute('CREATE TABLE service(owner TEXT PRIMARY KEY,nonce TEXT UNIQUE,partIssue TEXT UNIQUE,receipt TEXT UNIQUE,file TEXT UNIQUE,scope BLOB,wearAfter INTEGER,raw BLOB,tag BLOB,summary BLOB,summaryTag BLOB,custodyKeySha TEXT,paidKeySha TEXT)')
   fd=os.open(p.parent,os.O_DIRECTORY);os.fsync(fd);os.close(fd)
  need(self.db.execute('SELECT * FROM meta').fetchall()==[(source(harvest),self.shared.world,self.shared.deployment)],'foreign or historical first part ledger');harvest.attach_service_parts(self)
 @contextmanager
 def tx(self):
  self.db.execute('BEGIN IMMEDIATE')
  try:yield;self.db.execute('COMMIT')
  except BaseException:self.db.execute('ROLLBACK');raise
 def close(self):self.db.close()
 def prepare(self,host,q,s):
  t=project(q,self.harvest.custody(q.owner),stable(host.exact_first_kit_inventory,q));fields(self.harvest,t,s,q.tick);need(stable(host.exact_corrected_native_FIELD_and_kit_court,q,self.harvest.book.identity) is True,'actual FIELD milestone and exact Stillwing court')
  with self.tx():need(self.shared.outstanding(q.owner) is None and self.db.execute('SELECT 1 FROM kit WHERE owner=?',(q.owner,)).fetchone() is None,'duplicate initial repair kit');self.db.execute("INSERT INTO kit VALUES(?,?,?,?,'PREPARED',NULL,NULL,NULL,NULL,NULL,NULL)",(q.owner,q.nonce,canonical(asdict(t)),canonical(s.body())))
  return t
 def row(self,s):
  r=self.db.execute('SELECT phase,doc,scope,started,saved,raw,tag,file,receipt FROM kit WHERE owner=?',(s.owner,)).fetchone();need(r is not None and r[2]==canonical(s.body()),'exact first Kit order missing');t=decode(r[1]);fields(self.harvest,t,s,t.request.tick);return r,t
 def start(self,host,s):
  r,t=self.row(s);held=self.shared.outstanding(s.owner);need(r[0]=='PREPARED' and held is not None and held[0]==s and held[1]=='started' and stable(host.exact_corrected_native_FIELD_and_kit_court,t.request,self.harvest.book.identity) is True and stable(host.exact_first_kit_inventory,t.request)==t.inventoryBefore and stable(host.exact_first_kit_frozen,t,s) is True and self.harvest.custody(s.owner)==t.head,'exact actual first Kit STARTED')
  with self.tx():need(self.row(s)==(r,t),'changed first repair source');self.db.execute("UPDATE kit SET phase='STARTED',started=? WHERE owner=?",(held[2],s.owner))
  return t
 def durable(self,s):
  r,t=self.row(s);need(r[0]=='COMMITTED' and type(r[3]) is int and type(r[4]) is int and r[3]<=r[4]<=r[3]+40,'actual first Kit native proof absent');v=verify(self.harvest,t,s,r[4],Wire(r[5],r[6]),self.key);need((v.native_file,v.receipt)==r[7:9],'changed exact native kit receipt');return v
 def recover(self,host,s):
  r,t=self.row(s)
  if r[0]=='COMMITTED':return self.durable(s)
  held=self.shared.outstanding(s.owner);need(r[0]=='STARTED' and held is not None and held[0]==s and held[1] in ('started','quarantined') and held[2]==r[3],'actual shared native first kit dispatch missing')
  tick=stable(host.exact_first_kit_saved_tick,t);need(type(tick) is int and r[3]<=tick<=r[3]+40,'exact actual saved tick');w=stable(host.exact_first_kit_native_wire,t);v=verify(self.harvest,t,s,tick,w,self.key);need(stable(host.exact_first_kit_inventory,t.request)==t.inventoryAfter and stable(host.exact_first_kit_same_file,t,s,v.native_file) is True,'actual exact native repair part saved')
  with self.tx():need(self.row(s)==(r,t) and self.shared.outstanding(s.owner)==held and self.harvest.custody(s.owner)==t.head,'prior actual stock changed');self.db.execute("UPDATE kit SET phase='COMMITTED',saved=?,raw=?,tag=?,file=?,receipt=? WHERE owner=?",(tick,w.raw,w.tag,v.native_file,v.receipt,s.owner))
  return v
 def part_credit(self,owner,partSha,*,allow_consumed=False,before_tick=None):
  head=self.harvest.custody(owner) if before_tick is None else self.harvest.custody_before(owner,before_tick);need(allow_consumed or self.db.execute('SELECT 1 FROM service WHERE owner=?',(owner,)).fetchone() is None,'starter tool already serviced')
  if head.realm==1:
   need(partSha==KIT,'exact basic Stillwing Kit only');row=self.db.execute("SELECT scope FROM kit WHERE owner=? AND phase='COMMITTED'",(owner,)).fetchone();need(row is not None,'no earned first repair kit');d=json.loads(row[0]);d.pop('schema');s=Plan(**d);r,t=self.row(s);v=self.durable(s);p=self.shared.release_permit(s);need((t.head.owner,t.head.serial,t.head.issueSha)==(head.owner,head.serial,head.issueSha) and head.revision>=t.head.revision and all(a<=b for a,b in zip(t.head.stock,head.stock)) and p is not None and p.payload==canonical(dict(plan=s.body(),phase='SETTLED',tick=v.settled_tick,receipt=v.receipt)),'first paid Kit and exact wear release required');return v.receipt
  need(type(self.workshop) is WorkshopJournal,'actual corrected native Workshop receipt source required');stock=list(head.stock);rivet=[0]*3;parts=[]
  # Every prior relevant paid source must be released and conserve independently
  # harvested material grades, not merely match a custom item NBT.
  for s in paid_workshop_scopes(self.workshop,self.shared,owner,before_tick):
   _,p,e,g=self.workshop._row(s)
   if before_tick is not None and p.request.tick>before_tick:continue
   v=self.workshop.durable(s);permit=self.shared.release_permit(s);need(permit is not None and permit.payload==canonical(dict(plan=s.body(),phase='SETTLED',tick=v.settled_tick,receipt=v.receipt)),'unreleased Workshop craft cannot supply initial part')
   key=p.recipe.key
   if head.realm==2:need(key=='stormfern_wrap','nonstarter paid craft before first service')
   else:need(key in ('blackglass_rivet','cistern_fitting'),'nonstarter paid craft before first service')
   for slot,mat,grade,n in p.debits:
    target=stock if mat==('stormfern_fiber' if head.realm==2 else 'blackglass_copper') else rivet if mat=='blackglass_rivet' and head.realm==3 else None
    need(target is not None and target[grade-1]>=n,'native paid repair component not from earned starter stock');target[grade-1]-=n
   if key=='blackglass_rivet':rivet[p.recipe.grade-1]+=1
   else:
    digest=p.after.cells[p.output_slot].native_unit_sha;need(digest==part_digest(key,p.recipe.grade),'exact actual repair part native output');parts.append((digest,v.receipt))
  eligible=[receipt for digest,receipt in parts if digest==partSha];need(bool(eligible),'no exact independently paid starter repair part');return eligible[0]
 def service_custody(self,owner,partSha):
  c=self.harvest.issue.custody(owner);head=self.harvest.custody(owner);part=self.part_credit(owner,partSha);return {**c,'wearBefore':head.uses,'partIssueSHA':part}
 def settle_starter_service(self,p,custody_raw,custody_tag,summary_raw,summary_tag,custody_key,paid_key):
  from corrected_starter_service_journal import verify_native_custody
  need(self.service_keys==(custody_key,paid_key) and custody_key not in (*self.shared.keys.values(),self.shared._coordinator,self.key,self.harvest.hit_key,self.harvest.native_key,self.harvest.issue.key) and paid_key not in (*self.shared.keys.values(),self.shared._coordinator,self.key,self.harvest.hit_key,self.harvest.native_key,self.harvest.issue.key),'independent acquisition native service keys')
  e=verify_native_custody(p,custody_raw,custody_tag,summary_raw,summary_tag,custody_key,paid_key);m=e.marker
  row=self.db.execute('SELECT nonce,receipt,file,scope,wearAfter,raw,tag,summary,summaryTag,custodyKeySha,paidKeySha FROM service WHERE owner=?',(p.owner,)).fetchone();expected=(p.nonce,e.receiptSha,e.nativeFileSha,canonical(p.body()),m['wearAfter'],custody_raw,custody_tag,summary_raw,summary_tag,h(custody_key),h(paid_key))
  if row is not None:need(row==expected,'different repeated actual starter service');return e
  c=self.service_custody(p.owner,m['partSha']);need(c['owner']==p.owner and c['realm']==m['realm'] and UUID(c['toolSerial']).hex==m['toolSerial'] and c['toolUnitSHA']==m['toolSha'] and c['toolIssueSHA']==m['toolIssueSha'] and c['wearBefore']==m['wearBefore'] and c['partIssueSHA']==m['partIssueSha'],'changed exact earned tool wear or paid repair part')
  held=self.shared.outstanding(p.owner);need(held is not None and held[0]==p and held[1] in ('started','quarantined'),'no actual corrected shared FIELD_USE')
  with self.tx():
   need(self.shared.outstanding(p.owner)==held and self.db.execute('SELECT 1 FROM service WHERE owner=? OR partIssue=?',(p.owner,c['partIssueSHA'])).fetchone() is None,'duplicate or changed tool service part')
   self.db.execute('INSERT INTO service VALUES(?,?,?,?,?,?,?,?,?,?,?,?,?)',(p.owner,p.nonce,c['partIssueSHA'],e.receiptSha,e.nativeFileSha,canonical(p.body()),m['wearAfter'],custody_raw,custody_tag,summary_raw,summary_tag,h(custody_key),h(paid_key)))
  return e
 def durable_starter_service(self,p,receiptSha):
  from corrected_starter_service_journal import verify_native_custody
  row=self.db.execute('SELECT receipt,scope,raw,tag,summary,summaryTag,file,partIssue,wearAfter,custodyKeySha,paidKeySha FROM service WHERE owner=? AND nonce=?',(p.owner,p.nonce)).fetchone()
  try:
   need(row is not None and self.service_keys is not None and row[0]==receiptSha==p.intent and row[1]==canonical(p.body()) and (h(self.service_keys[0]),h(self.service_keys[1]))==row[9:11],'exact stored independent service key custody and scope')
   e=verify_native_custody(p,*row[2:6],*self.service_keys);m=e.marker;c=self.harvest.issue.custody(p.owner);head=self.harvest.custody_before(p.owner,m['tick']);part=self.part_credit(p.owner,m['partSha'],allow_consumed=True,before_tick=m['tick'])
   return e.receiptSha==receiptSha and e.nativeFileSha==row[6] and part==row[7]==m['partIssueSha'] and m['wearAfter']==row[8] and head.uses==m['wearBefore'] and c['toolSerial']==str(UUID(m['toolSerial'])) and c['toolIssueSHA']==m['toolIssueSha'] and c['toolUnitSHA']==m['toolSha']
  except (ValueError,TypeError,KeyError):return False
 def native_service_edge(self,owner):
  from corrected_starter_service_journal import verify_native_custody
  row=self.db.execute('SELECT scope,receipt,raw,tag,summary,summaryTag,file FROM service WHERE owner=?',(owner,)).fetchone()
  if row is None:return None
  d=json.loads(row[0]);d.pop('schema');p=Plan(**d)
  permit=self.shared.release_permit(p)
  if permit is None:return None
  need(self.service_keys is not None and self.durable_starter_service(p,row[1]),'exact durable first service source required')
  e=verify_native_custody(p,*row[2:6],*self.service_keys);m=e.marker
  released=json.loads(permit.payload);need(e.nativeFileSha==row[6] and type(released.get('tick')) is int and released['tick']>=m['tick'] and permit.payload==canonical(dict(plan=p.body(),phase='SETTLED',tick=released['tick'],receipt=e.receiptSha)),'exact shared first service release')
  prior=self.harvest.custody_before(owner,m['tick']);need(prior.uses==m['wearBefore'] and 0<=prior.uses<m['wearAfter']<=12,'exact first repaired native tool wear')
  after=replace(prior,uses=m['wearAfter']);service=(e.receiptSha,e.nativeFileSha,m['tick'],m['wearBefore'],m['wearAfter'],prior.revision)
  return service,prior,after
 def current_wear(self,owner):
  self.harvest.apply_first_service(owner)
  row=self.db.execute('SELECT scope,receipt,wearAfter FROM service WHERE owner=?',(owner,)).fetchone()
  if row is not None:
   d=json.loads(row[0]);d.pop('schema');p=Plan(**d)
   if self.shared.release_permit(p) is None:
    need(self.durable_starter_service(p,row[1]),'unverified native first repair service');return row[2]
  return self.harvest.custody(owner).uses
