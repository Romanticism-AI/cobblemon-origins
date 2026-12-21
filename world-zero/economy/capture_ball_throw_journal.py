"""Fresh combined supply + capture throw credit lane; no old supply migration.
Reserve a legitimately earned stock ball, then consume one credit only after
an independently authenticated real native projectile and exact physical debit
persisted together. Failed capture still consumes the thrown unit; unstarted
cancel does not. No direct native writer or activation."""
from dataclasses import dataclass,asdict,replace
from hashlib import sha256
from uuid import UUID
import json,sqlite3
from capture_supply_journal import Journal,stable,snapshot
from capture_ball_economy_review import Snapshot,Cell,ITEMS,BALL,need,canon,h,hv,u
SCHEMA='origins/capture-supply-ledger/3/cb094-with-throw'
@dataclass(frozen=True)
class ThrowRequest:
 nonce:str;owner:str;world:str;realm:str;session:str;slot:int;tick:int
@dataclass(frozen=True)
class ThrowPlan:
 request:ThrowRequest;before:Snapshot;after:Snapshot;unitFingerprint:str
@dataclass(frozen=True)
class ThrowStarted:
 reservation:str;projectile:str;nativeOriginal:str;pokemon:str;actualTick:int;independentNativeProof:str
@dataclass(frozen=True)
class ThrowSaved:
 reservation:str;planSha:str;started:ThrowStarted;after:Snapshot;nativeFileSha:str;actualOneBallDebit:bool;sameFile:bool;durable:bool;independentlyVerified:bool

def projection(registry,req,s):
 need(type(req) is ThrowRequest and all(u(x) for x in (req.nonce,req.owner,req.world,req.session)) and len({req.nonce,req.owner,req.world,req.session})==4 and type(req.slot) is int and 0<=req.slot<9 and type(req.tick) is int and req.tick>=0,'exact main-hand capture throw request')
 need(type(s) is Snapshot and s.valid() and (req.owner,req.world,req.realm)==(s.owner,s.world,s.realm) and s.world==registry.world,'wrong exact capture supply owner')
 idx=ITEMS.index(BALL);digest=registry.get(BALL);c=s.cells[req.slot];need(s.credits[idx]>0 and c is not None and c.plain_stock and c.item==BALL and c.digest==digest and 1<=c.count<=64,'no legitimately earned plain stock ball in exact selected slot')
 cells=list(s.cells);cells[req.slot]=None if c.count==1 else replace(c,count=c.count-1);credits=list(s.credits);credits[idx]-=1;after=replace(s,revision=s.revision+1,last_nonce=req.nonce,cells=tuple(cells),credits=tuple(credits));return ThrowPlan(req,s,after,digest)
def unpack(raw):
 d=json.loads(raw);return ThrowPlan(ThrowRequest(**d['request']),snapshot(d['before']),snapshot(d['after']),d['unitFingerprint'])
class CaptureSupplyWithThrows(Journal):
 _schema=SCHEMA
 def _extra_init(self):
  self.db.execute("CREATE TABLE throws(nonce TEXT PRIMARY KEY,owner TEXT NOT NULL,phase TEXT NOT NULL CHECK(phase IN ('RESERVED','STARTED','COMMITTED','CANCELLED')),payload BLOB NOT NULL,started BLOB,projectile TEXT UNIQUE,file_sha TEXT UNIQUE)")
  self.db.execute("CREATE UNIQUE INDEX one_live_throw_owner ON throws(owner) WHERE phase IN ('RESERVED','STARTED')")
 def free(self,owner,event):return super().free(owner,event) and not self.db.execute("SELECT 1 FROM throws WHERE nonce=? OR (owner=? AND phase IN ('RESERVED','STARTED'))",(event,owner)).fetchone()
 def reserve_throw(self,host,request):
  s=stable(host.snapshot,request.owner);p=projection(self.registry,request,s);need(stable(host.authorized_selected_capture_stock,p) is True,'independent actual authenticated owner selected stock and capture admission required');raw=canon(asdict(p))
  with self.tx():
   old=self.db.execute('SELECT phase,payload FROM throws WHERE nonce=?',(request.nonce,)).fetchone()
   if old:need(old[1]==raw,'cannot rebind capture nonce');return p,old[0],h(raw)
   need(self.free(request.owner,request.nonce) and self.matches(s),'owner stock pending or revision differs');now=self.db.execute('SELECT tick FROM meta').fetchone()[0];need(request.tick>=now,'saved world clock regressed');self.db.execute('UPDATE meta SET tick=?',(request.tick,));self.db.execute("INSERT INTO throws VALUES(?,?,'RESERVED',?,NULL,NULL,NULL)",(request.nonce,request.owner,raw))
  return p,'RESERVED',h(raw)
 def start_throw(self,host,event):
  row=self.db.execute('SELECT phase,payload,started FROM throws WHERE nonce=?',(event,)).fetchone();need(row is not None and row[0]=='RESERVED','throw is not unstarted exact reservation');p=unpack(row[1]);observed=stable(host.actual_throw_start,p)
  need(type(observed) is ThrowStarted and observed.reservation==event and all(u(x) for x in (observed.projectile,observed.nativeOriginal,observed.pokemon)) and len({event,observed.projectile,observed.nativeOriginal,observed.pokemon})==4 and type(observed.actualTick) is int and p.request.tick<=observed.actualTick<=p.request.tick+120 and hv(observed.independentNativeProof) and stable(host.exact_throw_frozen,p,observed) is True,'genuine current native projectile and original authenticated capture seat required')
  with self.tx():
   need(self.db.execute('SELECT phase,payload,started FROM throws WHERE nonce=?',(event,)).fetchone()==row and self.matches(p.before),'reservation or owner changed before STARTED');self.db.execute("UPDATE throws SET phase='STARTED',started=?,projectile=? WHERE nonce=?",(canon(asdict(observed)),observed.projectile,event))
  return p,observed
 def recover_throw(self,host,event):
  row=self.db.execute('SELECT phase,payload,started,file_sha FROM throws WHERE nonce=?',(event,)).fetchone();need(row is not None and row[0] in ('STARTED','COMMITTED') and row[2] is not None,'no exact started throw');p=unpack(row[1]);s=ThrowStarted(**json.loads(row[2]));need(projection(self.registry,p.request,p.before)==p and s.reservation==event,'immutable one-ball projection differs')
  if row[0]=='COMMITTED':need(hv(row[3]),'missing native debit receipt');return self.owner(p.before.owner)
  saved=stable(host.saved_throw_same_file,p,s);need(type(saved) is ThrowSaved and saved.reservation==event and saved.planSha==h(row[1]) and saved.started==s and saved.after==p.after and hv(saved.nativeFileSha) and all(v is True for v in (saved.actualOneBallDebit,saved.sameFile,saved.durable,saved.independentlyVerified)) and stable(host.exact_throw_frozen,p,s) is True,'unresolved actual native ball debit/save; preserve reservation')
  with self.tx():
   need(self.db.execute('SELECT phase,payload,started,file_sha FROM throws WHERE nonce=?',(event,)).fetchone()==row and self.matches(p.before),'throw or owner changed before debit commit');self.db.execute('UPDATE owners SET revision=?,last_nonce=?,credits=? WHERE owner=?',(p.after.revision,event,canon(p.after.credits),p.before.owner));self.db.execute("UPDATE throws SET phase='COMMITTED',file_sha=? WHERE nonce=?",(saved.nativeFileSha,event))
  return self.owner(p.before.owner)
 def cancel_unstarted_throw(self,host,event):
  row=self.db.execute('SELECT phase,payload FROM throws WHERE nonce=?',(event,)).fetchone();need(row is not None and row[0]=='RESERVED','only known unstarted exact capture reserve can cancel');p=unpack(row[1]);need(stable(host.confirmed_no_throw,p) is True,'independently proved no projectile or physical debit required')
  with self.tx():need(self.db.execute('SELECT phase,payload FROM throws WHERE nonce=?',(event,)).fetchone()==row and self.matches(p.before),'capture reserve changed');self.db.execute("UPDATE throws SET phase='CANCELLED' WHERE nonce=?",(event,))
  return self.owner(p.before.owner)
