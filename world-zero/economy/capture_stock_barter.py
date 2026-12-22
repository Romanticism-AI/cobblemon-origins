"""OFF earned-stock recipe-bundle barter, using only the shared paired owner fence.

Four earned red Apricorns exchange for one earned refined plain Copper Ingot.
The two sides undergo exact independent native before/after full-inventory
proof and atomic credit settlement in the capture ledger, before the shared
fence may release either. No active host, native writer, key generation, old
schema migration, cross-realm trade or stock currency is supplied.
"""
from dataclasses import dataclass,asdict,replace
from pathlib import Path
from hashlib import sha256
from hmac import digest,compare_digest
from uuid import UUID
import json,sys
from capture_ball_economy_review import StockRegistry,Snapshot,Cell,APR,METAL,ITEMS,GEOMETRY,SURVEY_SHA,RECIPE,COBBLEMON,need,canon,h,hv,u
from capture_supply_journal import stable,snapshot
from capture_ball_throw_journal import CaptureSupplyWithThrows
from capture_stock_native_wire import STAGE,inventory_digest
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'runtime'))
from stage33_owner_fence import OwnerFenceJournal,Plan as FencePlan,Settlement as FenceSettlement
SCHEMA='origins/capture-supply-ledger/4/cb094-with-barter'
WIRE='origins/capture-stock-barter-native/1';DOMAIN=(WIRE+'\0').encode('ascii')
MAX=2**63-1
@dataclass(frozen=True)
class Request:
 trade:str;world:str;realm:str;apricornOwner:str;apricornSession:str;apricornNonce:str;metalOwner:str;metalSession:str;metalNonce:str;observed:int;expires:int
 def valid(self):
  ids=(self.trade,self.world,self.apricornOwner,self.apricornSession,self.apricornNonce,self.metalOwner,self.metalSession,self.metalNonce)
  return all(u(v) for v in ids) and len(set(ids))==len(ids) and self.realm in ('Articuno','Zapdos','Moltres') and type(self.observed) is int and type(self.expires) is int and 0<=self.observed<=self.expires<=MAX and self.expires<=self.observed+80
@dataclass(frozen=True)
class Side:
 before:Snapshot;after:Snapshot;debits:tuple;outputs:tuple
@dataclass(frozen=True)
class Barter:
 request:Request;apricorn:Side;metal:Side;stockDigests:tuple
 def body(self):return dict(schema='origins/capture-stock-barter-intent/1',stage=STAGE,geometry=GEOMETRY,survey=SURVEY_SHA,recipe=RECIPE,releasedJar=COBBLEMON,**asdict(self))
 def intent(self):return h(canon(self.body()))
def sha(v):return hv(v) and v!='0'*64

def _side(reg,s,nonce,offer,count,receive,amount):
 need(type(s) is Snapshot and s.valid() and s.world==reg.world and s.last_nonce!=nonce and s.revision<MAX,'exact current stock snapshot')
 cells=list(s.cells);credits=list(s.credits);oi=ITEMS.index(offer);ri=ITEMS.index(receive)
 need(credits[oi]>=count and credits[ri]<=2**31-1-amount,'insufficient earned stock credits or receiver credit cap')
 debits=[];outputs=[];remaining=count
 for i,c in enumerate(cells[:36]):
  if c is None or not c.plain_stock or (c.item,c.digest)!=(offer,reg.get(offer)):continue
  take=min(c.count,remaining);debits.append((i,offer,take));cells[i]=None if take==c.count else replace(c,count=c.count-take);remaining-=take
  if not remaining:break
 need(not remaining,'actual exact offered stock absent')
 remaining=amount
 for i,c in enumerate(cells[:36]):
  if c is None or not c.plain_stock or (c.item,c.digest)!=(receive,reg.get(receive)) or c.count==64:continue
  take=min(64-c.count,remaining);outputs.append((i,receive,take));cells[i]=replace(c,count=c.count+take);remaining-=take
  if not remaining:break
 if remaining:
  for i,c in enumerate(cells[:36]):
   if c is not None:continue
   take=min(64,remaining);outputs.append((i,receive,take));cells[i]=Cell(receive,reg.get(receive),take,True);remaining-=take
   if not remaining:break
 need(not remaining,'receiver actual native inventory capacity absent (no debit)')
 credits[oi]-=count;credits[ri]+=amount
 after=replace(s,revision=s.revision+1,last_nonce=nonce,cells=tuple(cells),credits=tuple(credits));need(after.valid(),'stock barter after state invalid')
 return Side(s,after,tuple(debits),tuple(outputs))

def projection(reg,req,a,b):
 need(type(reg) is StockRegistry and reg.valid() and type(req) is Request and req.valid() and req.world==reg.world,'exact barter identity and native stock registry required')
 need(all(type(s) is Snapshot and s.valid() and s.world==req.world and s.realm==req.realm for s in (a,b)) and (a.owner,b.owner)==(req.apricornOwner,req.metalOwner),'foreign realm/owner stock')
 first=_side(reg,a,req.apricornNonce,APR,4,METAL,1);second=_side(reg,b,req.metalNonce,METAL,1,APR,4)
 need(tuple(x+y for x,y in zip(first.before.credits,second.before.credits))==tuple(x+y for x,y in zip(first.after.credits,second.after.credits)),'joint credit conservation')
 return Barter(req,first,second,tuple(reg.get(item) for item in ITEMS))
def validate(reg,p):
 need(type(p) is Barter and projection(reg,p.request,p.apricorn.before,p.metal.before)==p,'immutable exact stock barter changed')
 return p

def pair_plans(reg,p,deployment,apricorn_revision,metal_revision):
 validate(reg,p);r=p.request;intent=p.intent()
 a=FencePlan(r.world,deployment,r.apricornOwner,r.apricornSession,r.apricornNonce,'CAPTURE_BARTER',apricorn_revision,r.observed,r.expires,intent)
 b=FencePlan(r.world,deployment,r.metalOwner,r.metalSession,r.metalNonce,'CAPTURE_BARTER',metal_revision,r.observed,r.expires,intent)
 need(a.valid() and b.valid() and len({r.trade,deployment,r.world,r.apricornOwner,r.apricornSession,r.apricornNonce,r.metalOwner,r.metalSession,r.metalNonce})==9,'wrong paired shared fence plan')
 return a,b
@dataclass(frozen=True)
class Wire:
 raw:bytes;tag:bytes
@dataclass(frozen=True)
class JointProof:
 intent:str;apricornReceipt:str;metalReceipt:str;apricornFile:str;metalFile:str;savedTick:int
 def settlements(self,a,b):
  return FenceSettlement(a,self.apricornReceipt,self.apricornFile,self.savedTick),FenceSettlement(b,self.metalReceipt,self.metalFile,self.savedTick)
def credit_head(reg,s):
 need(type(s) is Snapshot and s.valid() and s.world==reg.world and s.revision>=1 and u(s.last_nonce),'exact earned stock credit head required')
 rows=('origins/capture-credit-head/2',s.owner,s.world,s.realm,str(s.revision),s.last_nonce,','.join(map(str,s.credits)),','.join(reg.get(item) for item in ITEMS))
 return h(('\n'.join(rows)+'\n').encode('ascii'))
def fields(reg,p,side,fence_plan,tick):
 validate(reg,p);need(side in ('apricorn','metal') and type(tick) is int and p.request.observed<=tick<=MAX,'invalid barter native receipt time')
 s=getattr(p,side);r=p.request
 session=r.apricornSession if side=='apricorn' else r.metalSession
 need(type(fence_plan) is FencePlan and fence_plan.valid() and fence_plan.lane=='CAPTURE_BARTER' and fence_plan.intent==p.intent() and
      (fence_plan.world,fence_plan.owner,fence_plan.session,fence_plan.nonce,fence_plan.observed,fence_plan.expires)==(r.world,s.before.owner,session,s.after.last_nonce,r.observed,r.expires),'native barter shared generation differs')
 return dict(schema=WIRE,stage=STAGE,geometry=GEOMETRY,survey=SURVEY_SHA,recipe=RECIPE,releasedJar=COBBLEMON,
  intent=p.intent(),trade=r.trade,side=side,world=r.world,realm=r.realm,owner=s.before.owner,session=session,nonce=s.after.last_nonce,
  deployment=fence_plan.deployment,sharedRevision=fence_plan.revision,fencePlanSha=h(canon(fence_plan.body())),
  revision=s.after.revision,tick=tick,priorNonce=s.before.last_nonce,creditHeadBefore=credit_head(reg,s.before),creditHeadAfter=credit_head(reg,s.after),beforeInventory=inventory_digest(s.before),afterInventory=inventory_digest(s.after),
  creditsBefore=list(s.before.credits),creditsAfter=list(s.after.credits),stockDigests=list(p.stockDigests))
def _receipt(reg,p,side,fence_plan,wire,key,started):
 need(type(wire) is Wire and type(wire.raw) is bytes and 1<=len(wire.raw)<=8192 and type(wire.tag) is bytes and len(wire.tag)==32 and compare_digest(wire.tag,digest(key,DOMAIN+wire.raw,'sha256')),'unverified exact native barter side')
 try:m=json.loads(wire.raw)
 except (ValueError,UnicodeError) as err:raise ValueError('invalid native barter side JSON') from err
 need(type(m) is dict and canon(m)==wire.raw,'noncanonical native barter receipt')
 file=m.pop('nativeFileSha',None);tick=m.get('tick')
 need(sha(file) and type(tick) is int and started<=tick<=min(started+40,MAX) and canon(m)==canon(fields(reg,p,side,fence_plan,tick)),'wrong exact native barter receipt scope')
 return h(wire.raw),file,tick
def joint_proof(reg,p,a_plan,b_plan,apricorn,metal,key,started):
 validate(reg,p);need(type(key) is bytes and len(key)==32 and any(key) and type(started) is int and p.request.observed<=started<=p.request.expires,'invalid independent barter native key/STARTED time')
 need((a_plan,b_plan)==pair_plans(reg,p,a_plan.deployment,a_plan.revision,b_plan.revision),'different native shared pair')
 a,af,at=_receipt(reg,p,'apricorn',a_plan,apricorn,key,started);b,bf,bt=_receipt(reg,p,'metal',b_plan,metal,key,started)
 need(a!=b and af!=bf and at==bt,'two distinct side/file receipts on one exact joint native tick required')
 return JointProof(p.intent(),a,b,af,bf,at)

class CaptureSupplyWithBarter(CaptureSupplyWithThrows):
 """Fresh OFF ledger. The shared paired owner coordinator is the only owner
 lock for barter; this stores exact immutable order and atomic credit receipt.
 Crash after shared reserve/start is fail-closed: no automatic owner release."""
 _schema=SCHEMA
 def __init__(self,path,review,registry,shared,native_key,**kwargs):
  need(type(shared) is OwnerFenceJournal and shared.world==registry.world and type(native_key) is bytes and len(native_key)==32 and any(native_key) and native_key not in shared.keys.values() and native_key!=shared._coordinator,'independent shared coordinator and native receipt key required')
  self.shared=shared;self._native_key=native_key
  super().__init__(path,review,registry,**kwargs)
 def _extra_init(self):
  super()._extra_init()
  self.db.execute("CREATE TABLE capture_barter(trade TEXT PRIMARY KEY,payload BLOB NOT NULL,apricorn_plan BLOB NOT NULL,metal_plan BLOB NOT NULL,phase TEXT NOT NULL CHECK(phase IN ('RESERVED','STARTED','COMMITTED')),proof BLOB)")
 def free(self,owner,event):
  # A barter pair must block legacy local capture writer preparation too,
  # irrespective of whether a newer future adapter uses the shared coordinator.
  return super().free(owner,event) and self.shared.outstanding(owner) is None
 def _exact_pair(self,p,a,b):
  need(type(a) is FencePlan and type(b) is FencePlan and (a,b)==pair_plans(self.registry,p,self.shared.deployment,a.revision,b.revision),'shared pair does not bind exact stock intent')
 def _payload(self,p):return canon(p.body())
 def _row(self,p,a,b):
  validate(self.registry,p);self._exact_pair(p,a,b)
  row=self.db.execute('SELECT payload,apricorn_plan,metal_plan,phase,proof FROM capture_barter WHERE trade=?',(p.request.trade,)).fetchone()
  need(row is not None and row[:3]==(self._payload(p),canon(a.body()),canon(b.body())),'immutable barter order absent or differs')
  return row
 def reserve_barter(self,host,p,a,at,b,bt,now):
  validate(self.registry,p);self._exact_pair(p,a,b)
  need(stable(host.snapshot,p.apricorn.before.owner)==p.apricorn.before and stable(host.snapshot,p.metal.before.owner)==p.metal.before and stable(host.exact_barter_consent_scope,p) is True,'independent two-owner consent, same realm and actual station required')
  with self.tx():
   need(self.matches(p.apricorn.before) and self.matches(p.metal.before) and self.free(a.owner,a.nonce) and self.free(b.owner,b.nonce) and now>=self.db.execute('SELECT tick FROM meta').fetchone()[0],'existing owner writer or wrong stock revision/clock')
   need(self.db.execute('SELECT 1 FROM capture_barter WHERE trade=?',(p.request.trade,)).fetchone() is None,'barter trade nonce consumed')
   # No second incompatible lock. A failure after this paired reservation
   # leaves the shared coordinator unresolved, never auto-released.
   permits=self.shared.reserve_pair(a,at,b,bt,now)
   self.db.execute('INSERT INTO capture_barter VALUES(?,?,?,?,\'RESERVED\',NULL)',(p.request.trade,self._payload(p),canon(a.body()),canon(b.body())))
   self.db.execute('UPDATE meta SET tick=?',(now,))
  return permits
 def start_barter(self,host,p,a,at,b,bt,now):
  need(stable(host.snapshot,a.owner)==p.apricorn.before and stable(host.snapshot,b.owner)==p.metal.before and stable(host.exact_barter_consent_scope,p) is True,'consent/stock changed before dispatch')
  with self.tx():
   row=self._row(p,a,b);need(row[3]=='RESERVED' and self.matches(p.apricorn.before) and self.matches(p.metal.before) and now>=self.db.execute('SELECT tick FROM meta').fetchone()[0],'barter is not exact reserved')
   permits=self.shared.start_pair(a,at,b,bt,now)
   self.db.execute("UPDATE capture_barter SET phase='STARTED' WHERE trade=?",(p.request.trade,))
   self.db.execute('UPDATE meta SET tick=?',(now,))
  return permits
 def _record_pair_native_custody(self,proof,a,b):pass
 def _check_pair_native_custody(self,proof,a,b):pass
 def recover_barter(self,host,p,a,b,apricorn,metal):
  row=self._row(p,a,b)
  if row[3]=='COMMITTED':
   stored=self._stored_proof(p,a,b,row[4]);need(joint_proof(self.registry,p,a,b,apricorn,metal,self._native_key,stored[1])==stored[0],'changed repeated pair receipt');stored=stored[0]
   self._check_pair_native_custody(stored,a,b)
   return stored.settlements(a,b)
  need(row[3] in ('RESERVED','STARTED'),'unknown barter phase')
  sa=self.shared.outstanding(a.owner);sb=self.shared.outstanding(b.owner)
  need(sa is not None and sb is not None and sa[0]==a and sb[0]==b and sa[1] in ('started','quarantined') and sb[1] in ('started','quarantined') and sa[2]==sb[2],'both exact dispatched native owner locks required')
  proof=joint_proof(self.registry,p,a,b,apricorn,metal,self._native_key,sa[2]);need(stable(host.exact_joint_native_frozen,p,proof) is True,'independent two native owner files/readback freeze absent')
  with self.tx():
   need(self._row(p,a,b)==row and self.matches(p.apricorn.before) and self.matches(p.metal.before),'barter owner revision changed')
   need(self.shared.outstanding(a.owner)==sa and self.shared.outstanding(b.owner)==sb,'shared paired fence changed')
   self._record_pair_native_custody(proof,a,b)
   for side in (p.apricorn,p.metal):
    self.db.execute('UPDATE owners SET revision=?,last_nonce=?,credits=? WHERE owner=?',(side.after.revision,side.after.last_nonce,canon(side.after.credits),side.after.owner))
   durable=canon(dict(proof=asdict(proof),started=sa[2],apricornRaw=apricorn.raw.hex(),apricornTag=apricorn.tag.hex(),metalRaw=metal.raw.hex(),metalTag=metal.tag.hex()))
   self.db.execute("UPDATE capture_barter SET phase='COMMITTED',proof=? WHERE trade=?",(durable,p.request.trade))
   self.db.execute('UPDATE meta SET tick=MAX(tick,?)',(proof.savedTick,))
  # Caller must ask the shared coordinator to settle_pair; it independently
  # checks the durable lane/joint commit first, and only then releases both.
  return proof.settlements(a,b)
 def _stored_proof(self,p,a_plan,b_plan,raw):
  need(type(raw) is bytes,'stored pair proof missing')
  try:
   v=json.loads(raw)
   need(canon(v)==raw and set(v)=={'proof','started','apricornRaw','apricornTag','metalRaw','metalTag'},'changed exact stored pair proof')
   a=Wire(bytes.fromhex(v['apricornRaw']),bytes.fromhex(v['apricornTag']))
   b=Wire(bytes.fromhex(v['metalRaw']),bytes.fromhex(v['metalTag']))
   result=joint_proof(self.registry,p,a_plan,b_plan,a,b,self._native_key,v['started'])
   need(asdict(result)==v['proof'],'changed native pair proof digest')
   return result,v['started']
  except (ValueError,TypeError,KeyError) as err:raise ValueError('invalid durable joint receipt') from err
 def durable_joint(self,p,a,b):
  row=self._row(p,a,b)
  need(row[3]=='COMMITTED','not a durably committed joint stock barter')
  proof,_=self._stored_proof(p,a,b,row[4]);need(proof.intent==p.intent(),'changed durable joint proof')
  self._check_pair_native_custody(proof,a,b)
  return proof.settlements(a,b)
