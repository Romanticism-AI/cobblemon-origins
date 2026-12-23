"""OFF private corrected profession worker, real typed journal dispatch.
No native world reads, no main-thread SQLite, no forged save. Independently
signed native request/freeze/save evidence and exact common owner permits.
"""
from dataclasses import dataclass,asdict
from pathlib import Path
from hmac import digest,compare_digest
from hashlib import sha256
import os,stat,json,sqlite3,re
from corrected_owner_fence import Plan,Settlement,DOMAIN as FENCE,canonical,need,uid,sh
from corrected_starter_acquisition import Journal as IssueJournal,Issue,Cell,Wire as IssueWire,project as issue_project,intent as issue_intent,fields as issue_fields,verify as issue_verify
from corrected_workshop_transport import Lane as WorkshopLane
from corrected_frostiron_transport import Lane as CommercialLane
from corrected_starter_harvest import Journal as HarvestJournal,Hit,Node,Order,Continuation,RoutineContinuation,Wire as HarvestWire,fields as harvest_fields,verify as harvest_verify,HIT,WIRE,CONTINUATION,ROUTINE
import corrected_starter_parts as parts
import corrected_recurring_tool_repair as routine
import corrected_frostiron_brace as brace
import corrected_food_nodes as edible
import corrected_cook_paid as cook
import corrected_alchemy_paid as alchemy
import corrected_salve_use as salve
TRANSPORT='origins/corrected-profession-native-transport/1';LIVE='origins/corrected-profession-native-transport/2';ACK='origins/corrected-profession-worker-ack/1'
def h(raw):return sha256(raw).hexdigest()
def sign(domain,body,key):
 raw=canonical([domain,body]);return raw,digest(key,raw,'sha256')
def auth(raw,tag,key,domain):
 need(type(raw)is bytes and 0<len(raw)<=65536 and type(tag)is bytes and len(tag)==32 and compare_digest(tag,digest(key,raw,'sha256')),'exact independent native transport HMAC')
 x=json.loads(raw);need(type(x)is list and len(x)==2 and x[0]==domain and type(x[1])is dict and canonical(x)==raw,'wrong immutable native transport');return x[1]
def plan_doc(raw):
 d=json.loads(raw) if type(raw)is bytes else dict(raw);d.pop('schema');p=Plan(**d);need(p.valid(),'invalid exact shared operation');return p
def cells(raw):
 need(type(raw)is list and len(raw)==41,'exact native persisted inventory observation');a=tuple(None if c is None else Cell(**c) for c in raw)
 from corrected_starter_harvest import inventory_digest
 inventory_digest(a);return a
def permit_doc(v):
 need(v is not None,'exact shared permit missing');return dict(raw=v.payload.hex(),tag=v.tag.hex())
@dataclass(frozen=True)
class Dispatch:
 plan:Plan;order:object;kind:str
class SourceHost:
 """Native signed request, freeze and actual typed same-file proof are immutable.
 Never queries local player or network on worker; source gate rejects foreign frame.
 """
 def __init__(self,request,*,frozen=False,order=None,wire=None,file=None,tick=None,after=None):
  self.request=request;self.frozen=frozen;self.order=order;self.wire=wire;self.file=file;self.tick=tick;self.after=after
 def exact_corrected_native_origin_class_and_issue_court(self,q,source):return self.request['kind']=='TOOL_ISSUE' and self.request['source']==source and asdict(q)==self.request['request'] and self.request['gate']=='AUTHENTICATED_NATIVE_CLASS_COURT'
 def exact_no_native_issued_or_historical_starter(self,q):return self.request['kind']=='TOOL_ISSUE' and asdict(q)==self.request['request'] and self.request['noHistoricalTool'] is True
 def exact_starter_inventory(self,q):return self.after if self.after is not None else cells(self.request['cells'])
 def exact_starter_issue_frozen(self,t,p):return self.frozen and self.order==t and p.owner==t.request.owner and p.nonce==t.request.nonce
 def exact_starter_saved_tick(self,t):need(t==self.order,'foreign native issue receipt');return self.tick
 def exact_starter_native_wire(self,t):need(t==self.order,'foreign native issue receipt');return self.wire
 def exact_starter_issue_same_file(self,t,p,file):return self.frozen and t==self.order and file==self.file
 def exact_corrected_starter_native_hit(self,q,source):return self.request['kind']=='STARTER_HIT' and self.request['source']==source and asdict(q)==self.request['request'] and self.request['gate']=='AUTHENTICATED_NATIVE_DIRECT_STRIKE'
 def exact_starter_harvest_inventory(self,q):return self.after if self.after is not None else cells(self.request['cells'])
 def exact_starter_harvest_frozen(self,t,p):return self.frozen and self.order==t and p.owner==t.hit.owner and p.nonce==t.hit.event
 def exact_starter_harvest_saved_tick(self,t):need(t==self.order,'foreign native harvest receipt');return self.tick
 def exact_starter_harvest_native_wire(self,t):need(t==self.order,'foreign native harvest receipt');return self.wire
 def exact_starter_harvest_same_file(self,t,p,file):return self.frozen and t==self.order and file==self.file
 def exact_first_kit_inventory(self,q):return self.after if self.after is not None else cells(self.request['cells'])
 def exact_corrected_native_FIELD_and_kit_court(self,q,source):return self.request['kind']=='STARTER_REPAIR_CRAFT' and self.request['source']==source and self.request['gate']=='AUTHENTICATED_NATIVE_FIELD_COURT' and asdict(q)==self.request['request']
 def exact_first_kit_frozen(self,t,p):return self.frozen and t==self.order and p.nonce==t.request.nonce
 def exact_first_kit_saved_tick(self,t):need(t==self.order,'wrong native kit order');return self.tick
 def exact_first_kit_native_wire(self,t):need(t==self.order,'wrong native kit order');return self.wire
 def exact_first_kit_same_file(self,t,p,file):return self.frozen and t==self.order and file==self.file
 def exact_recurring_tool_inventory(self,q):return self.after if self.after is not None else cells(self.request['cells'])
 def exact_recurring_tool_gate(self,q,source):return self.request['kind'] in ('TOOL_REPAIR_CRAFT','TOOL_REPAIR_USE') and self.request['source']==source and self.request['gate']=='AUTHENTICATED_NATIVE_ROUTINE_COURT' and asdict(q)==self.request['request']
 def exact_recurring_tool_frozen(self,t,p):return self.frozen and t==self.order and p.nonce==t.request.nonce
 def exact_recurring_tool_saved_tick(self,t):need(t==self.order,'wrong native routine order');return self.tick
 def exact_recurring_tool_native_wire(self,t):need(t==self.order,'wrong native routine order');return self.wire
 def exact_recurring_tool_same_file(self,t,p,file):return self.frozen and t==self.order and file==self.file
 def exact_corrected_brace_inventory(self,q):return self.after if self.after is not None else cells(self.request['cells'])
 def exact_corrected_brace_gate(self,q,source):return self.request['kind']=='FROSTIRON_BRACE' and self.request['source']==source and self.request['gate']=='AUTHENTICATED_NATIVE_COMMERCIAL_COURT' and asdict(q)==self.request['request']
 def exact_corrected_brace_frozen(self,t,p):return self.frozen and t==self.order and p.nonce==t.request.nonce
 def exact_corrected_brace_saved_tick(self,t):need(t==self.order,'wrong native brace order');return self.tick
 def exact_corrected_brace_native_wire(self,t):need(t==self.order,'wrong native brace order');return self.wire
 def exact_corrected_brace_same_file(self,t,p,file):return self.frozen and t==self.order and file==self.file
 def exact_corrected_native_food_hit(self,q,site):return self.request['kind']=='FOOD_HIT' and self.request['source']==q.source and self.request['gate']=='AUTHENTICATED_NATIVE_EDIBLE_STRIKE' and asdict(q)==self.request['request'] and q.site==site.key
 def native_corrected_food_hit_wire(self,q):return edible.Wire(bytes.fromhex(self.request['observation']),bytes.fromhex(self.request['observationTag']))
 def native_corrected_food_inventory(self,*a):return self.after if self.after is not None else cells(self.request['cells']),self.request['selected']
 def exact_corrected_food_frozen(self,t,p):return self.frozen and self.order==t and p.owner==t.hit.owner and p.nonce==t.hit.event
 def native_corrected_food_saved_tick(self,t):need(t==self.order,'foreign native food receipt');return self.tick
 def native_corrected_food_wire(self,t):need(t==self.order,'foreign native food receipt');return self.wire
 def exact_corrected_food_same_file_frozen(self,t,p,file):return self.frozen and self.order==t and file==self.file
 def snapshot(self,owner):
  if self.request['kind']=='ALCHEMY':from stage33_alchemy_paid import Snapshot,progress
  else:from stage33_cook_paid import Snapshot,progress
  d=self.request['snapshot'];need(d['owner']==owner,'native Cook snapshot owner')
  return self.after if self.after is not None else Snapshot(d['owner'],d['world'],d['session'],d['revision'],d['last_nonce'],d['selected'],cells(d['cells']),progress(d['progress']))
 def corrected_fresh_cook_enrollment(self,owner,b,source):return self.request['kind']=='COOK' and self.request['source']==source and self.request['fresh'] is True and b==self.snapshot(owner)
 def exact_corrected_cook_gate(self,t,source):return self.request['kind']=='COOK' and self.request['source']==source and asdict(t.request)==self.request['request'] and canonical(asdict(t.gate))==canonical(self.request['gate'])
 def exact_corrected_cook_frozen(self,t,p):return self.frozen and self.order==t and p.owner==t.request.owner and p.nonce==t.request.nonce
 def native_corrected_cook_tick(self,t):need(t==self.order,'foreign native Cook receipt');return self.tick
 def native_corrected_cook_wire(self,t):need(t==self.order,'foreign native Cook receipt');return self.wire
 def exact_corrected_cook_same_file_frozen(self,t,p,file):return self.frozen and self.order==t and file==self.file
 def corrected_fresh_alchemy_enrollment(self,owner,b,source):return self.request['kind']=='ALCHEMY' and self.request['source']==source and self.request['fresh'] is True and b==self.snapshot(owner)
 def exact_corrected_alchemy_gate(self,t,source):return self.request['kind']=='ALCHEMY' and self.request['source']==source and asdict(t.request)==self.request['request'] and canonical(asdict(t.gate))==canonical(self.request['gate'])
 def exact_corrected_alchemy_frozen(self,t,p):return self.frozen and self.order==t and p.owner==t.request.owner and p.nonce==t.request.nonce
 def native_corrected_alchemy_tick(self,t):need(t==self.order,'foreign native Alchemy receipt');return self.tick
 def native_corrected_alchemy_wire(self,t):need(t==self.order,'foreign native Alchemy receipt');return self.wire
 def exact_corrected_alchemy_same_file_frozen(self,t,p,file):return self.frozen and self.order==t and file==self.file
 def salve_snapshot(self,owner):
  b=salve.snapshot(self.request['snapshot']);need(b.owner==owner,'exact native Salve snapshot owner');return self.after if self.after is not None else b
 def exact_fresh_salve_enrollment(self,owner,b,source):return self.request['kind']=='ALCHEMY_USE' and self.request['source']==source and self.request['fresh'] is True and b==self.salve_snapshot(owner)
 def exact_native_salve_gate(self,t,source):return self.request['kind']=='ALCHEMY_USE' and self.request['source']==source and asdict(t.request)==self.request['request'] and canonical(asdict(t.gate))==canonical(self.request['gate'])
 def exact_salve_frozen(self,t,p):return self.frozen and self.order==t and p.owner==t.request.owner and p.nonce==t.request.nonce
 def native_salve_tick(self,t):need(t==self.order,'foreign native Salve receipt');return self.tick
 def native_salve_wire(self,t):need(t==self.order,'foreign native Salve receipt');return self.wire
 def exact_salve_same_file(self,t,p,file):return self.frozen and self.order==t and file==self.file
class StarterAdapters:
 """Concrete starter native tool issue and all three distinct harvest receipts."""
 def __init__(self,issue,harvest,*,kit=None,recurring=None,brace_craft=None,food=None,cook_journal=None,alchemy_journal=None,salve_journal=None,workshop_lane=None,commercial_lane=None,lockbank_lane=None):
  need(type(issue)is IssueJournal and type(harvest)is HarvestJournal and harvest.issue is issue and harvest.shared is issue.shared,'exact concrete starter source journals')
  self.issue=issue;self.harvest=harvest;self.shared=issue.shared;self.kit=kit;self.recurring=recurring;self.brace=brace_craft;self.food=food;self.cook=cook_journal;self.alchemy=alchemy_journal;self.salve=salve_journal;need(workshop_lane is None or type(workshop_lane)is WorkshopLane and workshop_lane.shared is issue.shared,"exact corrected Workshop transport lane");self.workshop=workshop_lane;need(commercial_lane is None or type(commercial_lane)is CommercialLane and commercial_lane.shared is issue.shared,"exact commercial Frostiron transport lane");self.commercial=commercial_lane
  need(food is None or type(food)is edible.Journal and food.shared is self.shared,'exact independently paid regional edible source')
  need(cook_journal is None or type(cook_journal)is cook.CorrectedCookJournal and cook_journal.shared is self.shared and cook_journal.food_credit is not None and cook_journal.food_credit.food is food,'exact independently paid Cook input and edible credit source')
  need(alchemy_journal is None or type(alchemy_journal)is alchemy.CorrectedAlchemyJournal and alchemy_journal.shared is self.shared and recurring is not None and alchemy_journal.material_budget is recurring.material_budget and cook_journal is not None and alchemy_journal.food_credit is cook_journal.food_credit,'exact independently paid Alchemy edible and binder source')
  need(salve_journal is None or type(salve_journal)is salve.Journal and salve_journal.shared is self.shared and salve_journal.credit.craft is alchemy_journal,'exact independently produced Salve use source')
  need(kit is None or type(kit)is parts.Journal and kit.harvest is harvest,'exact initial paid repair source')
  need(recurring is None or type(recurring)is routine.Journal and recurring.parts is kit,'exact recurring paid repair source')
  need(brace_craft is None or type(brace_craft)is brace.Journal and recurring is not None and brace_craft.material is recurring.material_budget,'exact paid commercial Brace source')
  from corrected_lockbank_runtime_adapter import Adapter as LockbankAdapter
  need(lockbank_lane is None or type(lockbank_lane)is LockbankAdapter and lockbank_lane.shared is self.shared and recurring is not None and lockbank_lane.issuer.material is recurring.material_budget,'exact distinct corrected native Lockbank source')
  self.lockbank=lockbank_lane
 def _plan(self,q,lane,rev,sha):
  return Plan(self.shared.stage,self.shared.geometry,self.shared.packset,q.world,getattr(q,'deployment',self.shared.deployment),q.owner,q.session,q.event if lane in ('HARVEST','FOOD_HARVEST') else q.nonce,lane,rev,q.tick,q.tick+60,sha)
 def prepare(self,r,revision):
  host=SourceHost(r)
  if r['kind'] in ('LOCKBANK_GRADE_ISSUE','LOCKBANK_HIT'):
   need(self.lockbank is not None,'exact distinct native Lockbank source not wired');return self.lockbank.prepare(r,revision)
  if r['kind']=='TOOL_ISSUE':
   need(set(r)=={'kind','source','request','cells','gate','noHistoricalTool'},'exact native tool issue observation');q=Issue(**r['request']);t=issue_project(q,cells(r['cells']));p=self._plan(q,'TOOL_ISSUE',revision,issue_intent(self.issue.book,t));old=self.issue.db.execute('SELECT scope FROM issue WHERE nonce=?',(q.nonce,)).fetchone()
   if old is not None:
    exact=plan_doc(old[0]);need(exact==p and self.issue.row(p)[1]==t,'changed prior recovered native issue');return Dispatch(p,t,'TOOL_ISSUE')
   return Dispatch(p,self.issue.prepare(host,q,p),'TOOL_ISSUE')
  if r['kind']=='STARTER_HIT':
   need(set(r)=={'kind','source','request','cells','gate','observation','observationTag'},'exact native starter direct-hit frame');q=Hit(**r['request']);w=HarvestWire(bytes.fromhex(r['observation']),bytes.fromhex(r['observationTag']));old=self.harvest.db.execute('SELECT scope FROM orders WHERE nonce=?',(q.event,)).fetchone()
   if old is not None:
    p=plan_doc(old[0]);_,t=self.harvest.row(p);need(t.hit==q and t.inventoryBefore==cells(r['cells']) and p.revision==revision,'changed exact prior native HARVEST');return Dispatch(p,t,'HARVEST')
   seen=self.harvest.db.execute('SELECT doc,raw,tag FROM hits WHERE event=?',(q.event,)).fetchone()
   if seen is not None:need(seen==(canonical(asdict(q)),w.raw,w.tag),'changed retained partial native hit');return None
   t=self.harvest.preview(host,q,w)
   if type(t)is Node:self.harvest.observe(host,q,w);return None
   p=self._plan(q,'HARVEST',revision,h(canonical(asdict(t))));return Dispatch(p,self.harvest.observe(host,q,w,p),'HARVEST')
  if r['kind']=='FOOD_HIT':
   j=self.food;need(j is not None and set(r)=={'kind','source','request','cells','selected','gate','observation','observationTag'},'exact native edible direct-hit frame')
   q=edible.Hit(**r['request']);wire=host.native_corrected_food_hit_wire(q);edible.verify_hit(q,wire,j.hit_key)
   old=j.db.execute('SELECT scope FROM orders WHERE nonce=?',(q.event,)).fetchone()
   if old is not None:
    p=plan_doc(old[0]);_,t=j.row(p);need(t.hit==q and t.inventory_before==cells(r['cells']) and t.selected==r['selected'] and p.revision==revision,'changed exact retained edible request');return Dispatch(p,t,'FOOD_HARVEST')
   seen=j.db.execute('SELECT hit,raw,tag FROM events WHERE event=?',(q.event,)).fetchone()
   if seen is not None:need(seen==(canonical(asdict(q)),wire.raw,wire.tag),'changed retained partial edible hit');return None
   t=j.preview(host,q)
   if type(t)is edible.Node:j.observe(host,q);return None
   p=self._plan(q,'FOOD_HARVEST',revision,h(canonical(asdict(t))));return Dispatch(p,j.observe(host,q,p),'FOOD_HARVEST')
  if r['kind']=='COOK':
   from stage33_cook_paid import Request,Gate,project
   j=self.cook;need(j is not None and set(r)=={'kind','source','request','snapshot','gate','fresh'} and type(r['fresh'])is bool,'exact native regional Cook observation')
   q=Request(**r['request']);gd=dict(r['gate']);need(gd.pop('request')==asdict(q),'foreign native Cook gate request');g=Gate(q,**gd);t=project(j.book.cook,q,host.snapshot(q.owner),g)
   p=self._plan(q,'COOK',revision,cook.intent(j.book,t));old=j.db.execute('SELECT scope FROM orders WHERE nonce=?',(q.nonce,)).fetchone()
   if old is not None:need(plan_doc(old[0])==p and j.row(p)[1]==t,'changed retained exact Cook request');return Dispatch(p,t,'COOK')
   if j.current(q.owner) is None:j.enroll(host,q.owner)
   return Dispatch(p,j.prepare(host,q,p,g),'COOK')
  if r['kind']=='ALCHEMY':
   from stage33_alchemy_paid import Request,Gate,project
   j=self.alchemy;need(j is not None and set(r)=={'kind','source','request','snapshot','gate','fresh'} and type(r['fresh'])is bool,'exact native regional Alchemy observation')
   q=Request(**r['request']);gd=dict(r['gate']);need(gd.pop('request')==asdict(q),'foreign native Alchemy gate request');g=Gate(q,**gd);t=project(j.book.alchemy,q,host.snapshot(q.owner),g)
   p=self._plan(q,'ALCHEMY',revision,alchemy.intent(j.book,t));old=j.db.execute('SELECT scope FROM orders WHERE nonce=?',(q.nonce,)).fetchone()
   if old is not None:need(plan_doc(old[0])==p and j.row(p)[1]==t,'changed retained exact Alchemy request');return Dispatch(p,t,'ALCHEMY')
   if j.current(q.owner) is None:j.enroll(host,q.owner)
   return Dispatch(p,j.prepare(host,q,p,g),'ALCHEMY')
  if r['kind']=='ALCHEMY_USE':
   j=self.salve;need(j is not None and set(r)=={'kind','source','request','snapshot','gate','fresh'} and type(r['fresh'])is bool,'exact native corrected Salve observation')
   q=salve.Request(**r['request']);gd=dict(r['gate']);need(gd.pop('request')==asdict(q),'foreign native Salve gate request');g=salve.Gate(q,**gd);t=salve.project(j.book,q,host.salve_snapshot(q.owner),g)
   p=self._plan(q,'ALCHEMY_USE',revision,salve.intent(j.book,t));old=j.db.execute('SELECT scope FROM orders WHERE nonce=?',(q.nonce,)).fetchone()
   if old is not None:need(plan_doc(old[0])==p and j.row(p)[1]==t,'changed retained exact Salve request');return Dispatch(p,t,'ALCHEMY_USE')
   if j.current(q.owner) is None:j.enroll(host,q.owner)
   return Dispatch(p,j.prepare(host,q,p,g),'ALCHEMY_USE')
  kind=r['kind']
  if kind in ('FROSTIRON_SAMPLE','FROSTIRON_COMMERCIAL'):
   need(self.commercial is not None,'actual corrected commercial source unavailable');v=self.commercial.prepare(r,revision);return None if v is None else Dispatch(v[0],v[1],v[0].lane)
  if kind=='WORKSHOP':
   need(self.workshop is not None,'actual corrected Workshop source unavailable');p,t=self.workshop.prepare(r,revision);return Dispatch(p,t,kind)
  need(set(r)=={'kind','source','request','cells','gate'},'exact native repair/craft preflight frame')
  if kind=='STARTER_REPAIR_CRAFT':
   j=self.kit;need(j is not None,'exact first kit adapter not attached');q=parts.Request(**r['request']);t=parts.project(q,j.harvest.custody(q.owner),cells(r['cells']));p=self._plan(q,kind,revision,h(canonical(dict(source=parts.source(j.harvest),order=asdict(t)))));old=j.db.execute('SELECT scope FROM kit WHERE nonce=?',(q.nonce,)).fetchone()
   if old is not None:need(plan_doc(old[0])==p and j.row(p)[1]==t,'changed first kit request');return Dispatch(p,t,kind)
   return Dispatch(p,j.prepare(host,q,p),kind)
  if kind in ('TOOL_REPAIR_CRAFT','TOOL_REPAIR_USE'):
   j=self.recurring;need(j is not None,'exact routine adapter unavailable');q=routine.Request(**r['request']);t,_=j.preview(host,q);p=self._plan(q,kind,revision,routine.intent(j.source,t));old=j.db.execute('SELECT plan FROM recurring_tool_orders WHERE nonce=?',(q.nonce,)).fetchone()
   if old is not None:need(plan_doc(old[0])==p and j.row(p)[1]==t,'changed routine request');return Dispatch(p,t,kind)
   return Dispatch(p,j.prepare(host,q,p),kind)
  if kind=='FROSTIRON_BRACE':
   j=self.brace;need(j is not None,'exact commercial Brace adapter unavailable');q=brace.Request(**r['request']);t=j.preview(host,q);p=self._plan(q,kind,revision,brace.intent(j.source,t));old=j.db.execute('SELECT plan FROM brace_orders WHERE nonce=?',(q.nonce,)).fetchone()
   if old is not None:need(plan_doc(old[0])==p and j.row(p)[1]==t,'changed Brace request');return Dispatch(p,t,kind)
   return Dispatch(p,j.prepare(host,q,p),kind)
  raise ValueError('unsupported native profession request')
 def cancel_expired(self,p):
  if self.lockbank is not None and self.lockbank.owns(p,include_expired=True):return self.lockbank.cancel_expired(p)
  j=self.journal(p);permit=self.shared.release_permit(p)
  need(permit is not None and permit.payload==canonical(dict(plan=p.body(),phase='EXPIRED',tick=p.expires)),'exact independently verified unstarted expiry')
  # Archive immutable local intent and release only the unstarted reservation.
  if p.lane in ('FROSTIRON_TOOL','FROSTIRON_HARVEST','FROSTIRON_FORGE'):
   from corrected_frostiron_paid import Node
   j=self.commercial.j;row,t=j.row(p)
   with j.tx():
    j.db.execute('CREATE TABLE IF NOT EXISTS worker_expired(nonce PRIMARY KEY,plan,document,permit,tag)')
    need(row[0]=='PREPARED','unstarted exact commercial only');j.db.execute('INSERT INTO worker_expired VALUES(?,?,?,?,?)',(p.nonce,canonical(p.body()),canonical(asdict(t)),permit.payload,permit.tag))
    if p.lane=='FROSTIRON_HARVEST':need(j.node()==t.beforeNode,'changed exact commercial node');j.db.execute('UPDATE meta SET node=?',(canonical(asdict(Node(t.beforeNode.due))),))
    j.db.execute("DELETE FROM orders WHERE nonce=? AND phase='PREPARED'",(p.nonce,))
   return
  if p.lane=='WORKSHOP':
   j=self.workshop.j;row,t=self.workshop.row(p)
   with j.tx():
    j.db.execute('CREATE TABLE IF NOT EXISTS worker_expired(nonce PRIMARY KEY,plan,document,permit,tag)')
    need(row[0]=='PREPARED','unstarted exact Workshop only');j.db.execute('INSERT INTO worker_expired VALUES(?,?,?,?,?)',(p.nonce,canonical(p.body()),canonical(asdict(t)),permit.payload,permit.tag));j.db.execute("DELETE FROM orders WHERE nonce=? AND phase='PREPARED'",(p.nonce,))
   return
  table={'TOOL_ISSUE':'issue','HARVEST':'orders','STARTER_REPAIR_CRAFT':'kit','TOOL_REPAIR_CRAFT':'recurring_tool_orders','TOOL_REPAIR_USE':'recurring_tool_orders','FROSTIRON_BRACE':'brace_orders','FOOD_HARVEST':'orders','COOK':'orders','ALCHEMY':'orders','ALCHEMY_USE':'orders'}[p.lane]
  tx=j.harvest.tx if p.lane in ('TOOL_REPAIR_CRAFT','TOOL_REPAIR_USE') else j.commercial.tx if p.lane=='FROSTIRON_BRACE' else j.tx
  with tx():
   j.db.execute('CREATE TABLE IF NOT EXISTS worker_expired(nonce PRIMARY KEY,plan,document,permit,tag)')
   old=j.db.execute('SELECT plan,permit,tag FROM worker_expired WHERE nonce=?',(p.nonce,)).fetchone()
   if old is not None:need(old==(canonical(p.body()),permit.payload,permit.tag),'changed archived exact expiry');return
   row,t=j.row(p);need(row[0]=='PREPARED','unstarted local source only')
   j.db.execute('INSERT INTO worker_expired VALUES(?,?,?,?,?)',(p.nonce,canonical(p.body()),canonical(asdict(t)),permit.payload,permit.tag))
   if p.lane=='HARVEST':
    from corrected_starter_harvest import Node
    need(j.node(t.site.key)==t.node,'changed actual node while expiring pending third hit');j.db.execute('UPDATE nodes SET head=? WHERE site=?',(canonical(asdict(Node(t.node.due))),t.site.key))
   if p.lane=='FOOD_HARVEST':
    need(j.node(t.site.key)==t.before,'changed actual edible bed while expiring pending order');j.db.execute('UPDATE nodes SET head=? WHERE site=?',(canonical(asdict(edible.Node(t.before.due))),t.site.key))
   j.db.execute(f"DELETE FROM {table} WHERE nonce=? AND phase='PREPARED'",(p.nonce,))
 def journal(self,p):
  if self.lockbank is not None and self.lockbank.owns(p):
   old=self.issue.db.execute('SELECT 1 FROM issue WHERE nonce=?',(p.nonce,)).fetchone() if p.lane=='TOOL_ISSUE' else self.harvest.db.execute('SELECT 1 FROM orders WHERE nonce=?',(p.nonce,)).fetchone()
   need(old is None,'separate native Lockbank source cannot alias starter paid plan')
   return self.lockbank.journal(p)
  j={'TOOL_ISSUE':self.issue,'HARVEST':self.harvest,'STARTER_REPAIR_CRAFT':self.kit,'TOOL_REPAIR_CRAFT':self.recurring,'TOOL_REPAIR_USE':self.recurring,'FROSTIRON_BRACE':self.brace,'FOOD_HARVEST':self.food,'COOK':self.cook,'ALCHEMY':self.alchemy,'ALCHEMY_USE':self.salve,'WORKSHOP':self.workshop,**{k:self.commercial for k in ('FROSTIRON_TOOL','FROSTIRON_HARVEST','FROSTIRON_FORGE')}}.get(p.lane);need(j is not None,'foreign or unavailable native starter lane');return j
 def row(self,p):return self.journal(p).row(p)
 def start(self,p,r):
  if self.lockbank is not None and self.lockbank.owns(p):return self.lockbank.start(p,r)
  if p.lane=='WORKSHOP':return self.workshop.start(p,r)
  if p.lane in ('FROSTIRON_TOOL','FROSTIRON_HARVEST','FROSTIRON_FORGE'):return self.commercial.start(p,r)
  j=self.journal(p);row,t=j.row(p)
  if row[0] in ('STARTED','COMMITTED','RELEASED'):return t
  return j.start(SourceHost(r,frozen=True,order=t),p)
 def marker(self,p,t,tick):
  if self.lockbank is not None and self.lockbank.owns(p):return self.lockbank.marker(p,t,tick)
  if p.lane=='TOOL_ISSUE':return issue_fields(self.issue.book,t,p,tick)
  if p.lane=='HARVEST':return harvest_fields(self.harvest.book,t,p,tick)
  if p.lane=='STARTER_REPAIR_CRAFT':return parts.fields(self.harvest,t,p,tick)
  if p.lane in ('TOOL_REPAIR_CRAFT','TOOL_REPAIR_USE'):return routine.fields(self.recurring.source,t,p,tick)
  if p.lane=='FROSTIRON_BRACE':return brace.fields(self.brace.source,t,p,tick)
  if p.lane=='FOOD_HARVEST':return edible.fields(t,p,tick)
  if p.lane=='COOK':return cook.fields(self.cook.book,t,p,tick)
  if p.lane=='ALCHEMY':return alchemy.fields(self.alchemy.book,t,p,tick)
  if p.lane=='ALCHEMY_USE':return salve.fields(self.salve.book,t,p,tick)
  if p.lane=='WORKSHOP':return self.workshop.marker(p,t,tick)
  if p.lane in ('FROSTIRON_TOOL','FROSTIRON_HARVEST','FROSTIRON_FORGE'):return self.commercial.marker(p,t,tick)
  raise ValueError('foreign native receipt')
 def receipt_key(self,p):
  if self.lockbank is not None and self.lockbank.owns(p):return self.lockbank.receipt_key(p)
  if p.lane in ('FROSTIRON_TOOL','FROSTIRON_HARVEST','FROSTIRON_FORGE'):return None if self.commercial is None else self.commercial.key
  return {'TOOL_ISSUE':self.issue.key,'HARVEST':self.harvest.native_key,'STARTER_REPAIR_CRAFT':None if self.kit is None else self.kit.key,'TOOL_REPAIR_CRAFT':None if self.recurring is None else self.recurring.craft_key,'TOOL_REPAIR_USE':None if self.recurring is None else self.recurring.repair_key,'FROSTIRON_BRACE':None if self.brace is None else self.brace.key,'FOOD_HARVEST':None if self.food is None else self.food.key,'COOK':None if self.cook is None else self.cook.key,'ALCHEMY':None if self.alchemy is None else self.alchemy.key,'ALCHEMY_USE':None if self.salve is None else self.salve.key,'WORKSHOP':None if self.workshop is None else self.workshop.key}[p.lane]
 def recover(self,p,r,raw,tag):
  if self.lockbank is not None and self.lockbank.owns(p):return self.lockbank.recover(p,r,raw,tag)
  if p.lane=='WORKSHOP':return self.workshop.recover(p,r,raw,tag)
  if p.lane in ('FROSTIRON_TOOL','FROSTIRON_HARVEST','FROSTIRON_FORGE'):return self.commercial.recover(p,r,raw,tag)
  j=self.journal(p);row,t=j.row(p)
  d=json.loads(raw);tick=d['tick'];file=d['nativeFileSha']
  if p.lane=='TOOL_ISSUE':
   wire=IssueWire(raw,tag);v=issue_verify(j.book,t,p,tick,wire,j.key);after=t.after
  elif p.lane=='HARVEST':
   wire=HarvestWire(raw,tag);v=harvest_verify(j.book,t,p,tick,wire,j.native_key);after=t.inventoryAfter
  elif p.lane=='STARTER_REPAIR_CRAFT':
   wire=parts.Wire(raw,tag);v=parts.verify(j.harvest,t,p,tick,wire,j.key);after=t.inventoryAfter
  elif p.lane=='FOOD_HARVEST':
   wire=edible.Wire(raw,tag);v=edible.verify(t,p,tick,wire,j.key);after=t.inventory_after
  elif p.lane=='COOK':
   wire=cook.Wire(raw,tag);v=cook.verify(j.book,t,p,tick,wire,j.key);after=t.after
  elif p.lane=='ALCHEMY':
   wire=alchemy.Wire(raw,tag);v=alchemy.verify(j.book,t,p,tick,wire,j.key);after=t.after
  elif p.lane=='ALCHEMY_USE':
   wire=salve.Wire(raw,tag);v=salve.verify(j.book,t,p,tick,wire,j.key);after=t.after
  else:
   wire=HarvestWire(raw,tag);v=j.verify(p,t,tick,wire);after=t.inventoryAfter
  returned=j.recover(SourceHost(r,frozen=True,order=t,wire=wire,file=file,tick=tick,after=after),p)
  need(returned==v,'changed exact durable native receipt');return returned
 def durable(self,p):return self.journal(p).durable(p)
 def release(self,p):
  if self.lockbank is not None and self.lockbank.owns(p):return self.lockbank.release(p)
  if p.lane in ('FROSTIRON_TOOL','FROSTIRON_HARVEST','FROSTIRON_FORGE'):return self.commercial.release(p)
  if p.lane=='HARVEST':return self.harvest.release(p)
  if p.lane=='FOOD_HARVEST':return self.food.release(p)
  return self.journal(p).durable(p)
class LiveOwnerEvidence:
 """Concrete worker owner-journal host. A live frame must be authenticated
 directly from the actual native transport; no detached V1 or caller boolean
 can authorize a V2 reserve/start/expiry. Durable lane verification reopens
 the exact typed same-file receipt, not a worker-generated return value."""
 def __init__(self,scope,boot,request_key):
  need(type(scope)is dict and set(scope)=={'stage','geometry','packset','world','deployment'} and uid(boot) and boot not in (scope['world'],scope['deployment']) and type(request_key)is bytes and len(request_key)==32 and any(request_key),'exact boot scoped profession owner source')
  self.scope=dict(scope);self.boot=boot;self.key=request_key;self._context=None;self.adapters=None
 def bind(self,adapters):
  from corrected_owner_runtime_mux import CorrectedOwnerRuntimeMux
  need(type(adapters)is StarterAdapters and self.adapters is None and self.scope==dict(stage=adapters.shared.stage,geometry=adapters.shared.geometry,packset=adapters.shared.packset,world=adapters.shared.world,deployment=adapters.shared.deployment),'exact profession owner source bind')
  host=adapters.shared.host
  need(host is self or type(host)is CorrectedOwnerRuntimeMux and host.bind_profession(self,adapters),'exact single common profession host')
  self.adapters=adapters
 def begin(self,raw,tag,now):
  v=auth(raw,tag,self.key,LIVE)
  need(self._context is None and set(v)=={'scope','phase','owner','nonce','request','plan','proof','proofTag','boot','observed'} and v['scope']==self.scope and v['boot']==self.boot and type(v['observed']) is int and type(now)is int and 0<=v['observed']<=now,'exact current native boot frame')
  if v['phase']!='SAVED':need(now-v['observed']<=12,'native phase observation stale')
  self._context=(v,now);return v
 def end(self):self._context=None
 def _exact(self,p,phase,now):
  if self._context is None:return False
  v,clock=self._context
  if phase!=v['phase'] or now!=clock or (p.owner,p.nonce)!=(v['owner'],v['nonce']) or any(getattr(p,k)!=x for k,x in self.scope.items()):return False
  if phase=='REQUEST':
   r=v['request'];q=r['request'];lane={'STARTER_HIT':'HARVEST','FOOD_HIT':'FOOD_HARVEST','LOCKBANK_HIT':'HARVEST','LOCKBANK_GRADE_ISSUE':'TOOL_ISSUE'}.get(r['kind'],r['kind'])
   if lane=='FROSTIRON_COMMERCIAL':
    from corrected_frostiron_paid import LANES
    lane=LANES[q['action']]
   return p.session==q['session'] and p.observed==q['tick']==v['observed'] and p.lane==lane and p.observed<=now<=p.expires
  return v['plan']==p.body() and (phase=='EXPIRE' and p.expires<v['observed']<=now or phase!='EXPIRE' and p.observed<=v['observed']<=p.expires)
 def current_authenticated(self,p,now):return self._exact(p,'REQUEST',now) or self._exact(p,'RESERVED_FROZEN',now)
 def exclusive_native_freeze(self,p,now):return self._exact(p,'RESERVED_FROZEN',now)
 def no_native_dispatch(self,p):return self._context is not None and self._exact(p,'EXPIRE',self._context[1])
 def independently_durable_lane_commit(self,s):
  try:return self.adapters is not None and self._context is not None and self._exact(s.plan,'SAVED',self._context[1]) and self.adapters.durable(s.plan)==s
  except (ValueError,TypeError,KeyError,AttributeError):return False
class Worker:
 def __init__(self,path,adapters,shared,request_key,ack_key,*,explicit=False,create=False,live_evidence=None):
  need(explicit is True and type(adapters)is StarterAdapters and adapters.shared is shared and all(type(k)is bytes and len(k)==32 and any(k) for k in (request_key,ack_key)) and len({request_key,ack_key,adapters.issue.key,adapters.harvest.hit_key,adapters.harvest.native_key,*shared.keys.values(),shared._coordinator})==len(shared.keys)+6,'exact explicit native worker and separate keys')
  extra=tuple(k for k in (None if adapters.kit is None else adapters.kit.key,None if adapters.recurring is None else adapters.recurring.craft_key,None if adapters.recurring is None else adapters.recurring.repair_key,None if adapters.brace is None else adapters.brace.key,None if adapters.food is None else adapters.food.key,None if adapters.food is None else adapters.food.hit_key,None if adapters.cook is None else adapters.cook.key,None if adapters.alchemy is None else adapters.alchemy.key,None if adapters.salve is None else adapters.salve.key,None if adapters.workshop is None else adapters.workshop.key,None if adapters.commercial is None else adapters.commercial.key,None if adapters.commercial is None else adapters.commercial.obs,None if adapters.commercial is None else adapters.commercial.qual) if k is not None);extra+=() if adapters.lockbank is None else adapters.lockbank.keys();need(len(set(extra)|{request_key,ack_key,adapters.issue.key,adapters.harvest.hit_key,adapters.harvest.native_key,*shared.keys.values(),shared._coordinator})==len(shared.keys)+6+len(extra),'actual native transport keys cannot alias attached paid source');self.adapters=adapters;self.shared=shared;self.request_key=request_key;self.ack_key=ack_key;p=Path(path).absolute();need(not p.is_symlink(),'private worker journal path')
  if create:fd=os.open(p,os.O_CREAT|os.O_EXCL|os.O_WRONLY,0o600);os.close(fd)
  need(p.is_file() and p.stat().st_nlink==1 and p.stat().st_mode&0o077==0,'private worker journal');self.db=sqlite3.connect(p.as_uri()+'?mode=rw',uri=True,isolation_level=None,timeout=5);self.db.execute('PRAGMA synchronous=EXTRA')
  self.scope=dict(stage=shared.stage,geometry=shared.geometry,packset=shared.packset,world=shared.world,deployment=shared.deployment)
  from corrected_owner_runtime_mux import CorrectedOwnerRuntimeMux
  need(live_evidence is None or type(live_evidence)is LiveOwnerEvidence and (shared.host is live_evidence or type(shared.host)is CorrectedOwnerRuntimeMux and shared.host.has_source(live_evidence)) and live_evidence.key==request_key and live_evidence.adapters is adapters,'exact actual worker owner evidence')
  self.live=live_evidence
  if create:
   self.db.execute('CREATE TABLE meta(scope,keyPin,ackPin)');self.db.execute('INSERT INTO meta VALUES(?,?,?)',(canonical(self.scope),h(request_key),h(ack_key)))
   self.db.execute('CREATE TABLE transport(serial PRIMARY KEY,kind,owner,nonce,raw,tag,response,responseTag)')
   self.db.execute('CREATE TABLE pending(nonce PRIMARY KEY,owner,plan,request,phase,due)')
   if self.live is not None:self.db.execute('CREATE TABLE live_boot(schema TEXT NOT NULL,boot TEXT NOT NULL)');self.db.execute('INSERT INTO live_boot VALUES(?,?)',(LIVE,self.live.boot))
   fd=os.open(p.parent,os.O_DIRECTORY);os.fsync(fd);os.close(fd)
  need(self.db.execute('SELECT * FROM meta').fetchall()==[(canonical(self.scope),h(request_key),h(ack_key))],'foreign worker journal')
  live_table=self.db.execute("SELECT 1 FROM sqlite_master WHERE type='table' AND name='live_boot'").fetchone()
  need((self.live is None and live_table is None) or (self.live is not None and live_table is not None and self.db.execute('SELECT * FROM live_boot').fetchall()==[(LIVE,self.live.boot)]),'no detached/foreign boot worker journal reuse')
 def close(self):self.db.close()
 def _tag(self,p):return digest(self.shared.keys[p.lane],FENCE+b'PLAN\0'+canonical(p.body()),'sha256')
 def _head(self,owner):
  r=self.shared.db.execute('SELECT revision FROM owner_head WHERE owner=?',(owner,)).fetchone();return 1 if r is None else r[0]+1
 def _pending(self,p):
  r=self.db.execute('SELECT plan,request,phase,due FROM pending WHERE nonce=? AND owner=?',(p.nonce,p.owner)).fetchone();need(r is not None and r[0]==canonical(p.body()),'exact native retained worker plan');return r
 def ingest(self,raw,tag,now):
  if self.live is None:return self._ingest(raw,tag,now,auth(raw,tag,self.request_key,TRANSPORT))
  v=self.live.begin(raw,tag,now)
  try:return self._ingest(raw,tag,now,{k:x for k,x in v.items() if k not in ('boot','observed')})
  finally:self.live.end()
 def _ingest(self,raw,tag,now,v):
  need(set(v)=={'scope','phase','owner','nonce','request','plan','proof','proofTag'} and v['scope']==self.scope and uid(v['owner']) and uid(v['nonce']) and type(now)is int,'exact corrected native worker frame')
  serial=h(raw);old=self.db.execute('SELECT raw,tag,response,responseTag FROM transport WHERE serial=?',(serial,)).fetchone()
  if old is not None:need(old[:2]==(raw,tag),'changed exact native transport replay');return old[2:]
  phase=v['phase'];p=None;response=None;state=None
  if phase=='REQUEST':
   need(v['plan'] is None and v['proof'] is None and v['proofTag'] is None and type(v['request'])is dict,'exact native preflight request');r=v['request'];q=r['request'];need(r['kind']!='ALCHEMY_USE' or type(q.get('due'))is int and now+2<q['due'],'fixed native Salve due already expired');need(q['owner']==v['owner'] and q.get('nonce',q.get('event'))==v['nonce'] and q['tick']<=now<=q['tick']+60,'exact current native request identity and time')
   retained=self.db.execute('SELECT plan,request,phase,due FROM pending WHERE nonce=?',(v['nonce'],)).fetchone()
   if retained is None:
    need(self.shared.outstanding(v['owner']) is None,'another actual native owner write held')
    d=self.adapters.prepare(r,self._head(v['owner']))
    if d is None:state='OBSERVED'
    else:
     p=d.plan;self.db.execute('INSERT INTO pending VALUES(?,?,?,?,?,NULL)',(p.nonce,p.owner,canonical(p.body()),canonical(r),'PREPARED'))
   else:
    p=plan_doc(retained[0]);need(retained[1]==canonical(r),'foreign repeated actual native request')
   if p is not None:
    held=self.shared.outstanding(p.owner)
    if held is None:permit=self.shared.reserve(p,self._tag(p),now)
    else:need(held[:2]==(p,'reserved'),'native request already started');permit=self.shared.recovery_permit(p)
    self.db.execute("UPDATE pending SET phase='RESERVED' WHERE nonce=?",(p.nonce,));response=permit_doc(permit);state='RESERVED'
  else:
   need(v['request'] is None and type(v['plan'])is dict,'exact native retained plan frame');p=plan_doc(v['plan']);need((p.owner,p.nonce)==(v['owner'],v['nonce']),'foreign native plan');retained=self._pending(p);r=json.loads(retained[1])
   if phase=='RESERVED_FROZEN':
    need(v['proof'] is None and v['proofTag'] is None and retained[2] in ('RESERVED','STARTING'),'exact native reserved freeze ACK');held=self.shared.outstanding(p.owner);need(held is not None and held[0]==p and held[1] in ('reserved','started') and now<=p.expires,'actual native reservation missing')
    if held[1]=='reserved':permit=self.shared.start(p,self._tag(p),now)
    else:permit=self.shared.recovery_permit(p)
    self.db.execute("UPDATE pending SET phase='STARTING' WHERE nonce=?",(p.nonce,));response=permit_doc(permit);state='STARTED'
   elif phase=='STARTED_FROZEN':
    need(v['proof'] is None and v['proofTag'] is None and retained[2] in ('STARTING','DISPATCH'),'exact actual native STARTED ACK');held=self.shared.outstanding(p.owner);need(held is not None and held[:2]==(p,'started') and now<=p.expires,'actual native STARTED missing');t=self.adapters.start(p,r);due=retained[3] if retained[3] is not None else t.request.due if p.lane=='ALCHEMY_USE' else now+(10 if self.live is not None else 6);need(now<due<=min(p.expires,p.observed+40),'exact future native dispatch window expired');marker=self.adapters.marker(p,t,due);self.db.execute("UPDATE pending SET phase='DISPATCH',due=? WHERE nonce=?",(due,p.nonce));response=dict(kind=p.lane,order=asdict(t),marker=marker,due=due);state='DISPATCH'
   elif phase=='EXPIRE':
    need(v['proof'] is None and v['proofTag'] is None and retained[2] in ('RESERVED','EXPIRED') and now>p.expires,'actual unstarted exact native lease expiry only')
    if self.shared._row(p)[1]!='expired':need(self.shared.expire(p,now),'actual no native dispatch not proved')
    self.adapters.cancel_expired(p);self.db.execute("UPDATE pending SET phase='EXPIRED' WHERE nonce=?",(p.nonce,));response=permit_doc(self.shared.release_permit(p));state='EXPIRED'
   elif phase=='SAVED':
    need(retained[2] in ('DISPATCH','SETTLED') and type(v['proof'])is str and type(v['proofTag'])is str,'exact actual worker-received native save');proof=bytes.fromhex(v['proof']);sig=bytes.fromhex(v['proofTag']);need(json.loads(proof)['tick']==retained[3],'actual native save tick differs from exact worker dispatch due');settlement=self.adapters.recover(p,r,proof,sig);seal=digest(self.shared.keys[p.lane],FENCE+b'SETTLE\0'+canonical(settlement.body()),'sha256');self.shared.settle(settlement,seal);self.adapters.release(p)
    if self.live is not None and p.lane=='TOOL_ISSUE' and (self.adapters.lockbank is None or not self.adapters.lockbank.owns(p)):
     # Exact released issue becomes initial paid harvest head. Replay
     # observes existing custody, never enrolls a second tool.
     if self.adapters.harvest.head(p.owner) is None:self.adapters.harvest.enroll(p.owner)
     else:self.adapters.harvest.custody(p.owner)
    response=permit_doc(self.shared.release_permit(p));self.db.execute("UPDATE pending SET phase='SETTLED' WHERE nonce=?",(p.nonce,));state='SETTLED'
   else:raise ValueError('unknown native profession worker phase')
  ack,ack_tag=sign(ACK,dict(scope=self.scope,serial=serial,owner=v['owner'],nonce=v['nonce'],phase=state,plan=None if p is None else p.body(),payload=response,observed=now),self.ack_key)
  self.db.execute('INSERT INTO transport VALUES(?,?,?,?,?,?,?,?)',(serial,phase,v['owner'],v['nonce'],raw,tag,ack,ack_tag));return ack,ack_tag

class Spool:
 """Private immutable local native-worker receipt/ACK handoff. Off-thread only."""
 def __init__(self,root,worker):
  need(type(root)is type(Path()) and root.is_absolute() and root.resolve(strict=True)==root and type(worker)is Worker,'exact private spool');a=root.stat();need(stat.S_ISDIR(a.st_mode) and stat.S_IMODE(a.st_mode)==0o700 and a.st_uid==os.geteuid(),'private owner spool');self.root=root;self.pin=(a.st_dev,a.st_ino);self.worker=worker;self.cursor=None
 def exact(self):
  a=self.root.stat();need(self.root.resolve(strict=True)==self.root and (a.st_dev,a.st_ino)==self.pin and stat.S_IMODE(a.st_mode)==0o700 and a.st_uid==os.geteuid(),'actual spool changed')
 def _read(self,name):
  self.exact();p=self.root/name;a=p.lstat();need(stat.S_ISREG(a.st_mode) and stat.S_IMODE(a.st_mode)==0o600 and a.st_nlink==1 and a.st_uid==os.geteuid() and 0<a.st_size<=200000,'private immutable native frame')
  fd=os.open(p,os.O_RDONLY|os.O_NOFOLLOW)
  try:
   b=os.fstat(fd);need((a.st_ino,a.st_dev,a.st_size,a.st_mtime_ns)==(b.st_ino,b.st_dev,b.st_size,b.st_mtime_ns),'native frame identity changed');raw=os.read(fd,a.st_size+1);need(len(raw)==a.st_size and os.fstat(fd).st_mtime_ns==a.st_mtime_ns,'native frame changed')
  finally:os.close(fd)
  return raw
 def _write(self,name,raw):
  self.exact();p=self.root/name
  if p.exists():need(self._read(name)==raw,'immutable native ACK changed');return
  tmp=self.root/('.'+name+'.tmp');fd=os.open(tmp,os.O_CREAT|os.O_EXCL|os.O_WRONLY|os.O_NOFOLLOW,0o600)
  try:
   with os.fdopen(fd,'wb') as f:f.write(raw);f.flush();os.fsync(f.fileno())
   os.link(tmp,p);os.unlink(tmp);dfd=os.open(self.root,os.O_DIRECTORY)
   try:os.fsync(dfd)
   finally:os.close(dfd)
  finally:
   if tmp.exists():tmp.unlink()
 def drain(self,now,limit=16):
  self.exact();need(type(limit)is int and 1<=limit<=64,'bounded native worker drain');out=[]
  paths=sorted(p for p in self.root.glob('*.receipt') if not (self.root/(p.stem+'.ack')).exists());need(len(paths)<=4096,'bounded native pending spool')
  if self.cursor is not None:paths=[p for p in paths if p.name>self.cursor]+[p for p in paths if p.name<=self.cursor]
  for p in paths[:limit]:
   self.cursor=p.name
   if not re.fullmatch('[0-9a-f]{64}\\.receipt',p.name):continue
   try:
    envelope=self._read(p.name);d=json.loads(envelope);need(type(d)is dict and set(d)=={'raw','tag'} and canonical(d)==envelope,'exact private native transport frame');raw=bytes.fromhex(d['raw']);tag=bytes.fromhex(d['tag']);need(h(raw)==p.stem,'native receipt filename differs')
    ack,seal=self.worker.ingest(raw,tag,now);self._write(p.stem+'.ack',canonical(dict(raw=ack.hex(),tag=seal.hex())));out.append((p.stem,'accepted'))
   except (OSError,ValueError,KeyError,TypeError) as error:out.append((p.stem,'held',str(error)))
  return tuple(out)
