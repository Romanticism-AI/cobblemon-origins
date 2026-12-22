"""OFF distinct post-barter native stock wire and independent common credit head.

No old v1 stock receipt alias, migration, active writer or key generation.
The exact shared CAPTURE_STOCK plan must independently bind the order;
the previous native credit head is independently verified before mutation.
"""
from dataclasses import dataclass
from hmac import digest,compare_digest
import json
from capture_ball_economy_review import Snapshot,StockRegistry,ITEMS,canon,h,hv,need,u
from capture_stock_native_wire import STAGE,expected_fields as ordinary_fields
from capture_stock_barter import credit_head,FencePlan
WIRE='origins/final-native-capture-stock/2'
DOMAIN=(WIRE+'\0').encode('ascii')
GENESIS='GENESIS'
def before_head(registry,s):
 need(type(s) is Snapshot and s.valid() and s.world==registry.world,'exact current stock credit snapshot')
 if s.revision==0:
  need(s.last_nonce is None and s.credits==(0,0,0,0),'fresh zero-credit genesis only')
  return GENESIS
 return credit_head(registry,s)
def fields(registry,action,order,before,after,*,scope_plan,tick,selected):
 need(type(scope_plan) is FencePlan and scope_plan.valid() and scope_plan.lane=='CAPTURE_STOCK' and scope_plan.intent==h(order) and
  (scope_plan.world,scope_plan.owner,scope_plan.nonce)==(before.world,before.owner,after.last_nonce) and scope_plan.observed<=tick<=scope_plan.expires+40,'exact independent shared stock owner intent required')
 body=ordinary_fields(registry,action,order,before,after,session=scope_plan.session,tick=tick,selected=selected)
 body.update(schema=WIRE,deployment=scope_plan.deployment,sharedRevision=scope_plan.revision,fencePlanSha=h(canon(scope_plan.body())),
             priorNonce=before.last_nonce or '',creditHeadBefore=before_head(registry,before),creditHeadAfter=credit_head(registry,after))
 return body
def verify(raw,tag,key,registry,action,order,before,after,*,scope_plan,tick,selected):
 need(type(raw) is bytes and 1<=len(raw)<=8192 and type(tag) is bytes and len(tag)==32 and type(key) is bytes and len(key)==32 and any(key) and compare_digest(tag,digest(key,DOMAIN+raw,'sha256')),'exact authenticated v2 stock receipt required')
 try:m=json.loads(raw)
 except (ValueError,UnicodeError) as e:raise ValueError('invalid v2 stock JSON') from e
 need(type(m) is dict and raw==canon(m),'noncanonical v2 stock receipt')
 file=m.pop('nativeFileSha',None)
 need(hv(file) and file!='0'*64 and canon(m)==canon(fields(registry,action,order,before,after,scope_plan=scope_plan,tick=tick,selected=selected)),'native v2 stock receipt/head/fence scope differs')
 return file
