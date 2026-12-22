"""Fresh OFF credit-head v2 capture ledger with durable exact replay.

Ordinary harvest, recipe and throw recoveries require the actual native v2
receipt, independent shared CAPTURE_STOCK STARTED scope and prior head.
The raw receipt/tag, native file SHA, shared plan and new owner credits
commit in one SQLite transaction. Shared owner release is separate, only
after independent durable-lane verification. No v1 receipt migration or alias.
"""
from dataclasses import asdict
import json
from capture_ball_economy_review import APR,Plan,canon,h,need,u,hv
from capture_supply_journal import HarvestPlan,harvest_projection,nonce,unpack,stable
from capture_ball_economy_review import plan
from capture_ball_throw_journal import ThrowStarted,projection as throw_projection,unpack as unpack_throw
from capture_stock_barter import CaptureSupplyWithBarter,FencePlan,FenceSettlement
from capture_stock_proof_bridge import NativeScope,NativeWire
from capture_stock_v2_wire import verify,before_head
from capture_stock_throw_correlation import Seat,Binding,PaidThrowEvidence,verify as verify_throw_correlation

SCHEMA='origins/capture-supply-ledger/7/cb094-v2-head-paid-target-throw'
class CaptureSupplyV2(CaptureSupplyWithBarter):
 _schema=SCHEMA
 def __init__(self,path,review,registry,shared,barter_native_key,stock_native_key,throw_native_key,**kwargs):
  need(type(stock_native_key) is bytes and len(stock_native_key)==32 and any(stock_native_key) and
       stock_native_key!=barter_native_key and stock_native_key not in shared.keys.values() and stock_native_key!=shared._coordinator,'distinct v2 native stock key required')
  need(type(throw_native_key) is bytes and len(throw_native_key)==32 and any(throw_native_key) and throw_native_key not in (*shared.keys.values(),shared._coordinator,stock_native_key,barter_native_key),'distinct native projectile correlation key required')
  self._stock_native_key=stock_native_key;self._throw_native_key=throw_native_key
  super().__init__(path,review,registry,shared,barter_native_key,**kwargs)
 def _extra_init(self):
  super()._extra_init()
  self.db.execute("CREATE TABLE capture_native_custody(nonce TEXT PRIMARY KEY,lane TEXT NOT NULL CHECK(lane IN ('CAPTURE_STOCK','CAPTURE_BARTER')),receipt TEXT NOT NULL UNIQUE,native_file TEXT NOT NULL UNIQUE)")
  self.db.execute("CREATE TABLE stock_throw_target(nonce TEXT PRIMARY KEY,scope BLOB NOT NULL,binding BLOB NOT NULL,entity TEXT NOT NULL UNIQUE,pokemon TEXT NOT NULL UNIQUE)")
  self.db.execute("CREATE TABLE stock_throw_correlation(nonce TEXT PRIMARY KEY,seat BLOB NOT NULL,raw BLOB NOT NULL,tag BLOB NOT NULL,projectile TEXT NOT NULL UNIQUE)")
  self.db.execute("CREATE TABLE stock_v2_proof(nonce TEXT PRIMARY KEY,kind TEXT NOT NULL CHECK(kind IN ('HARVEST','CRAFT','THROW')),scope BLOB NOT NULL,raw BLOB NOT NULL,tag BLOB NOT NULL,native_file TEXT NOT NULL UNIQUE,receipt TEXT NOT NULL UNIQUE,started INTEGER NOT NULL,saved_tick INTEGER NOT NULL,selected INTEGER NOT NULL)")
 def _record_native_custody(self,s):
  need(s.valid() and self.db.execute('SELECT 1 FROM capture_native_custody WHERE nonce=? OR receipt=? OR native_file=?',(s.plan.nonce,s.receipt,s.native_file)).fetchone() is None,'native receipt or exact saved file already consumed')
  self.db.execute('INSERT INTO capture_native_custody VALUES(?,?,?,?)',(s.plan.nonce,s.plan.lane,s.receipt,s.native_file))
 def _check_native_custody(self,s):
  need(s.valid() and self.db.execute('SELECT lane,receipt,native_file FROM capture_native_custody WHERE nonce=?',(s.plan.nonce,)).fetchone()==(s.plan.lane,s.receipt,s.native_file),'durable shared native custody differs')
 def _record_pair_native_custody(self,proof,a,b):
  for side in proof.settlements(a,b):self._record_native_custody(side)
 def _check_pair_native_custody(self,proof,a,b):
  for side in proof.settlements(a,b):self._check_native_custody(side)
 def _bound_target(self,p,scope=None):
  row=self.db.execute('SELECT scope,binding,entity,pokemon FROM stock_throw_target WHERE nonce=?',(p.request.nonce,)).fetchone()
  need(row is not None,'immutable paid mode target not bound before launch')
  if scope is None:
   d=json.loads(row[0]);d.pop('schema');d.pop('stage');scope=FencePlan(**d)
  self._scope_plan(p,canon(asdict(p)),scope);need(row[0]==canon(scope.body()),'changed bound shared target scope')
  d=json.loads(row[1]);binding=Binding(Seat(**d['seat']),d['entity'],d['pokemon'])
  need(binding.valid(p,scope) and row[1]==canon(asdict(binding)) and row[2:]==(binding.entity,binding.pokemon),'changed immutable paid capture target binding')
  return scope,binding
 def bind_paid_throw_target(self,host,event,scope,binding):
  row=self.db.execute('SELECT phase,payload FROM throws WHERE nonce=?',(event,)).fetchone()
  need(row is not None and row[0]=='RESERVED','paid mode target must be bound before native dispatch')
  p=unpack_throw(row[1]);self._scope_plan(p,row[1],scope)
  need(p.request.nonce==event and type(binding) is Binding and binding.valid(p,scope),'wrong exact paid projected capture target')
  held=self.shared.outstanding(scope.owner);need(held is not None and held[:2]==(scope,'reserved'),'exact shared stock reservation must not yet dispatch')
  need(stable(host.exact_projected_paid_throw,p,scope,binding) is True,'independent projected native mode object/seat not proved')
  with self.tx():
   need(self.db.execute('SELECT phase,payload FROM throws WHERE nonce=?',(event,)).fetchone()==row and self.matches(p.before) and self.shared.outstanding(scope.owner)==held,'projected target/owner changed before binding')
   old=self.db.execute('SELECT nonce FROM stock_throw_target WHERE nonce=?',(event,)).fetchone()
   if old:need(self._bound_target(p,scope)==(scope,binding),'changed prior projected target');return binding
   need(self.db.execute('SELECT 1 FROM stock_throw_target WHERE entity=? OR pokemon=?',(binding.entity,binding.pokemon)).fetchone() is None,'projected native original already reserved')
   self.db.execute('INSERT INTO stock_throw_target VALUES(?,?,?,?,?)',(event,canon(scope.body()),canon(asdict(binding)),binding.entity,binding.pokemon))
  return binding
 def _prepare_signed_debit(self,p,scope,binding,observed):return None
 def _record_signed_debit(self,p,scope,binding,observed,evidence):pass
 def _check_signed_debit(self,p,scope,binding,observed):pass
 def start_throw(self,host,event):
  row=self.db.execute('SELECT phase,payload,started FROM throws WHERE nonce=?',(event,)).fetchone()
  need(row is not None and row[0]=='RESERVED','throw is not exact unstarted stock reservation')
  p=unpack_throw(row[1]);scope,binding=self._bound_target(p);held=self.shared.outstanding(scope.owner)
  need(held is not None and held[0]==scope and held[1] in ('started','quarantined'),'exact bound shared stock reservation not dispatched')
  observed=stable(host.actual_throw_start,p)
  need(type(observed) is ThrowStarted and observed.reservation==event and all(u(x) for x in (observed.projectile,observed.nativeOriginal,observed.pokemon)) and len({scope.owner,scope.session,scope.world,scope.deployment,event,observed.projectile,observed.nativeOriginal,observed.pokemon})==8 and type(observed.actualTick) is int and max(p.request.tick,held[2])<=observed.actualTick<=min(p.request.tick+120,held[2]+40) and hv(observed.independentNativeProof) and stable(host.exact_throw_frozen,p,observed) is True,'native actual projectile differs from bound projected original or started scope')
  debit=self._prepare_signed_debit(p,scope,binding,observed)
  with self.tx():
   need(self.db.execute('SELECT phase,payload,started FROM throws WHERE nonce=?',(event,)).fetchone()==row and self.matches(p.before) and self._bound_target(p,scope)==(scope,binding) and self.shared.outstanding(scope.owner)==held,'bound target or exact native stock scope changed before STARTED')
   self._record_signed_debit(p,scope,binding,observed,debit)
   self.db.execute("UPDATE throws SET phase='STARTED',started=?,projectile=? WHERE nonce=?",(canon(asdict(observed)),observed.projectile,event))
  if not binding.matches(observed,binding.seat):
   # Genuine but wrong native target already consumed the one dispatch.
   # Preserve its immutable identity, never let another observed projectile
   # replace it; the owner remains quarantined without decrement settlement.
   self.shared.quarantine(scope)
   raise ValueError('observed actual projectile targets foreign predispatch original; permanent hold')
  return p,observed
 def recover(self,*args):raise PermissionError('fresh v2 stock ledger refuses historical v1 receipts')
 def recover_throw(self,*args):raise PermissionError('fresh v2 stock ledger refuses historical v1 throw receipts')
 def _order(self,event,*,throw):
  if throw:
   row=self.db.execute('SELECT phase,payload,started,file_sha FROM throws WHERE nonce=?',(event,)).fetchone()
   need(row is not None and row[0] in ('STARTED','COMMITTED') and row[2] is not None,'no exact started throw')
   p=unpack_throw(row[1]);native=ThrowStarted(**json.loads(row[2]))
   need(throw_projection(self.registry,p.request,p.before)==p and native.reservation==event,'immutable throw projection differs')
   return 'THROW',row,p,row[1],native
  row=self.db.execute('SELECT kind,node,phase,payload,file_sha FROM orders WHERE nonce=?',(event,)).fetchone()
  need(row is not None and row[2] in ('STARTED','COMMITTED'),'no exact started ordinary stock order')
  p=unpack(row[0],row[3])
  need(nonce(p)==event and (
   type(p) is HarvestPlan and self.review.nodes.get(p.hit.node,{}).get('resource')==p.item and harvest_projection(self.registry,p.hit,p.before,p.item,p.prior_due)==p or
   type(p) is Plan and plan(self.registry,p.request,p.before)==p),'immutable exact stock projection changed')
  return row[0],row,p,row[3],None
 def _scope_plan(self,p,order,scope):
  need(type(scope) is FencePlan and scope.valid() and scope.lane=='CAPTURE_STOCK' and scope.intent==h(order) and
       (scope.world,scope.deployment,scope.owner,scope.nonce)==(self.registry.world,self.shared.deployment,p.before.owner,p.after.last_nonce),'wrong exact shared v2 stock generation')
 def _wire_constraints(self,p,kind,native):
  if kind=='THROW':return 'ball_throw',p.request.session,native.actualTick,native.actualTick,p.request.slot
  if kind=='HARVEST':return 'harvest_apricorn' if p.item==APR else 'harvest_raw_copper',p.hit.session,p.hit.tick,p.hit.tick+40,None
  return p.request.action,None,p.request.tick+p.work_ticks,p.request.tick+p.work_ticks+40,None
 def _verify_wire(self,p,kind,order,native,scope,wire,tick,selected,started):
  self._scope_plan(p,order,scope)
  action,session,earliest,latest,slot=self._wire_constraints(p,kind,native)
  need(type(wire) is NativeWire and (session is None or session==scope.session) and (slot is None or slot==selected) and type(tick) is int and
       type(started) is int and scope.observed<=started<=scope.expires and started<=tick<=min(started+40,latest) and earliest<=tick,'actual v2 receipt wrong exact dispatch/session/tick/slot')
  return verify(wire.raw,wire.tag,self._stock_native_key,self.registry,action,order,p.before,p.after,scope_plan=scope,tick=tick,selected=selected)
 def _committed(self,scope,orderrow):
  kind,row,p,order,native=orderrow
  self._scope_plan(p,order,scope)
  phase=row[0] if kind=='THROW' else row[2]
  need(phase=='COMMITTED','stock v2 order not durably committed')
  file=row[3] if kind=='THROW' else row[4]
  proof=self.db.execute('SELECT kind,scope,raw,tag,native_file,receipt,started,saved_tick,selected FROM stock_v2_proof WHERE nonce=?',(scope.nonce,)).fetchone()
  need(proof is not None and proof[:2]==(kind,canon(scope.body())) and proof[4]==file and proof[5]==h(proof[2]),'durable v2 proof absent/changed')
  native_file=self._verify_wire(p,kind,order,native,scope,NativeWire(proof[2],proof[3]),proof[7],proof[8],proof[6])
  need(native_file==file,'changed durable v2 file proof')
  receipt=proof[5]
  if kind=='THROW':
   self._check_signed_debit(p,scope,self._bound_target(p,scope)[1],native)
   r=self.db.execute('SELECT seat,raw,tag,projectile FROM stock_throw_correlation WHERE nonce=?',(scope.nonce,)).fetchone()
   need(r is not None and native.projectile==r[3],'stored native projectile correlation absent')
   seat=Seat(**json.loads(r[0]));need(canon(asdict(seat))==r[0] and self._bound_target(p,scope)[1].matches(native,seat),'stored paid capture seat differs from immutable predispatch binding')
   receipt=verify_throw_correlation(r[1],r[2],self._throw_native_key,p,native,scope,seat,file,receipt)
  settlement=FenceSettlement(scope,receipt,file,proof[7]);self._check_native_custody(settlement)
  return settlement
 def durable_stock_v2(self,scope):
  need(type(scope) is FencePlan and scope.valid(),'exact stock scope')
  proof=self.db.execute('SELECT kind FROM stock_v2_proof WHERE nonce=?',(scope.nonce,)).fetchone()
  need(proof is not None,'no committed v2 stock proof')
  return self._committed(scope,self._order(scope.nonce,throw=proof[0]=='THROW'))
 def durable_paid_throw(self,scope):
  """Read-only cross-module join only after actual shared settlement.
  The wildlife lane must still verify its own native callback and storage."""
  order=self._order(scope.nonce,throw=True);settlement=self._committed(scope,order)
  permit=self.shared.release_permit(scope)
  need(permit is not None and permit.payload==canon(dict(plan=scope.body(),phase='SETTLED',tick=settlement.settled_tick,receipt=settlement.receipt)),'durable joint native throw stock settlement not released')
  _,_,p,_,native=order
  binding=self._bound_target(p,scope)[1]
  return PaidThrowEvidence(scope,binding,native,settlement.receipt,settlement.native_file)
 def recover_v2(self,host,event,scope,*,throw=False):
  orderrow=self._order(event,throw=throw);kind,row,p,order,native=orderrow
  self._scope_plan(p,order,scope)
  if (row[0] if throw else row[2])=='COMMITTED':return self._committed(scope,orderrow)
  live=self.shared.outstanding(scope.owner)
  need(live is not None and live[0]==scope and live[1] in ('started','quarantined'),'exact shared stock owner must remain dispatched')
  a=stable(host.native_receipt_scope,p)
  need(type(a) is NativeScope and (a.owner,a.world,a.nonce,a.session)==(scope.owner,scope.world,scope.nonce,scope.session),'foreign actual v2 scope')
  need(stable(host.native_v2_prior_credit_head,p)==before_head(self.registry,p.before),'durable prior native stock head differs')
  wire=stable(host.native_receipt_wire,p);file=self._verify_wire(p,kind,order,native,scope,wire,a.tick,a.selected,live[2])
  need(stable(host.native_receipt_frozen,p,a,file) is True,'actual native v2 same-file freeze lost')
  receipt=h(wire.raw)
  if throw:
   self._check_signed_debit(p,scope,self._bound_target(p,scope)[1],native)
   need(stable(host.exact_throw_frozen,p,native) is True,'actual native throw correlation freeze lost')
   seat=stable(host.native_paid_throw_seat,p,native);correlation=stable(host.native_throw_correlation_wire,p,native)
   need(self._bound_target(p,scope)[1].matches(native,seat),'actual native paid seat differs from immutable predispatch target')
   need(type(correlation) is NativeWire and stable(host.native_throw_correlation_frozen,p,native,seat,file) is True,'independent actual paid target/debit correlation freeze lost')
   receipt=verify_throw_correlation(correlation.raw,correlation.tag,self._throw_native_key,p,native,scope,seat,file,receipt)
  settlement=FenceSettlement(scope,receipt,file,a.tick)
  with self.tx():
   need(self._order(event,throw=throw)==orderrow and self.matches(p.before) and self.shared.outstanding(scope.owner)==live,'owner or native v2 scope changed before commit')
   self._record_native_custody(settlement)
   self.db.execute('UPDATE owners SET revision=?,last_nonce=?,credits=? WHERE owner=?',(p.after.revision,event,canon(p.after.credits),p.before.owner))
   if throw:
    need(self._bound_target(p,scope)[1].matches(native,seat),'immutable predispatch target changed before commit')
    need(self.db.execute('SELECT 1 FROM stock_throw_correlation WHERE projectile=?',(native.projectile,)).fetchone() is None,'native projectile already used')
    self.db.execute('INSERT INTO stock_throw_correlation VALUES(?,?,?,?,?)',(event,canon(asdict(seat)),correlation.raw,correlation.tag,native.projectile))
    self.db.execute("UPDATE throws SET phase='COMMITTED',file_sha=? WHERE nonce=?",(file,event))
   else:
    if kind=='HARVEST':self.db.execute('UPDATE nodes SET due=?,holder=NULL,session=NULL,marker=NULL,hits=0,last_tick=0 WHERE node=?',(p.next_due,row[1]))
    self.db.execute("UPDATE orders SET phase='COMMITTED',file_sha=? WHERE nonce=?",(file,event))
   self.db.execute('INSERT INTO stock_v2_proof VALUES(?,?,?,?,?,?,?,?,?,?)',(event,kind,canon(scope.body()),wire.raw,wire.tag,file,h(wire.raw),live[2],a.tick,a.selected))
   self.db.execute('UPDATE meta SET tick=MAX(tick,?)',(a.tick,))
  # Never release here. Shared lane settlement independently checks this
  # exact durable proof; a process restart may replay this immutable row.
  return settlement
