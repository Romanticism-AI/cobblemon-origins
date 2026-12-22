"""Distinct OFF missed-return stock credit. Real physical pickup already happened;
no inventory mutation, no catch/failure outcome and no new paid capture seat.
"""
from dataclasses import dataclass,replace,asdict
from hmac import digest,compare_digest
from uuid import UUID
import json
from capture_ball_economy_review import Snapshot,Cell,StockRegistry,BALL,ITEMS,canon,h,hv,need,u
from capture_stock_barter import FencePlan,credit_head
from capture_stock_native_wire import inventory_digest,STAGE
from capture_stock_throw_correlation import PaidThrowEvidence,CaptureStageScope
MISS='ORIGINS-STAGE33-MISSED-NATIVE-RETURN-PICKUP-V1'
WIRE='origins/final-native-capture-miss-return/1';DOMAIN=(WIRE+'\0').encode('ascii')
MAX=2**63-1
@dataclass(frozen=True)
class Request:
 nonce:str;owner:str;world:str;realm:str;session:str;priorThrow:str;returnedItemEntity:str;dropTick:int;observed:int;expires:int;selected:int;receivedSlot:int;modeBeforeInventory:str;modeAfterInventory:str
@dataclass(frozen=True)
class Plan:
 request:Request;before:Snapshot;after:Snapshot;priorStockReceipt:str;priorNativeFile:str;priorCreditHead:str

def sha(x):return hv(x) and x!='0'*64
def plan(reg,req,s,paid,prior_after):
 need(type(reg) is StockRegistry and reg.valid() and type(req) is Request and type(s) is Snapshot and s.valid() and type(paid) is PaidThrowEvidence and type(prior_after) is Snapshot and prior_after.valid(),'exact settled paid throw and pickup projection')
 ids=(req.nonce,req.owner,req.world,req.session,req.priorThrow,req.returnedItemEntity,paid.actual.projectile,paid.binding.entity,paid.binding.pokemon,paid.scope.deployment)
 need(all(u(x) for x in ids) and len(set(ids))==len(ids) and (req.owner,req.world,req.session,req.priorThrow)==(paid.scope.owner,paid.scope.world,paid.scope.session,paid.scope.nonce) and
      (s.owner,s.world,s.realm)==(req.owner,req.world,req.realm) and s.world==reg.world and s==prior_after and s.last_nonce==req.priorThrow and s.revision<MAX and
      all(type(x) is int for x in (req.dropTick,req.observed,req.expires,req.selected,req.receivedSlot)) and paid.actual.actualTick<=req.dropTick<=req.observed<=req.expires<=min(MAX,req.observed+80) and 0<=req.selected<=8 and 0<=req.receivedSlot<36 and
      sha(req.modeBeforeInventory) and sha(req.modeAfterInventory) and req.modeBeforeInventory!=req.modeAfterInventory and sha(paid.receipt) and sha(paid.nativeFileSha),'wrong/stale prior paid throw or exact projected native pickup')
 c=s.cells[req.receivedSlot];fingerprint=reg.get(BALL)
 need(c is None or (c.plain_stock and c.item==BALL and c.digest==fingerprint and c.count<64),'no exact native return capacity')
 cells=list(s.cells);cells[req.receivedSlot]=Cell(BALL,fingerprint,1,True) if c is None else replace(c,count=c.count+1)
 credits=list(s.credits);need(credits[3]<2**31-1,'stock credit cap');credits[3]+=1
 after=replace(s,revision=s.revision+1,last_nonce=req.nonce,cells=tuple(cells),credits=tuple(credits));need(after.valid(),'invalid missed return stock head')
 return Plan(req,s,after,paid.receipt,paid.nativeFileSha,credit_head(reg,s))
def miss_fields(p,paid,tick):
 r=p.request;q=paid.scope;seat=paid.binding.seat
 need(type(tick) is int and r.observed<=tick<=r.expires and r.dropTick<=tick,'wrong actual native pickup tick')
 return dict(scope=CaptureStageScope(UUID(q.deployment),UUID(q.world)).fields(),slot=seat.slot,generation=seat.generation,actor=UUID(r.owner).hex,session=UUID(r.session).hex,
             entity=UUID(paid.binding.entity).hex,pokemon=UUID(paid.binding.pokemon).hex,ballReservation=UUID(r.priorThrow).hex,paidBallProofSha=seat.paidBallProofSha,unitFingerprint=seat.modeUnitFingerprint,ballItem=BALL,witness=seat.modeWitness,
             projectile=UUID(paid.actual.projectile).hex,paidDebitProofSha=paid.actual.independentNativeProof,returnedItemEntity=UUID(r.returnedItemEntity).hex,throwTick=paid.actual.actualTick,dropTick=r.dropTick,pickupTick=tick,selected=r.selected,receivedSlot=r.receivedSlot,
             beforeInventory=r.modeBeforeInventory,afterInventory=r.modeAfterInventory,outcome='MISSED_NATIVE_RETURN_PICKUP')
def verify_miss(raw,tag,key,p,paid,tick):
 need(type(raw) is bytes and 1<=len(raw)<=8192 and type(tag) is bytes and len(tag)==32 and type(key) is bytes and len(key)==32 and any(key) and compare_digest(tag,digest(key,raw,'sha256')) and raw==canon([MISS,miss_fields(p,paid,tick)]),'unverified actual same native missed pickup')
 return h(raw)
def fields(reg,p,scope,tick,miss_sha):
 r=p.request;order=canon(asdict(p))
 need(type(scope) is FencePlan and scope.valid() and scope.lane=='CAPTURE_STOCK' and (scope.owner,scope.world,scope.session,scope.nonce,scope.intent,scope.observed,scope.expires)==(r.owner,r.world,r.session,r.nonce,h(order),r.observed,r.expires) and r.observed<=tick<=r.expires and sha(miss_sha),'wrong exact shared missed-return scope')
 return dict(schema=WIRE,world=r.world,owner=r.owner,realm=r.realm,session=r.session,nonce=r.nonce,deployment=scope.deployment,sharedRevision=scope.revision,fencePlanSha=h(canon(scope.body())),planSha=h(order),
             tick=tick,selected=r.selected,receivedSlot=r.receivedSlot,revision=p.after.revision,priorThrow=r.priorThrow,returnedItemEntity=r.returnedItemEntity,missProofSha=miss_sha,priorStockReceipt=p.priorStockReceipt,priorNativeFile=p.priorNativeFile,
             creditHeadBefore=p.priorCreditHead,creditHeadAfter=credit_head(reg,p.after),beforeInventory=inventory_digest(p.before),afterInventory=inventory_digest(p.after),modeBeforeInventory=r.modeBeforeInventory,modeAfterInventory=r.modeAfterInventory,
             creditsBefore=list(p.before.credits),creditsAfter=list(p.after.credits),stockDigests=[reg.get(x) for x in ITEMS])
def verify(raw,tag,key,reg,p,scope,tick,miss_sha):
 need(type(raw) is bytes and 1<=len(raw)<=8192 and type(tag) is bytes and len(tag)==32 and type(key) is bytes and len(key)==32 and any(key) and compare_digest(tag,digest(key,DOMAIN+raw,'sha256')),'authenticated exact same-file return marker required')
 try:m=json.loads(raw)
 except (ValueError,UnicodeError) as e:raise ValueError('invalid native return wire') from e
 need(type(m) is dict and canon(m)==raw,'noncanonical native return receipt')
 file=m.pop('nativeFileSha',None);need(sha(file) and file!=p.priorNativeFile and canon(m)==canon(fields(reg,p,scope,tick,miss_sha)),'changed return scope or same-file readback')
 return file
