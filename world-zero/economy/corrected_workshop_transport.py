"""Concrete post-PAID Stormfern Wrap/Blackglass Rivet worker lane.
The signed native V2 request supplies actual classed court and persistent
inventory/progress. Independent typed material budget supplies exact earned
grades; no unearned native stack, historical tool or test credit is accepted.
"""
from dataclasses import dataclass,asdict,replace
from corrected_owner_fence import Plan,canonical,need,sh
import corrected_workshop_paid as paid
import workshop_native_cas as w
from field_gather_wear import material_digest
SUPPORTED=frozenset(('stormfern_wrap','blackglass_rivet','cistern_fitting'))
@dataclass(frozen=True)
class Order:
 projection:w.Plan;eligibility:w.Eligibility;gate:paid.Gate
class Host:
 def __init__(self,lane,r,*,order=None,scope=None,wire=None,tick=None,file=None):
  self.lane=lane;self.r=r;self.order=order;self.scope=scope;self.wire=wire;self.tick=tick;self.file=file
 def snapshot(self,owner):
  if self.file is not None:
   need(self.order.projection.after.owner==owner,'foreign actual Workshop saved owner');return self.order.projection.after
  v=self.r['snapshot'];need(v['owner']==owner,'actual native Workshop owner');return self.lane.snapshot(v)
 def eligibility(self,q,b):return self.lane.eligibility(self.r,q,b)
 def corrected_fresh_workshop_enrollment(self,owner,s,source):return self.r['fresh'] is True and source==self.lane.j.book.identity and s==self.snapshot(owner)
 def exact_corrected_workshop_gate(self,p,g,source):
  return self.r['kind']=='WORKSHOP' and source==self.lane.j.book.identity and asdict(p.request)==self.r['request'] and p.recipe.key in SUPPORTED and g.native_station_sha==self.r['gate']['stationSha'] and self.r['gate']['phase']=='PAID'
 def exact_corrected_workshop_frozen(self,p,s):return self.order is not None and p==self.order.projection and s==self.scope
 def native_corrected_workshop_scope(self,p):need(self.order.projection==p,'foreign actual Workshop proof');return paid.NativeScope(self.scope.owner,self.scope.world,self.scope.deployment,self.scope.session,self.scope.nonce,self.tick)
 def native_corrected_workshop_wire(self,p):need(self.order.projection==p,'foreign actual Workshop wire');return self.wire
 def exact_corrected_workshop_same_file_frozen(self,p,a,file):return self.order.projection==p and self.scope.nonce==a.nonce and self.file==file

class Lane:
 def __init__(self,j):
  need(type(j)is paid.Journal and j.material_budget is not None and j.material_budget.w is j,'mandatory exact independently earned Workshop material budget')
  self.j=j;self.shared=j.shared;self.key=j._key
 def snapshot(self,v):
  need(type(v)is dict and set(v)=={'owner','world','session','revision','last_nonce','selected','cells','progress'} and type(v['cells'])is list and len(v['cells'])==41,'exact native Workshop snapshot')
  out=[]
  for c in v['cells']:
   if c is None:out.append(None);continue
   need(type(c)is dict and set(c)=={'digest','count','key','grade'} and sh(c['digest']),'exact actual native cell')
   k,g=c['key'],c['grade'];selector=None
   if k is not None:
    need((k,g) in self.j.book.catalog,'unknown classified native Workshop cell');selector=self.j.book.catalog[k,g]
    if k in ('stormfern_fiber','blackglass_copper','frostpine_timber'):need(c['digest']==material_digest(k,g),'counterfeit graded native input')
   else:need(g is None,'foreign unclassified grade')
   out.append(w.Cell(c['digest'],k,g,selector,c['count']))
  p=v['progress'];need(set(p)=={'rank','practice','xp','first_paid'},'exact Workshop progression')
  return w.Snapshot(v['owner'],v['world'],v['session'],v['revision'],v['last_nonce'],v['selected'],tuple(out),w.Progress(tuple(p['rank']),tuple(p['practice']),tuple(p['xp']),tuple(p['first_paid'])))
 def eligibility(self,r,q,b):
  g=r['gate'];recipe=self.j.book.recipes.get((q.recipe,q.grade))
  need(q.recipe in SUPPORTED and recipe is not None and set(g)=={'phase','originReceipt','stationSha','realm','issuedTool','wear','authenticated','oldWritersOff'} and g['phase']=='PAID' and g['realm']==recipe.realm and sh(g['originReceipt']) and sh(g['stationSha']) and g['issuedTool'] is True and type(g['wear'])is int and 0<=g['wear']<=12 and g['authenticated'] is True and g['oldWritersOff'] is True,'actual post-PAID origin/court/issued tool witness')
  # All supported inputs require independently earned protected grade credits.
  # No inferred ordinary tool or residual fitting authority. The Blackglass
  # reserve check will refuse remaining stock below one physical Copper.
  return w.Eligibility(q,w.snapsha(b),recipe.check_sha,recipe.court_sha,w.digest(recipe.output_spec),recipe.native_output_sha,native_check_passed=True,authenticated=True,adventure=True,living=True,grounded=True,station_loaded=True,screen_empty=True,xp_gate=True,exclusive_owner_fence=True,other_transaction_pending=False,forge_qualified=False,issued_herbal_tool=recipe.realm=='zapdos',herbal_wear=g['wear'] if recipe.realm=='zapdos' else 0,ordinary_herbal_tool=False,issued_mining_tool=recipe.realm=='moltres',mining_wear=g['wear'] if recipe.realm=='moltres' else 0,residual_fitting_eligible=False,credit=None)
 def prepare(self,r,revision):
  need(set(r)=={'kind','source','request','snapshot','gate','fresh'} and r['source']==self.j.book.identity and type(r['fresh'])is bool,'exact native corrected Workshop request')
  q=w.Request(**r['request']);host=Host(self,r);before=host.snapshot(q.owner);e=host.eligibility(q,before);p=self.j.book.project(q,before,e)
  base=Plan(self.shared.stage,self.shared.geometry,self.shared.packset,q.world,self.shared.deployment,q.owner,q.session,q.nonce,'WORKSHOP',revision,q.tick,q.tick+60,'1'*64)
  bx,bsha=self.j.basic(q.owner);input_sha=self.j.material_budget.workshop_input(q.owner,p)
  # Bind actual signed origin receipt to the station witness already observed
  # by the native source. Independent material/XP ledgers remain authoritative.
  g=paid.Gate(q.owner,q.world,self.shared.deployment,q.session,q.nonce,q.recipe,q.grade,p.recipe.realm,paid.profile_sha(base,p,bsha),bx,bsha,input_sha,r['gate']['stationSha'],True,True,True)
  scope=replace(base,intent=paid.intent(self.j.book,p,e,g));order=Order(p,e,g)
  old=self.j.db.execute('SELECT scope FROM orders WHERE nonce=?',(q.nonce,)).fetchone()
  if old is not None:
   need(paid.json_plan(old[0])==scope and self.row(scope)[1]==order,'changed exact prior native Workshop request')
   return scope,order
  if self.j.current(q.owner) is None:self.j.enroll(host,q.owner)
  self.j.prepare(host,q,scope,g);return scope,order
 def row(self,p):
  row,projection,e,g=self.j._row(p);return row,Order(projection,e,g)
 def start(self,p,r):
  row,t=self.row(p)
  if row[0] not in ('STARTED','COMMITTED'):
   self.j.start(Host(self,r,order=t,scope=p),p)
  return t
 def marker(self,p,t,tick):return paid.fields(self.j.book,t.projection,t.eligibility,t.gate,p,tick)
 def durable(self,p):return self.j.durable(p)
 def recover(self,p,r,raw,tag):
  row,t=self.row(p)
  import json
  d=json.loads(raw);tick=d['tick'];file=d['nativeFileSha'];wire=paid.Wire(raw,tag)
  v=paid.verify(self.j.book,t.projection,t.eligibility,t.gate,p,tick,wire,self.key)
  need(self.j.recover(Host(self,r,order=t,scope=p,wire=wire,tick=tick,file=file),p)==v,'exact actual same-file Workshop settlement changed')
  return v
