"""Separate native throw correlation wire, same saved file as common v2 stock.
Wildlife paid reservation and actual native projectile debit are distinct proofs.
Mode fingerprint and ordinary inventory fingerprint are intentionally distinct.
"""
from dataclasses import dataclass,asdict
from hmac import digest,compare_digest
from pathlib import Path
from uuid import UUID
import json,sys
from capture_ball_economy_review import BALL,canon,h,hv,need,u
from capture_ball_throw_journal import ThrowPlan,ThrowStarted
from capture_stock_barter import FencePlan
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'wildlife'/'renewable_population'))
from capture_generation_scope import CaptureStageScope
from fifty_scope import candidate_policy
ROSTER=Path(__file__).resolve().parents[1]/"wildlife"/"renewable_population"/"fifty_slots_candidate.json"
SCHEMA='origins/final-native-capture-stock-throw-correlation/1'
DOMAIN=(SCHEMA+'\0').encode('ascii')
COMMIT='origins/capture-stock-throw-joint-receipt/1'
@dataclass(frozen=True)
class Seat:
 slot:str;generation:int;modeScopeSha:str;modeUnitFingerprint:str;paidBallProofSha:str;modeWitness:str
 def valid(self,scope,realm):
  expected=CaptureStageScope(UUID(scope.deployment),UUID(scope.world)).fields()
  slot=candidate_policy(ROSTER).get(self.slot) if type(self.slot) is str else None
  return slot is not None and slot.realm==realm and 1<=len(self.slot)<=128 and type(self.generation) is int and 1<=self.generation<=2**63-1 and self.modeScopeSha==h(canon(expected)) and all(hv(x) and x!='0'*64 for x in (self.modeUnitFingerprint,self.paidBallProofSha,self.modeWitness)) and len({self.modeUnitFingerprint,self.paidBallProofSha,self.modeWitness})==3
@dataclass(frozen=True)
class Binding:
 seat:Seat;entity:str;pokemon:str
 def valid(self,p,scope):
  return type(p) is ThrowPlan and type(scope) is FencePlan and scope.valid() and type(self.seat) is Seat and self.seat.valid(scope,p.request.realm) and all(u(x) for x in (self.entity,self.pokemon)) and len({self.entity,self.pokemon,scope.world,scope.deployment,scope.owner,scope.session,scope.nonce})==7
 def matches(self,native,seat):
  return type(native) is ThrowStarted and (native.nativeOriginal,native.pokemon)==(self.entity,self.pokemon) and seat==self.seat
@dataclass(frozen=True)
class PaidThrowEvidence:
 """Read-only durable stock proof. Never authenticates a wildlife outcome."""
 scope:FencePlan;binding:Binding;actual:ThrowStarted;receipt:str;nativeFileSha:str
 def matches_native_token(self,evidence):
  try:
   if type(evidence) is not dict:return False
   q=self.scope;s=self.binding.seat;n=self.actual;mode=CaptureStageScope(UUID(q.deployment),UUID(q.world)).fields()
   identity=dict(scope=mode,slot=s.slot,generation=s.generation,actor=UUID(q.owner).hex,session=UUID(q.session).hex,entity=UUID(self.binding.entity).hex,pokemon=UUID(self.binding.pokemon).hex,ballReservation=UUID(q.nonce).hex,paidBallProofSha=s.paidBallProofSha,unitFingerprint=s.modeUnitFingerprint,ballItem=BALL,witness=s.modeWitness,projectile=UUID(n.projectile).hex,throwTick=n.actualTick,paidDebitProofSha=n.independentNativeProof)
   return all(type(evidence.get(k)) is type(v) and evidence[k]==v for k,v in identity.items()) and type(evidence.get('hitTick')) is int and type(evidence.get('eventTick')) is int and n.actualTick<=evidence['hitTick']<=evidence['eventTick']<=2**63-1 and evidence.get('outcome') in ('CAPTURED','FAILED_ROLL')
  except (TypeError,ValueError,KeyError,AttributeError):return False
def fields(p,native,scope,seat,file,stock_receipt):
 need(type(scope) is FencePlan and scope.valid() and scope.lane=='CAPTURE_STOCK' and type(seat) is Seat and type(p) is ThrowPlan and seat.valid(scope,p.request.realm) and type(native) is ThrowStarted and
      (scope.owner,scope.world,scope.session,scope.nonce,scope.intent)==(p.request.owner,p.request.world,p.request.session,p.request.nonce,h(canon(asdict(p)))) and native.reservation==scope.nonce and
      all(u(x) for x in (native.projectile,native.nativeOriginal,native.pokemon)) and len({scope.nonce,scope.owner,scope.world,scope.session,scope.deployment,native.projectile,native.nativeOriginal,native.pokemon})==8 and
      type(native.actualTick) is int and p.request.tick<=native.actualTick<=p.request.tick+120 and all(hv(x) and x!='0'*64 for x in (native.independentNativeProof,file,stock_receipt,p.unitFingerprint)) and
      seat.modeUnitFingerprint!=p.unitFingerprint and seat.paidBallProofSha!=native.independentNativeProof,'wrong actual paid stock throw correlation')
 return dict(schema=SCHEMA,owner=scope.owner,world=scope.world,deployment=scope.deployment,session=scope.session,reservation=scope.nonce,realm=p.request.realm,stockPlanSha=scope.intent,fencePlanSha=h(canon(scope.body())),sharedRevision=scope.revision,
             stockRevision=p.after.revision,selected=p.request.slot,tick=native.actualTick,projectile=native.projectile,entity=native.nativeOriginal,pokemon=native.pokemon,independentNativeProof=native.independentNativeProof,ballItem=BALL,stockUnitFingerprint=p.unitFingerprint,
             **asdict(seat),nativeFileSha=file,stockReceiptSha=stock_receipt)
def verify(raw,tag,key,p,native,scope,seat,file,stock_receipt):
 need(type(raw) is bytes and 1<=len(raw)<=8192 and type(tag) is bytes and len(tag)==32 and type(key) is bytes and len(key)==32 and any(key) and compare_digest(tag,digest(key,DOMAIN+raw,'sha256')),'separate authenticated native throw correlation required')
 need(raw==canon(fields(p,native,scope,seat,file,stock_receipt)),'native projectile, target, paid mode seat or same-file throw receipt differs')
 return h(canon(dict(schema=COMMIT,stock=stock_receipt,correlation=h(raw))))
