"""OFF post-barter ordinary proof adapter; no old receipt alias or native host.

This adapter reuses the immutable order checks from CaptureStockProofBridge
but requires a distinct v2 HMAC and independently current shared owner
STARTED plan and authoritative prior credit head. An existing legacy
journal still needs a separate durable v2 receipt ledger before live use.
"""
from dataclasses import asdict
from capture_stock_proof_bridge import CaptureStockProofBridge,NativeScope,NativeWire
from capture_stock_v2_wire import verify,before_head
from capture_ball_economy_review import canon,h,need,u
from capture_supply_journal import stable
from capture_stock_barter import FencePlan

class CaptureStockV2ProofBridge(CaptureStockProofBridge):
 def _proof(self,p,action,*,session=None,earliest=None,latest=None,selected=None):
  need(action!="ball_throw","stock throw requires separate durable actual projectile correlation")
  scope=stable(self._host.native_receipt_scope,p);fence=stable(self._host.native_v2_fence_plan,p)
  need(type(scope) is NativeScope and type(fence) is FencePlan and fence.valid() and fence.lane=='CAPTURE_STOCK' and
       (scope.owner,scope.world,scope.nonce,scope.session)==(fence.owner,fence.world,fence.nonce,fence.session) and
       (scope.owner,scope.world,scope.nonce)==(p.before.owner,p.before.world,p.after.last_nonce) and
       u(scope.session) and (session is None or scope.session==session) and type(scope.tick) is int and earliest<=scope.tick<=latest and
       type(scope.selected) is int and 0<=scope.selected<=8 and (selected is None or selected==scope.selected),'independent native v2 receiver scope differs')
  need(stable(self._host.native_v2_shared_started,p,fence) is True and stable(self._host.native_v2_prior_credit_head,p)==before_head(self._registry,p.before),'exact shared STARTED/prior common credit head absent')
  wire=stable(self._host.native_receipt_wire,p);need(type(wire) is NativeWire,'native v2 proof wire absent')
  order=canon(asdict(p));file=verify(wire.raw,wire.tag,self._key,self._registry,action,order,p.before,p.after,scope_plan=fence,tick=scope.tick,selected=scope.selected)
  need(stable(self._host.native_receipt_frozen,p,scope,file) is True,'actual native v2 same-file freeze lost')
  return h(order),file
