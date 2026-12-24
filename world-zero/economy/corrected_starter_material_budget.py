"""Read-only exact graded starter crafting budget; never a native grant.
Derive paid source and every consuming order by shared settled revision.
Uncovered providers/commodities remain unsupported, never guessed.
"""
from collections import Counter
from corrected_owner_fence import Plan,canonical,need
from corrected_starter_harvest import Journal as Harvest,MATS,h
from corrected_starter_parts import Journal as Parts
from corrected_recurring_tool_repair import Journal as Routine
from corrected_workshop_paid import Journal as Workshop
import json
PROTECTED=frozenset((*MATS.values(),'stormfern_wrap','blackglass_rivet','cistern_fitting','reedlock_poultice','frostiron_brace'))
def exact_plan(raw):
 d=json.loads(raw);d.pop('schema');p=Plan(**d);need(p.valid() and canonical(p.body())==raw,'immutable material source plan');return p
class MaterialBudget:
 def __init__(self,harvest,parts,routine,workshop,lockbank=None):
  need(type(harvest)is Harvest and type(parts)is Parts and type(routine)is Routine and type(workshop)is Workshop and parts.harvest is harvest and routine.parts is parts and parts.workshop is workshop and workshop.shared is harvest.shared,'one exact corrected material source')
  if lockbank is not None:
   from corrected_lockbank_paid import Journal
   need(type(lockbank)is Journal and lockbank.shared is harvest.shared,'exact distinct Lockbank source')
  self.h=harvest;self.p=parts;self.r=routine;self.w=workshop;self.l=lockbank;self.shared=harvest.shared;self.brace=None;self.alchemy=None;self.signature=None;self.lockbank_issuer=None;self.lockbank_grade_issuer=None
 def attach_signature(self,signature):
  from corrected_signature_material_edges import attach
  self.signature=attach(signature,self.shared)
 def attach_alchemy(self,alchemy):
  from corrected_alchemy_paid import CorrectedAlchemyJournal
  need(type(alchemy)is CorrectedAlchemyJournal and alchemy.shared is self.shared,'exact corrected paid Alchemy input source');self.alchemy=alchemy;alchemy.attach_material_budget(self)
 def attach_brace(self,brace):
  from corrected_frostiron_brace import Journal
  need(type(brace)is Journal and brace.material is self and brace.shared is self.shared,'exact corrected Frostiron Brace material source');self.brace=brace
 def attach_lockbank_issuer(self,issuer):
  from corrected_lockbank_issuer import Journal
  need(type(issuer)is Journal and issuer.material is self and issuer.shared is self.shared and (self.lockbank_issuer is None or self.lockbank_issuer is issuer),'separate exact paid Lockbank issuer budget')
  self.lockbank_issuer=issuer
 def attach_lockbank_grade_issuer(self,issuer):
  from corrected_lockbank_grade_issuer import Journal
  need(type(issuer)is Journal and issuer.material is self and issuer.shared is self.shared and issuer.quotes.issuer is self.lockbank_issuer and (self.lockbank_grade_issuer is None or self.lockbank_grade_issuer is issuer),'separate actual v2 grade-choice paid issuer budget')
  self.lockbank_grade_issuer=issuer
 def ledger(self,owner,*,before_revision=None):
  with self.h.verified_edge_read(owner):return self._ledger(owner,before_revision=before_revision)
 def _ledger(self,owner,*,before_revision=None):
  need(before_revision is None or type(before_revision)is int and before_revision>0,'exact optional historical material revision')
  def outer():return self.shared.db.execute("SELECT nonce,lane,revision FROM owner_operation WHERE owner=? AND state='settled' ORDER BY revision",(owner,)).fetchall()
  before=outer();source={};stock=Counter();trace=[];prefix_stock=Counter();prefix_trace=[]
  def put(p,v,deltas):
   release=self.shared.release_permit(p);need(p.owner==owner and release is not None and release.payload==canonical(dict(plan=p.body(),phase='SETTLED',tick=v.settled_tick,receipt=v.receipt)) and p.nonce not in source,'exact shared paid source')
   source[p.nonce]=(p.revision,p.lane,v.receipt,tuple(deltas))
  for raw, in self.h.db.execute("SELECT scope FROM orders WHERE owner=? AND phase IN ('COMMITTED','RELEASED')",(owner,)):
   p=exact_plan(raw);_,t=self.h.row(p)
   if self.shared.release_permit(p) is not None:put(p,self.h.durable(p),[(MATS[t.site.realm],t.grade,1)])
  if self.l is not None:
   for raw, in self.l.db.execute("SELECT scope FROM orders WHERE owner=? AND phase IN ('COMMITTED','RELEASED')",(owner,)):
    p=exact_plan(raw)
    if self.shared.release_permit(p) is not None:put(p,self.l.durable(p),[])
  for raw, in self.p.db.execute("SELECT scope FROM kit WHERE owner=? AND phase='COMMITTED'",(owner,)):
   p=exact_plan(raw);_,t=self.p.row(p)
   if self.shared.release_permit(p) is not None:put(p,self.p.durable(p),[('frostpine_timber',g,-n) for _,g,n in t.debits])
  # Never count a first service or routine repair as a material source.
  for raw,receipt,wire in self.p.db.execute('SELECT scope,receipt,raw FROM service WHERE owner=?',(owner,)):
   p=exact_plan(raw);release=self.shared.release_permit(p)
   if release is None:continue
   need(self.p.durable_starter_service(p,receipt),'exact independently settled first service')
   d=json.loads(release.payload);m=json.loads(wire)[1]['marker'];key={1:None,2:'stormfern_wrap',3:'cistern_fitting'}[m['realm']]
   need(release.payload==canonical(dict(plan=p.body(),phase='SETTLED',tick=d['tick'],receipt=receipt)),'exact first service common receipt')
   source[p.nonce]=(p.revision,p.lane,receipt,() if key is None else ((key,m['grade'],-1),))
  for raw, in self.r.db.execute("SELECT plan FROM recurring_tool_orders WHERE owner=? AND phase='COMMITTED'",(owner,)):
   p=exact_plan(raw);_,t=self.r.row(p)
   if self.shared.release_permit(p) is None:continue
   if t.request.kind=='craft':delta=[('frostpine_timber',g,-n) for _,g,n in t.debits]
   else:delta=[] if t.before.realm==1 else [('stormfern_wrap' if t.before.realm==2 else 'cistern_fitting',t.request.grade,-1)]
   put(p,self.r.durable(p),delta)
  for raw, in self.w.db.execute("SELECT scope FROM orders WHERE owner=? AND phase='COMMITTED'",(owner,)):
   p=exact_plan(raw);_,t,_,_=self.w._row(p)
   if self.shared.release_permit(p) is None:continue
   delta=[(k,g,-n) for _,k,g,n in t.debits if k in PROTECTED]
   if t.recipe.key in PROTECTED:delta.append((t.recipe.key,t.recipe.grade,1))
   put(p,self.w.durable(p),delta)
  if self.alchemy is not None:
   for raw, in self.alchemy.db.execute("SELECT scope FROM orders WHERE owner=? AND phase='COMMITTED'",(owner,)):
    p=exact_plan(raw);_,t=self.alchemy.row(p)
    if self.shared.release_permit(p) is not None:
     delta=[(t.before.cells[i].key,t.before.cells[i].grade,-n) for i,n in t.debits if t.before.cells[i].key in PROTECTED]
     put(p,self.alchemy.durable(p),delta)
  if self.brace is not None:
   for p,t,v in self.brace.released(owner):put(p,v,[('frostpine_timber',t.request.grade,-1),('frostiron_brace',t.request.grade,1)])
  if self.signature is not None:
   from corrected_signature_material_edges import released
   for p,receipt,debits in released(self.signature,self.shared,owner):
    need(p.nonce not in source,'duplicate exact signature receipt')
    source[p.nonce]=(p.revision,p.lane,receipt,tuple((key,g,-n) for key,g,n in debits if key in PROTECTED))
  gear=[(n,rev) for n,lane,rev in before if lane=='GEAR_CRAFT']
  if gear:
   bridge=self.w.basic_bridge;need(bridge is not None,'exact gear source required');bridge.calculate(owner)
   for nonce,rev in gear:
    rec=bridge.journal.settled_receipt(nonce);d=bridge.journal.settled_frame_debit(nonce)
    need(rec is not None and d is not None and rec.plan.owner_plan.revision==rev,'exact actual mixed-grade gear frame source required')
    delta=tuple((d['frame'],g,-d['q'+str(g)]) for g in (1,2,3) if d['frame'] in PROTECTED and d['q'+str(g)])
    source[nonce]=(rev,'GEAR_CRAFT',rec.receipt_sha,delta)
  issuer_nonces=set()
  if self.lockbank_issuer is not None:
   for p,t,v in self.lockbank_issuer.released(owner):
    need(p.lane=='TOOL_ISSUE' and p.nonce not in source,'exact separate paid Lockbank issuer, not free starter tool')
    put(p,v,[(k,g,-n) for _,k,g,n in t.debits]);issuer_nonces.add(p.nonce)
  if self.lockbank_grade_issuer is not None:
   for p,t,v in self.lockbank_grade_issuer.released(owner):
    need(p.lane=='TOOL_ISSUE' and p.nonce not in source and not issuer_nonces,'one old or new independently paid pick, no dual payment')
    put(p,v,[(k,g,-n) for _,k,g,n in t.quote.debits]);issuer_nonces.add(p.nonce)
  watched={'HARVEST' ,'STARTER_REPAIR_CRAFT','FIELD_USE','TOOL_REPAIR_CRAFT','TOOL_REPAIR_USE','WORKSHOP','GEAR_CRAFT','FROSTIRON_BRACE','ALCHEMY','SIGNATURE_CRAFT'}
  for nonce,lane,rev in before:
   if lane not in watched and nonce not in issuer_nonces:continue
   need(nonce in source and source[nonce][:2]==(rev,lane),'missing exact graded paid source')
   _,_,receipt,deltas=source[nonce]
   for key,g,n in deltas:
    need(key in PROTECTED and g in (1,2,3) and type(n)is int and n!=0,'exact protected grade delta')
    stock[key,g]+=n;need(stock[key,g]>=0,'graded credits spent before earning')
    if before_revision is None or rev<before_revision:prefix_stock[key,g]+=n
   trace.append((nonce,rev,receipt,deltas))
   if before_revision is None or rev<before_revision:prefix_trace.append((nonce,rev,receipt,deltas))
  need(before==outer() and set(source)=={n for n,lane,_ in before if lane in watched or n in issuer_nonces},'graded source changed during replay')
  return dict(prefix_stock),h(canonical(dict(scope=self.shared.packset,owner=owner,world=self.shared.world,deployment=self.shared.deployment,trace=prefix_trace)))
 def available(self,owner,key,grade):
  need(key in PROTECTED and type(grade)is int and grade in (1,2,3),'unsupported protected commodity')
  return self.ledger(owner)[0].get((key,grade),0)
 def exact_frame(self,owner,key,q1,q2,q3):
  need(key in PROTECTED and all(type(v)is int and v>=0 for v in (q1,q2,q3)) and q1+q2+q3>0,'exact protected frame grade counts')
  stock,evidence=self.ledger(owner);need(all(stock.get((key,g),0)>=n for g,n in enumerate((q1,q2,q3),1)),'insufficient independently earned grade credit')
  return h(canonical(dict(evidence=evidence,frame=key,counts=(q1,q2,q3))))
 def workshop_input(self,owner,order):
  stock,evidence=self.ledger(owner);amount=Counter()
  for _,key,g,n in order.debits:
   need(key in PROTECTED,'independent commercial/nonstarter custody required');amount[key,g]+=n
  need(all(stock.get(k,0)>=v for k,v in amount.items()),'insufficient earned exact grade Workshop stock')
  return h(canonical(dict(evidence=evidence,order=order.request.nonce,recipe=order.recipe.key,debits=order.debits)))
