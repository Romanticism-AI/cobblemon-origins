"""OFF adapter: common signed native same-file receipt into existing stock journals.

The exact order, owner/world/session/tick/selected slot and freeze come from
independent host readback, never the untrusted receipt body. No live host,
signer, node writer or native attachment mutation is installed here.
"""
from dataclasses import dataclass,asdict
from capture_ball_economy_review import APR,RAW,Plan,StockRegistry,canon,h,hv,need,u,plan
from capture_supply_journal import HarvestPlan,Saved,stable,harvest_projection,event_id
from capture_ball_throw_journal import ThrowPlan,ThrowStarted,ThrowSaved,projection
from capture_stock_native_wire import verify

@dataclass(frozen=True)
class NativeScope:
 owner:str;world:str;nonce:str;session:str;tick:int;selected:int
@dataclass(frozen=True)
class NativeWire:
 raw:bytes;tag:bytes

class CaptureStockProofBridge:
 """Only the host verifier of actual native same-file proof may hold this key.
 It is not an issuer; no receipt creation, default key, or file API."""
 def __init__(self,host,registry,key):
  need(host is not None and type(registry) is StockRegistry and registry.valid() and type(key) is bytes and len(key)==32 and any(key),'independent native receipt key/registry required')
  self._host=host;self._registry=registry;self._key=key
 def __getattr__(self,name):
  if name.startswith('_'):raise AttributeError(name)
  return getattr(self._host,name)
 def _proof(self,p,action,*,session=None,earliest=None,latest=None,selected=None):
  scope=stable(self._host.native_receipt_scope,p)
  need(type(scope) is NativeScope and (scope.owner,scope.world,scope.nonce)==(p.before.owner,p.before.world,p.after.last_nonce) and
       u(scope.session) and (session is None or scope.session==session) and type(scope.tick) is int and earliest<=scope.tick<=latest and
       type(scope.selected) is int and 0<=scope.selected<=8 and (selected is None or selected==scope.selected),'independent native receipt scope differs')
  wire=stable(self._host.native_receipt_wire,p)
  need(type(wire) is NativeWire,'native receipt wire absent')
  order=canon(asdict(p))
  file_sha=verify(wire.raw,wire.tag,self._key,self._registry,action,order,p.before,p.after,session=scope.session,tick=scope.tick,selected=scope.selected)
  need(stable(self._host.native_receipt_frozen,p,scope,file_sha) is True,'same native owner/inventory/file freeze lost')
  return h(order),file_sha
 def saved_same_file(self,p):
  if type(p) is HarvestPlan:
   need(p.item in (APR,RAW) and (p.hit.owner,p.hit.world,p.hit.realm)==(p.before.owner,p.before.world,p.before.realm) and
        all(v is True for v in (p.hit.direct,p.hit.authenticated,p.hit.loaded,p.hit.grounded)) and
        p.hit.nonce==event_id(p.hit.owner,p.hit.node,p.hit.marker,p.hit.tick) and
        harvest_projection(self._registry,p.hit,p.before,p.item,p.prior_due)==p,'foreign or changed exact harvest order')
   action='harvest_apricorn' if p.item==APR else 'harvest_raw_copper'
   ready=p.hit.tick;session=p.hit.session
  elif type(p) is Plan:
   need(plan(self._registry,p.request,p.before)==p,'changed exact recipe order')
   action=p.request.action;ready=p.request.tick+p.work_ticks;session=None
  else:raise ValueError('foreign capture stock order')
  order,file_sha=self._proof(p,action,session=session,earliest=ready,latest=ready+40)
  return Saved(p.after.last_nonce,order,p.after,file_sha,True,True,True)
 def saved_throw_same_file(self,p,started):
  need(type(p) is ThrowPlan and type(started) is ThrowStarted and started.reservation==p.after.last_nonce and
       hv(started.independentNativeProof) and started.independentNativeProof!='0'*64 and
       all(u(x) for x in (started.projectile,started.nativeOriginal,started.pokemon)) and
       len({started.reservation,started.projectile,started.nativeOriginal,started.pokemon})==4 and
       type(started.actualTick) is int and p.request.tick<=started.actualTick<=p.request.tick+120 and
       projection(self._registry,p.request,p.before)==p,'native started capture reservation required')
  # The physical debit occurs in the stock throw callback. Capturing its durable
  # saved mark later must not recast the event's tick as a new throw.
  order,file_sha=self._proof(p,'ball_throw',session=p.request.session,earliest=started.actualTick,latest=started.actualTick,selected=p.request.slot)
  return ThrowSaved(p.after.last_nonce,order,started,p.after,file_sha,True,True,True,True)
