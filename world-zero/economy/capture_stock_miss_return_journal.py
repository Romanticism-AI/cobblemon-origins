"""Fresh missed-return credit lane, never changes physical inventory itself."""
from dataclasses import asdict
import json
from capture_stock_v2_journal import CaptureSupplyV2
from capture_stock_miss_return import Request,Plan,plan,verify_miss,verify
from capture_stock_barter import FencePlan,FenceSettlement
from capture_stock_proof_bridge import NativeWire,NativeScope
from capture_supply_journal import snapshot,stable
from capture_ball_economy_review import canon,h,need

SCHEMA='origins/capture-supply-ledger/8/cb094-v2-miss-return'
def unpack(raw):
 d=json.loads(raw);return Plan(Request(**d['request']),snapshot(d['before']),snapshot(d['after']),d['priorStockReceipt'],d['priorNativeFile'],d['priorCreditHead'])
def scope_from(raw):
 v=json.loads(raw);v.pop('schema');v.pop('stage');p=FencePlan(**v);need(p.valid() and canon(p.body())==raw,'invalid immutable shared scope');return p
def joint(miss_sha,raw):
 return h(canon(dict(schema='origins/capture-stock-miss-return-joint/1',miss=miss_sha,returnReceipt=h(raw))))

class CaptureSupplyWithMissReturn(CaptureSupplyV2):
 _schema=SCHEMA
 def __init__(self,path,review,registry,shared,barter_native_key,stock_native_key,throw_native_key,miss_native_key,return_native_key,**kwargs):
  keys=(barter_native_key,stock_native_key,throw_native_key,miss_native_key,return_native_key,*shared.keys.values(),shared._coordinator)
  need(all(type(k) is bytes and len(k)==32 and any(k) for k in keys) and len(set(keys))==len(keys),'independent native miss and return keys required')
  self._miss_key=miss_native_key;self._return_key=return_native_key
  super().__init__(path,review,registry,shared,barter_native_key,stock_native_key,throw_native_key,**kwargs)
 def _extra_init(self):
  super()._extra_init()
  self.db.execute("CREATE TABLE missed_returns(nonce TEXT PRIMARY KEY,owner TEXT NOT NULL,prior_throw TEXT NOT NULL UNIQUE,returned_item TEXT NOT NULL UNIQUE,phase TEXT NOT NULL CHECK(phase IN ('PREPARED','STARTED','COMMITTED')),payload BLOB NOT NULL,prior_scope BLOB NOT NULL,scope BLOB,proof BLOB)")
  self.db.execute("CREATE UNIQUE INDEX one_pending_miss_return ON missed_returns(owner) WHERE phase IN ('PREPARED','STARTED')")
 def free(self,owner,event):
  return super().free(owner,event) and self.db.execute("SELECT 1 FROM missed_returns WHERE nonce=? OR (owner=? AND phase IN ('PREPARED','STARTED'))",(event,owner)).fetchone() is None
 def _prior(self,p,prior_scope):
  paid=self.durable_paid_throw(prior_scope);prior=self._order(prior_scope.nonce,throw=True)[2].after
  need(plan(self.registry,p.request,p.before,paid,prior)==p,'exact prior settled throw/head/projection differs')
  return paid
 def _miss_row(self,event):
  row=self.db.execute('SELECT phase,payload,prior_scope,scope,proof FROM missed_returns WHERE nonce=?',(event,)).fetchone()
  need(row is not None,'no exact missed return')
  p=unpack(row[1]);prior_scope=scope_from(row[2]);need(p.request.nonce==event and canon(asdict(p))==row[1],'immutable missed return payload changed')
  return row,p,prior_scope
 def _scope(self,p,scope,prior_scope):
  r=p.request
  need(type(scope) is FencePlan and scope.valid() and scope.lane=='CAPTURE_STOCK' and (scope.owner,scope.world,scope.session,scope.nonce,scope.intent,scope.observed,scope.expires,scope.deployment)==(r.owner,r.world,r.session,r.nonce,h(canon(asdict(p))),r.observed,r.expires,prior_scope.deployment),'wrong exact shared miss-return order')
 def prepare_miss_return(self,host,req,prior_scope):
  paid=self.durable_paid_throw(prior_scope);s=stable(host.snapshot,req.owner);prior=self._order(prior_scope.nonce,throw=True)[2].after;p=plan(self.registry,req,s,paid,prior)
  need(stable(host.exact_projected_miss_pickup,p,paid) is True,'independently proved physical returned item and projected one-slot pickup required')
  raw=canon(asdict(p))
  with self.tx():
   need(self.matches(p.before) and self.free(req.owner,req.nonce) and req.observed>=self.db.execute('SELECT tick FROM meta').fetchone()[0],'stale prior head, unresolved owner or saved clock')
   need(self.db.execute('SELECT 1 FROM missed_returns WHERE prior_throw=? OR returned_item=?',(req.priorThrow,req.returnedItemEntity)).fetchone() is None,'paid throw or returned physical item already consumed')
   self.db.execute("INSERT INTO missed_returns VALUES(?,?,?,?,'PREPARED',?,?,NULL,NULL)",(req.nonce,req.owner,req.priorThrow,req.returnedItemEntity,raw,canon(prior_scope.body())))
   self.db.execute('UPDATE meta SET tick=?',(req.observed,))
  return p
 def start_miss_return(self,host,event,scope):
  row,p,prior_scope=self._miss_row(event);paid=self._prior(p,prior_scope);self._scope(p,scope,prior_scope)
  held=self.shared.outstanding(scope.owner)
  need(row[0]=='PREPARED' and held is not None and held[0]==scope and held[1]=='started' and stable(host.snapshot,scope.owner)==p.before and stable(host.exact_projected_miss_pickup,p,paid) is True and stable(host.exact_started_miss_pickup,p,scope) is True,'exact prior throw/head, returned item and shared STARTED pickup lease absent')
  with self.tx():
   need(self._miss_row(event)==(row,p,prior_scope) and self.matches(p.before) and self.shared.outstanding(scope.owner)==held,'miss return scope changed before dispatch')
   self.db.execute("UPDATE missed_returns SET phase='STARTED',scope=? WHERE nonce=?",(canon(scope.body()),event))
  return p
 def _verify(self,p,prior_scope,scope,tick,miss,receipt,started):
  paid=self._prior(p,prior_scope);self._scope(p,scope,prior_scope)
  need(type(tick) is int and type(started) is int and scope.observed<=started<=tick<=min(scope.expires,started+40) and type(miss) is NativeWire and type(receipt) is NativeWire,'wrong actual native pickup generation')
  miss_sha=verify_miss(miss.raw,miss.tag,self._miss_key,p,paid,tick)
  file=verify(receipt.raw,receipt.tag,self._return_key,self.registry,p,scope,tick,miss_sha)
  return FenceSettlement(scope,joint(miss_sha,receipt.raw),file,tick)
 def durable_miss_return(self,scope):
  row,p,prior_scope=self._miss_row(scope.nonce)
  need(row[0]=='COMMITTED' and row[3]==canon(scope.body()) and row[4] is not None,'no exact committed missed return')
  d=json.loads(row[4]);need(canon(d)==row[4] and set(d)=={'miss','missTag','native','nativeTag','tick','started'},'changed durable missed return proof')
  s=self._verify(p,prior_scope,scope,d['tick'],NativeWire(bytes.fromhex(d['miss']),bytes.fromhex(d['missTag'])),NativeWire(bytes.fromhex(d['native']),bytes.fromhex(d['nativeTag'])),d['started'])
  self._check_native_custody(s);return s
 def durable_stock_v2(self,scope):
  if self.db.execute("SELECT 1 FROM missed_returns WHERE nonce=?",(scope.nonce,)).fetchone() is not None:return self.durable_miss_return(scope)
  return super().durable_stock_v2(scope)
 def recover_miss_return(self,host,event,scope):
  row,p,prior_scope=self._miss_row(event);self._scope(p,scope,prior_scope)
  if row[0]=='COMMITTED':return self.durable_miss_return(scope)
  held=self.shared.outstanding(scope.owner)
  need(row[0]=='STARTED' and row[3]==canon(scope.body()) and held is not None and held[0]==scope and held[1] in ('started','quarantined'),'shared missed-return dispatch unresolved')
  actual=stable(host.native_miss_scope,p)
  need(type(actual) is NativeScope and (actual.owner,actual.world,actual.nonce,actual.session,actual.selected)==(scope.owner,scope.world,scope.nonce,scope.session,p.request.selected),'wrong actual native pickup scope')
  miss=stable(host.native_miss_token,p);receipt=stable(host.native_miss_return_wire,p)
  s=self._verify(p,prior_scope,scope,actual.tick,miss,receipt,held[2])
  need(stable(host.native_miss_return_frozen,p,actual,s.native_file) is True and stable(host.snapshot,scope.owner)==p.after,'actual already-picked native stock and same-file freeze absent')
  with self.tx():
   need(self._miss_row(event)==(row,p,prior_scope) and self.matches(p.before) and self.shared.outstanding(scope.owner)==held,'miss return owner or shared scope changed')
   self._record_native_custody(s)
   self.db.execute('UPDATE owners SET revision=?,last_nonce=?,credits=? WHERE owner=?',(p.after.revision,event,canon(p.after.credits),p.before.owner))
   raw=canon(dict(miss=miss.raw.hex(),missTag=miss.tag.hex(),native=receipt.raw.hex(),nativeTag=receipt.tag.hex(),tick=actual.tick,started=held[2]))
   self.db.execute("UPDATE missed_returns SET phase='COMMITTED',proof=? WHERE nonce=?",(raw,event))
   self.db.execute('UPDATE meta SET tick=MAX(tick,?)',(actual.tick,))
  return s
