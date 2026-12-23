"""Corrected recurring tool repair economics, no repeated origin/character XP.
Actual native repair kit/part receipt and exact one offhand debit required.
"""
from dataclasses import dataclass,asdict,replace
from corrected_starter_parts import Journal as Parts,KIT,KIT_SOURCE,part_digest
from corrected_starter_harvest import Head,Cell,commodity,inventory_digest,canonical,h,need,sh,uid,stable,Plan,Settlement,Wire,signed,head_doc
from corrected_workshop_paid import Journal as Workshop
from pathlib import Path
import json
CRAFT='origins/corrected-routine-tool-kit/1/native'
REPAIR='origins/corrected-routine-tool-repair/1/native'
@dataclass(frozen=True)
class Request:
 owner:str;world:str;deployment:str;session:str;nonce:str;tick:int;selected:int;kind:str;partSha:str;partIssue:str;grade:int;residual:bool
@dataclass(frozen=True)
class Order:
 request:Request;before:Head;after:Head;inventoryBefore:tuple;inventoryAfter:tuple;slot:int;debits:tuple;sourceProof:str
def project(q,head,cells,proof,budget=None):
 need(type(q)is Request and all(uid(x) for x in (q.owner,q.world,q.deployment,q.session,q.nonce)) and len({q.owner,q.world,q.deployment,q.session,q.nonce})==5 and type(q.tick)is int and 0<=q.tick<2**63-80 and type(q.selected)is int and 0<=q.selected<=8 and q.kind in ('craft','repair') and type(q.residual)is bool and type(q.grade)is int and sh(q.partSha) and sh(q.partIssue) and sh(proof) and type(head)is Head and head.owner==q.owner and head.revision>=4,'exact recurring paid tool profile')
 inventory_digest(cells);need(cells[q.selected]==Cell(head.toolSha,1,None,None) and sum(c.count for c in cells if c is not None and c.digest==head.toolSha)==1,'exact unique owned current tool')
 a=list(cells);debits=[]
 if q.kind=='craft':
  need(head.realm==1 and q.partSha==KIT and q.partIssue==proof and q.grade==0 and not q.residual and head.uses<=3 and type(budget)is int and budget>=2,'exact repeatable two-Timber kit source and worn axe')
  free=[i for i,c in enumerate(cells[:36]) if c is None];need(free,'preexisting complete output space');slot=free[0];left=2
  for grade in (1,2,3):
   for i,c in enumerate(a[:36]):
    if left and c is not None and (c.digest,c.key,c.grade)==(commodity('frostpine_timber',grade),'frostpine_timber',grade):
     n=min(left,c.count);left-=n;debits.append((i,grade,n));a[i]=None if n==c.count else replace(c,count=c.count-n)
  need(left==0,'actual two physical Timber');a[slot]=Cell(KIT,1,None,None);after=head
 else:
  slot=40;part=cells[slot];need(part is not None and part.digest==q.partSha and head.uses<=3,'exact worn tool and paid offhand part')
  if head.realm==1:need(q.partSha==KIT and q.grade==0 and not q.residual and part.count==1 and part.key is None and part.grade is None,'exact repeat Stillwing kit');gain=9
  elif head.realm==2:
   need(1<=q.grade<=3 and q.partSha==part_digest('stormfern_wrap',q.grade) and (part.key,part.grade)==('stormfern_wrap',q.grade) and not q.residual,'exact Stormfern Wrap grade');gain=6+2*q.grade
  else:
   need(1<=q.grade<=3 and q.partSha==part_digest('cistern_fitting',q.grade) and (part.key,part.grade)==('cistern_fitting',q.grade),'exact Cistern Fitting grade')
   if q.residual:need(q.grade>=2 and 1<=head.uses<=2,'exact residual fitting eligibility');gain=12-head.uses
   else:gain=10 if q.grade==1 else 12
  need(head.uses<=12-gain,'repair would overfill; no part spent')
  a[slot]=None if part.count==1 else replace(part,count=part.count-1);debits=[(40,q.grade,1)];after=replace(head,uses=head.uses+gain)
 return Order(q,head,after,cells,tuple(a),slot,tuple(debits),proof)
def intent(source,t):return h(canonical(dict(source=source,order=asdict(t))))
def fields(source,t,p,tick):
 q=t.request;need(p.valid() and (p.owner,p.world,p.deployment,p.session,p.nonce,p.observed,p.lane,p.intent)==(q.owner,q.world,q.deployment,q.session,q.nonce,q.tick,'TOOL_REPAIR_CRAFT' if q.kind=='craft' else 'TOOL_REPAIR_USE',intent(source,t)) and type(tick)is int and q.tick<=tick<=min(q.tick+40,p.expires),'exact recurring owner-lane')
 return dict(schema=CRAFT if q.kind=='craft' else REPAIR,source=source,plan=p.body(),realm=t.before.realm,serial=t.before.serial,toolSha=t.before.toolSha,issueSha=t.before.issueSha,harvestRevision=t.before.revision,priorHarvest=t.before.prior,wearBefore=t.before.uses,wearAfter=t.after.uses,xp=t.before.xp,earnedStock=t.before.stock,kind=q.kind,grade=q.grade,residual=q.residual,partSha=q.partSha,partIssue=q.partIssue,sourceProof=t.sourceProof,selected=q.selected,slot=t.slot,debits=t.debits,inventoryBefore=inventory_digest(t.inventoryBefore),inventoryAfter=inventory_digest(t.inventoryAfter),tick=tick)
def decode(raw):
 d=json.loads(raw);return Order(Request(**d['request']),head_doc(d['before']),head_doc(d['after']),tuple(None if c is None else Cell(**c) for c in d['inventoryBefore']),tuple(None if c is None else Cell(**c) for c in d['inventoryAfter']),d['slot'],tuple(tuple(x) for x in d['debits']),d['sourceProof'])
class Journal:
 def __init__(self,parts,craft_key,repair_key,*,lockbank=None,alchemy=None):
  need(type(parts)is Parts and type(parts.workshop)is Workshop and all(type(k)is bytes and len(k)==32 and any(k) for k in (craft_key,repair_key)) and len({craft_key,repair_key,parts.key,parts.harvest.hit_key,parts.harvest.native_key,parts.harvest.issue.key,*parts.shared.keys.values(),parts.shared._coordinator})==len(parts.shared.keys)+7,'exact independent recurring native craft/repair keys')
  self.parts=parts;self.harvest=parts.harvest;self.shared=parts.shared;self.db=self.harvest.db;self.craft_key=craft_key;self.repair_key=repair_key
  need(self.harvest.book.sources.pins.get('ORIGINS-Canonical-Repair-Kit-OFF.zip')==KIT_SOURCE,'exact repeatable canonical basic kit provider')
  self.source=h(canonical(dict(schema='origins/corrected-recurring-tool-repair/1',harvest=self.harvest.book.identity,provider=KIT_SOURCE,workshop=self.parts.workshop.book.workshop,characterXp=0,professionXp=0)))
  with self.harvest.tx():
   self.db.execute('CREATE TABLE IF NOT EXISTS recurring_tool_meta(source PRIMARY KEY,world,deployment)')
   row=self.db.execute('SELECT * FROM recurring_tool_meta').fetchall()
   if not row:self.db.execute('INSERT INTO recurring_tool_meta VALUES(?,?,?)',(self.source,self.shared.world,self.shared.deployment))
   else:need(row==[(self.source,self.shared.world,self.shared.deployment)],'foreign routine repair source')
   self.db.execute('CREATE TABLE IF NOT EXISTS recurring_tool_orders(nonce PRIMARY KEY,owner,kind,phase,plan,orderRaw,budget,started,saved,raw,tag,file UNIQUE,receipt UNIQUE,partIssue)')
   self.db.execute("CREATE UNIQUE INDEX IF NOT EXISTS recurring_pending ON recurring_tool_orders(owner) WHERE phase!='COMMITTED'")
   self.db.execute("CREATE UNIQUE INDEX IF NOT EXISTS recurring_part_use ON recurring_tool_orders(partIssue) WHERE kind='repair'")
  self.harvest.attach_recurring(self)
  from corrected_starter_material_budget import MaterialBudget
  self.material_budget=MaterialBudget(self.harvest,self.parts,self,self.parts.workshop,lockbank)
  self.parts.workshop.attach_material_budget(self.material_budget)
  if alchemy is not None:self.material_budget.attach_alchemy(alchemy)
 def _rows(self,owner,kind):
  return self.db.execute("SELECT plan FROM recurring_tool_orders WHERE owner=? AND kind=? AND phase='COMMITTED' ORDER BY saved",(owner,kind)).fetchall()
 def _scope(self,raw):
  d=json.loads(raw);d.pop('schema');p=Plan(**d);need(p.valid() and canonical(p.body())==raw,'exact recurring prior plan');return p
 def kit_budget(self,owner,head):
  row=self.parts.db.execute("SELECT scope FROM kit WHERE owner=? AND phase='COMMITTED'",(owner,)).fetchone();need(row is not None,'actual initial earned kit')
  d=json.loads(row[0]);d.pop('schema');p=Plan(**d);_,old=self.parts.row(p);v=self.parts.durable(p);permit=self.shared.release_permit(p);need(permit is not None and permit.payload==canonical(dict(plan=p.body(),phase='SETTLED',tick=v.settled_tick,receipt=v.receipt)),'initial kit not settled')
  spent=sum(n for _,_,n in old.debits)
  for raw, in self._rows(owner,'craft'):
   p=self._scope(raw);r,t=self.row(p);v=self.durable(p);permit=self.shared.release_permit(p);need(permit is not None and permit.payload==canonical(dict(plan=p.body(),phase='SETTLED',tick=v.settled_tick,receipt=v.receipt)),'earlier routine kit unsettled');spent+=sum(n for _,_,n in t.debits)
  # Exact independently paid gear recipe frame consumption. Basic kits consume
  # any Timber grade, so aggregate count is sufficient even on mixed-grade frames.
  w=self.parts.workshop
  if self.shared.db.execute("SELECT 1 FROM owner_operation WHERE owner=? AND lane='GEAR_CRAFT' AND state='settled'",(owner,)).fetchone():
   need(w is not None and w.basic_bridge is not None,'exact paid basic gear source unavailable');bridge=w.basic_bridge;bridge.calculate(owner)
   j=bridge.journal
   for nonce, in self.shared.db.execute("SELECT nonce FROM owner_operation WHERE owner=? AND lane='GEAR_CRAFT' AND state='settled'",(owner,)):
    r=j.settled_receipt(nonce);need(r is not None,'exact gear receipt');recipe=bridge.recipes[r.plan.body['craft']['item']]
    if recipe['frame']=='frostpine_timber':spent+=recipe['frameCount']
  if self.material_budget.brace is not None:spent+=len(self.material_budget.brace.released(owner))
  if self.material_budget.alchemy is not None:
   for raw, in self.material_budget.alchemy.db.execute("SELECT scope FROM orders WHERE owner=? AND phase='COMMITTED'",(owner,)):
    p=self._scope(raw);_,t=self.material_budget.alchemy.row(p)
    if self.shared.release_permit(p) is not None:spent+=sum(n for i,n in t.debits if t.before.cells[i].key=='frostpine_timber')
  if self.material_budget.signature is not None:
   from corrected_signature_material_edges import released
   spent+=sum(n for _,_,deb in released(self.material_budget.signature,self.shared,owner) for k,_,n in deb if k=='frostpine_timber')
  budget=sum(head.stock)-spent;need(budget>=0,'unearned or already spent Timber');return budget
 def part_source(self,owner,q):
  used=self.parts.db.execute('SELECT partIssue FROM service WHERE owner=?',(owner,)).fetchone();need(used is not None and used[0]!=q.partIssue,'first service part already consumed')
  if q.grade==0:
   for raw, in self._rows(owner,'craft'):
    p=self._scope(raw);r,t=self.row(p);v=self.durable(p)
    if v.receipt==q.partIssue:
     permit=self.shared.release_permit(p);need(permit is not None and permit.payload==canonical(dict(plan=p.body(),phase='SETTLED',tick=v.settled_tick,receipt=v.receipt)) and t.request.partSha==q.partSha and t.request.tick<=q.tick,'actual released routine kit');return v.receipt
   raise ValueError('exact earned repeatable kit not found')
  w=self.parts.workshop;need(type(w)is Workshop,'exact corrected Workshop part receipt source')
  for raw, in w.db.execute("SELECT scope FROM orders WHERE owner=? AND phase='COMMITTED'",(owner,)):
   d=json.loads(raw);d.pop('schema');p=Plan(**d);v=w.durable(p)
   if v.receipt!=q.partIssue:continue
   _,t,_,_=w._row(p);expected='stormfern_wrap' if q.partSha==part_digest('stormfern_wrap',q.grade) else 'cistern_fitting'
   need(t.recipe.key==expected and t.recipe.grade==q.grade and t.after.cells[t.output_slot].native_unit_sha==q.partSha and t.request.tick<=q.tick and self.shared.release_permit(p) is not None and self.shared.release_permit(p).payload==canonical(dict(plan=p.body(),phase='SETTLED',tick=v.settled_tick,receipt=v.receipt)),'exact paid Workshop repair output')
   # Independently settled same-grade output credits versus all typed paid
   # part usage. A missing mixed-grade gear debit holds, never guesses.
   produced=0
   for other, in w.db.execute("SELECT scope FROM orders WHERE owner=? AND phase='COMMITTED'",(owner,)):
    d2=json.loads(other);d2.pop('schema');p2=Plan(**d2);_,t2,_,_=w._row(p2)
    if t2.recipe.key==expected and t2.recipe.grade==q.grade:
     v2=w.durable(p2);release=self.shared.release_permit(p2)
     if release is not None:
      need(release.payload==canonical(dict(plan=p2.body(),phase='SETTLED',tick=v2.settled_tick,receipt=v2.receipt)),'wrong paid part release');produced+=1
   spent=0
   for raw2, in self._rows(owner,'repair'):
    p2=self._scope(raw2);_,t2=self.row(p2);self.durable(p2)
    if t2.request.partSha==q.partSha and t2.request.grade==q.grade:
     need(t2.request.partIssue!=q.partIssue,'part receipt already spent');spent+=1
   initial=self.parts.db.execute('SELECT raw FROM service WHERE owner=?',(owner,)).fetchone()
   if initial is not None:
    m=json.loads(initial[0])[1]['marker']
    if m['partSha']==q.partSha and m['grade']==q.grade:spent+=1
   gear_rows=self.shared.db.execute("SELECT nonce FROM owner_operation WHERE owner=? AND lane='GEAR_CRAFT' AND state='settled'",(owner,)).fetchall()
   if gear_rows:
    need(w.basic_bridge is not None,'exact paid gear part source missing');bridge=w.basic_bridge;bridge.calculate(owner)
    for nonce, in gear_rows:
     g=bridge.journal.settled_receipt(nonce);need(g is not None,'exact gear receipt');recipe=bridge.recipes[g.plan.body['craft']['item']]
     if recipe['frame']==expected:
      debit=bridge.journal.settled_frame_debit(nonce);need(debit is not None and debit['frame']==expected,'actual mixed-grade frame debits missing')
      spent+=debit['q'+str(q.grade)]
   need(produced>spent,'all independently paid exact-grade repair part credits already consumed')
   return v.receipt
  raise ValueError('independently earned exact repair part not found')
 def preview(self,host,q):
  need(self.parts.native_service_edge(q.owner) is not None,'first service must have actually settled')
  self.harvest.apply_first_service(q.owner);head=self.harvest.custody(q.owner);cells=stable(host.exact_recurring_tool_inventory,q)
  budget=self.kit_budget(q.owner,head) if q.kind=='craft' else None
  proof=h(canonical(dict(source=self.source,owner=q.owner,harvest=head.revision,budget=budget))) if q.kind=='craft' else self.part_source(q.owner,q)
  t=project(q,head,cells,proof,budget);earned,_=self.material_budget.ledger(q.owner)
  if q.kind=='craft':
   from collections import Counter
   spent=Counter()
   for _,grade,n in t.debits:spent['frostpine_timber',grade]+=n
   need(all(earned.get(k,0)>=n for k,n in spent.items()),'routine kit exact grade credits spent or unearned')
  elif q.grade!=0:
   need(earned.get(('stormfern_wrap' if head.realm==2 else 'cistern_fitting',q.grade),0)>=1,'exact paid grade repair part credit exhausted')
  return t,budget
 def kit_source_proof(self,owner):
  self.harvest.apply_first_service(owner);head=self.harvest.custody(owner);budget=self.kit_budget(owner,head)
  return h(canonical(dict(source=self.source,owner=owner,harvest=head.revision,budget=budget)))
 def prepare(self,host,q,p):
  t,budget=self.preview(host,q);fields(self.source,t,p,q.tick)
  need((p.stage,p.geometry,p.packset)==(self.shared.stage,self.shared.geometry,self.shared.packset) and self.shared.outstanding(q.owner) is None and stable(host.exact_recurring_tool_gate,q,self.source) is True,'actual corrected routine station/source')
  with self.harvest.tx():self.db.execute("INSERT INTO recurring_tool_orders VALUES(?,?,?,'PREPARED',?,?,?,NULL,NULL,NULL,NULL,NULL,NULL,?)",(q.nonce,q.owner,q.kind,canonical(p.body()),canonical(asdict(t)),budget,q.partIssue))
  return t
 def row(self,p):
  self.shared._scope(p);r=self.db.execute('SELECT phase,plan,orderRaw,budget,started,saved,raw,tag,file,receipt FROM recurring_tool_orders WHERE nonce=?',(p.nonce,)).fetchone();need(r is not None and r[1]==canonical(p.body()),'exact routine order');t=decode(r[2]);need(canonical(asdict(t))==r[2] and t==project(t.request,t.before,t.inventoryBefore,t.sourceProof,r[3]),'changed immutable recurring order');fields(self.source,t,p,t.request.tick);return r,t
 def start(self,host,p):
  r,t=self.row(p);held=self.shared.outstanding(p.owner)
  need(r[0]=='PREPARED' and held is not None and held[:2]==(p,'started') and self.harvest.custody(p.owner)==t.before and stable(host.exact_recurring_tool_inventory,t.request)==t.inventoryBefore and stable(host.exact_recurring_tool_gate,t.request,self.source) is True and stable(host.exact_recurring_tool_frozen,t,p) is True,'exact actual recurring native STARTED')
  earned,_=self.material_budget.ledger(p.owner)
  if t.request.kind=='repair':
   need(self.part_source(p.owner,t.request)==t.sourceProof,'actual part source changed')
   if t.request.grade:need(earned.get(('stormfern_wrap' if t.before.realm==2 else 'cistern_fitting',t.request.grade),0)>=1,'paid exact repair grade changed')
  else:
   from collections import Counter
   spent=Counter()
   for _,grade,n in t.debits:spent['frostpine_timber',grade]+=n
   need(all(earned.get(k,0)>=n for k,n in spent.items()),'routine kit exact grade credits changed')
  with self.harvest.tx():need(self.row(p)==(r,t),'changed routine order');self.db.execute("UPDATE recurring_tool_orders SET phase='STARTED',started=? WHERE nonce=?",(held[2],p.nonce))
  return t
 def verify(self,p,t,tick,w):
  d=json.loads(w.raw);file=d.get('nativeFileSha');need(sh(file),'actual native tool receipt file');m=fields(self.source,t,p,tick);m['nativeFileSha']=file;domain=CRAFT if t.request.kind=='craft' else REPAIR;signed(domain,m,w,self.craft_key if t.request.kind=='craft' else self.repair_key);return Settlement(p,h(w.raw),file,tick)
 def durable(self,p):
  r,t=self.row(p);need(r[0]=='COMMITTED' and r[4]<=r[5]<=r[4]+40,'native routine receipt absent');s=self.verify(p,t,r[5],Wire(r[6],r[7]));need((s.native_file,s.receipt)==r[8:10],'changed durable routine receipt');return s
 def recover(self,host,p):
  r,t=self.row(p)
  if r[0]=='COMMITTED':return self.durable(p)
  held=self.shared.outstanding(p.owner);need(r[0]=='STARTED' and held is not None and held[0]==p and held[1] in ('started','quarantined') and held[2]==r[4],'actual recurring native dispatch required')
  tick=stable(host.exact_recurring_tool_saved_tick,t);need(type(tick)is int and r[4]<=tick<=r[4]+40,'exact native save tick');s=self.verify(p,t,tick,stable(host.exact_recurring_tool_native_wire,t))
  need(stable(host.exact_recurring_tool_inventory,t.request)==t.inventoryAfter and stable(host.exact_recurring_tool_same_file,t,p,s.native_file) is True,'actual native paid part debit and same-file repair')
  w=stable(host.exact_recurring_tool_native_wire,t);need(self.verify(p,t,tick,w)==s,'native proof changed')
  with self.harvest.tx():need(self.row(p)==(r,t) and self.harvest.head(p.owner)==t.before and self.shared.outstanding(p.owner)==held,'changed actual recurring wear/source');self.db.execute("UPDATE recurring_tool_orders SET phase='COMMITTED',saved=?,raw=?,tag=?,file=?,receipt=? WHERE nonce=?",(tick,w.raw,w.tag,s.native_file,s.receipt,p.nonce))
  return s
 def released_edges(self,owner):
  out=[]
  for raw, in self._rows(owner,'repair'):
   p=self._scope(raw);r,t=self.row(p);v=self.durable(p);permit=self.shared.release_permit(p)
   if permit is None:continue
   need(permit.payload==canonical(dict(plan=p.body(),phase='SETTLED',tick=v.settled_tick,receipt=v.receipt)),'exact routine repair release')
   out.append(((h(canonical(fields(self.source,t,p,v.settled_tick))),v.native_file,v.settled_tick,t.before.uses,t.after.uses,t.before.revision,'ROUTINE'),t.before,t.after))
  return tuple(out)
