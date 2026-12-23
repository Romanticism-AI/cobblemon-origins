"""Distinct corrected Woodland physical missed pickup credit; never adds items."""
from dataclasses import dataclass,asdict,replace
from hashlib import sha256
from corrected_capture_stock import Journal as Stock,canonical,need,sh,uid,h,auth,sign,mode_scope,ITEMS,BALL,Snapshot,Cell,inventory_digest,stable,Plan,Settlement,snapshot,hexuid
from uuid import UUID
import json
SCHEMA='origins/corrected-capture-miss-return/1'
PRE='ORIGINS-STAGE33-CORRECTED-MISS-RETURN-PREFLIGHT-V1'
MISS='ORIGINS-STAGE33-CORRECTED-MISSED-NATIVE-RETURN-PICKUP-V1'
SAVE='ORIGINS-STAGE33-CORRECTED-MISS-RETURN-SAVE-V1'
@dataclass(frozen=True)
class Request:
 priorThrow:str;returnedItemEntity:str;projectile:str;dropTick:int;observed:int;selected:int;receivedSlot:int;modeBefore:str;modeAfter:str;populationWitness:str;species:str;family:str;realm:str;level:int;region:str
@dataclass(frozen=True)
class Order:
 request:Request;before:Snapshot;after:Snapshot;priorReceipt:str;priorFile:str;paidDebit:str;seat:dict
def reconstruct(raw):
 d=json.loads(raw);return Order(Request(**d['request']),snapshot(d['before']),snapshot(d['after']),d['priorReceipt'],d['priorFile'],d['paidDebit'],d['seat'])
def project(stock,q,p,before,paid):
 need(type(q)is Request and type(before)is Snapshot and before.valid() and before.owner==p.owner and before.world==p.world and before.last_nonce==q.priorThrow and type(q.selected)is int and 0<=q.selected<=8 and type(q.receivedSlot)is int and 0<=q.receivedSlot<36 and hexuid(q.returnedItemEntity) and hexuid(q.projectile) and q.projectile==paid['projectile'] and q.returnedItemEntity not in (q.projectile,paid['seat']['entity'],paid['seat']['pokemon'],paid['seat']['actor']) and type(q.dropTick)is int and type(q.observed)is int and paid['throwTick']<=q.dropTick<=q.observed and q.observed-paid['throwTick']<=1200 and all(sh(x) for x in (q.modeBefore,q.modeAfter,q.populationWitness)) and q.modeBefore!=q.modeAfter,'exact prior paid physical missed return')
 need(type(q.level)is int and 1<=q.level<=100 and all(type(x)is str and 0<len(x)<=128 for x in (q.species,q.family,q.realm,q.region)),'native population identity')
 cells=list(before.cells);old=cells[q.receivedSlot];unit=stock.units[BALL]
 need(old is None or old.plain_stock and old.item==BALL and old.digest==unit and old.count<64,'exact projected received native ball slot')
 cells[q.receivedSlot]=Cell(BALL,unit,1 if old is None else old.count+1,True);credits=list(before.credits);credits[ITEMS.index(BALL)]+=1;need(credits[-1]<=2**31-1,'stock credit cap')
 after=replace(before,revision=before.revision+1,last_nonce=p.nonce,cells=tuple(cells),credits=tuple(credits));return Order(q,before,after,paid['stockReceiptSha'],paid['nativeFileSha'],paid['paidDebitProofSha'],paid['seat'])
def intent(stock,o):return h(canonical(dict(schema=SCHEMA,source=stock.book.identity,order=asdict(o))))
def plan_doc(raw):
 d=json.loads(raw);d.pop('schema');p=Plan(**d);need(p.valid() and canonical(p.body())==raw,'exact prior shared plan');return p
class Journal:
 def __init__(self,stock,pre_key,miss_key,save_key):
  need(type(stock)is Stock and all(type(x)is bytes and len(x)==32 and any(x) for x in (pre_key,miss_key,save_key)) and len({pre_key,miss_key,save_key,*stock.keys.values(),*stock.shared.keys.values(),stock.shared._coordinator})==len(stock.shared.keys)+9,'independent exact native pickup and save keys')
  self.stock=stock;self.shared=stock.shared;self.db=stock.db;self.pre_key=pre_key;self.miss_key=miss_key;self.save_key=save_key
  with stock.tx():
   self.db.execute('CREATE TABLE IF NOT EXISTS corrected_miss_return(nonce PRIMARY KEY,owner,priorThrow UNIQUE,returnedItem UNIQUE,phase,plan,priorPlan,orderRaw,pre,preTag,started,miss,missTag,save,saveTag,file UNIQUE,receipt UNIQUE,saved)')
   self.db.execute("CREATE UNIQUE INDEX IF NOT EXISTS corrected_miss_pending ON corrected_miss_return(owner) WHERE phase!='COMMITTED'")
 def row(self,p):
  self.shared._scope(p);r=self.db.execute('SELECT phase,plan,priorPlan,orderRaw,pre,preTag,started,miss,missTag,save,saveTag,file,receipt,saved FROM corrected_miss_return WHERE nonce=?',(p.nonce,)).fetchone();need(r is not None and r[1]==canonical(p.body()),'exact corrected return order missing')
  prior=plan_doc(r[2]);o=reconstruct(r[3]);paid=self.stock.paid_use(prior)
  need(p.lane=='CAPTURE_STOCK' and p.nonce!=prior.nonce and (p.owner,p.world,p.deployment,p.session)==(prior.owner,prior.world,prior.deployment,prior.session) and p.observed==o.request.observed and p.intent==intent(self.stock,o) and o==project(self.stock,o.request,p,o.before,paid) and canonical(asdict(o))==r[3] and auth(r[4],r[5],self.pre_key,PRE)==self.preflight_fields(p,o),'changed exact native projected return')
  return r,o,prior
 def preflight_fields(self,p,o):
  return dict(scope=self.stock.scope,source=self.stock.book.identity,plan=p.body(),request=asdict(o.request),priorReceipt=o.priorReceipt,priorFile=o.priorFile,paidDebit=o.paidDebit,seat=o.seat,beforeInventory=inventory_digest(o.before),afterInventory=inventory_digest(o.after),creditsBefore=list(o.before.credits),creditsAfter=list(o.after.credits))
 def prepare(self,host,p,prior,q,raw,tag):
  self.shared._scope(p);paid=self.stock.paid_use(prior);b=stable(host.snapshot,p.owner);o=project(self.stock,q,p,b,paid)
  need(p.lane=='CAPTURE_STOCK' and p.nonce!=prior.nonce and (p.owner,p.world,p.deployment,p.session)==(prior.owner,prior.world,prior.deployment,prior.session) and p.observed==q.observed and p.intent==intent(self.stock,o) and auth(raw,tag,self.pre_key,PRE)==self.preflight_fields(p,o) and self.stock.matches(b) and self.shared.outstanding(p.owner) is None and stable(host.exact_corrected_miss_projected,p,o) is True,'actual projected returned item source missing')
  with self.stock.tx():
   need(not self.db.execute("SELECT 1 FROM orders WHERE owner=? AND phase NOT IN ('COMMITTED','EXPIRED')",(p.owner,)).fetchone(),'normal stock write unresolved')
   self.db.execute("INSERT INTO corrected_miss_return(nonce,owner,priorThrow,returnedItem,phase,plan,priorPlan,orderRaw,pre,preTag) VALUES(?,?,?,?,'PREPARED',?,?,?,?,?)",(p.nonce,p.owner,q.priorThrow,q.returnedItemEntity,canonical(p.body()),canonical(prior.body()),canonical(asdict(o)),raw,tag))
  return o
 def start(self,host,p):
  r,o,prior=self.row(p);held=self.shared.outstanding(p.owner)
  need(r[0]=='PREPARED' and held is not None and held[:2]==(p,'started') and stable(host.snapshot,p.owner)==o.before and stable(host.exact_corrected_miss_projected,p,o) is True and stable(host.exact_corrected_miss_pickup_started,p,o) is True,'exact shared actual pickup start')
  with self.stock.tx():need(self.row(p)==(r,o,prior),'return order changed');self.db.execute("UPDATE corrected_miss_return SET phase='STARTED',started=? WHERE nonce=?",(held[2],p.nonce))
  return o
 def verify_miss(self,p,o,r,raw,tag):
  m=auth(raw,tag,self.miss_key,MISS);q=o.request
  expected=dict(o.seat,species=q.species,family=q.family,realm=q.realm,level=q.level,region=q.region,populationWitness=q.populationWitness,projectile=q.projectile,returnedItemEntity=q.returnedItemEntity,paidDebitProofSha=o.paidDebit,throwTick=self.stock.paid_use(plan_doc(r[2]))['throwTick'],dropTick=q.dropTick,pickupTick=m.get('pickupTick'),selected=q.selected,receivedSlot=q.receivedSlot,beforeInventory=q.modeBefore,afterInventory=q.modeAfter,outcome='MISSED_NATIVE_RETURN_PICKUP')
  need(m==expected and type(m['pickupTick'])is int and r[6]<=m['pickupTick']<=min(p.expires,r[6]+40) and q.dropTick<=m['pickupTick'],'actual native same returned ball pickup mismatch')
  return h(raw),m['pickupTick']
 def save_fields(self,p,o,miss_sha,pickup,tick):
  return dict(scope=self.stock.scope,source=self.stock.book.identity,plan=p.body(),priorThrow=o.request.priorThrow,priorReceipt=o.priorReceipt,priorFile=o.priorFile,paidDebitProofSha=o.paidDebit,missProofSha=miss_sha,returnedItemEntity=o.request.returnedItemEntity,projectile=o.request.projectile,selected=o.request.selected,receivedSlot=o.request.receivedSlot,pickupTick=pickup,tick=tick,revision=o.after.revision,beforeInventory=inventory_digest(o.before),afterInventory=inventory_digest(o.after),creditsBefore=list(o.before.credits),creditsAfter=list(o.after.credits),stockDigests=[self.stock.units[x] for x in ITEMS])
 def verify(self,p,o,r,miss,miss_tag,raw,tag):
  sha,pickup=self.verify_miss(p,o,r,miss,miss_tag);m=auth(raw,tag,self.save_key,SAVE);file=m.pop('nativeFileSha',None);tick=m.get('tick')
  need(sh(file) and type(tick)is int and pickup<=tick<=min(r[6]+40,p.expires+40) and m==self.save_fields(p,o,sha,pickup,tick),'actual corrected returned stock same-file receipt')
  return Settlement(p,h(canonical(dict(schema=SCHEMA,miss=sha,save=h(raw)))),file,tick)
 def durable(self,p):
  r,o,_=self.row(p);need(r[0]=='COMMITTED','actual native returned stock not durable');s=self.verify(p,o,r,r[7],r[8],r[9],r[10]);need((s.native_file,s.receipt,s.settled_tick)==r[11:14],'changed durable native return');return s
 def recover(self,host,p):
  r,o,prior=self.row(p)
  if r[0]=='COMMITTED':return self.durable(p)
  held=self.shared.outstanding(p.owner);need(r[0]=='STARTED' and held is not None and held[0]==p and held[1] in ('started','quarantined') and held[2]==r[6],'actual corrected return pickup unresolved')
  miss,mt=stable(host.actual_corrected_native_miss_pickup,p,o);raw,tag=stable(host.actual_corrected_return_save,p,o);s=self.verify(p,o,r,miss,mt,raw,tag)
  need(stable(host.snapshot,p.owner)==o.after and stable(host.exact_corrected_return_same_file,p,o,s.native_file) is True,'actual native ball already returned, no stock writer grants it')
  with self.stock.tx():
   need(self.row(p)==(r,o,prior) and self.stock.matches(o.before) and self.shared.outstanding(p.owner)==held,'changed corrected return credit head')
   self.db.execute('UPDATE owners SET revision=?,nonce=?,credits=? WHERE owner=?',(o.after.revision,p.nonce,canonical(o.after.credits),p.owner))
   self.db.execute("UPDATE corrected_miss_return SET phase='COMMITTED',miss=?,missTag=?,save=?,saveTag=?,file=?,receipt=?,saved=? WHERE nonce=?",(miss,mt,raw,tag,s.native_file,s.receipt,s.settled_tick,p.nonce))
  return s
 def durable_paid_return(self,prior,p,raw,tag):
  """Independent read-only terminal join; exact actual MissToken and settled return."""
  r,o,actual_prior=self.row(p);s=self.durable(p);permit=self.shared.release_permit(p)
  need(actual_prior==prior and r[7:9]==(raw,tag) and permit is not None and permit.payload==canonical(dict(plan=p.body(),phase='SETTLED',tick=s.settled_tick,receipt=s.receipt)),'exact actual released native returned ball only')
  sha,_=self.verify_miss(p,o,r,raw,tag)
  return dict(missProofSha=sha,returnedItemEntity=o.request.returnedItemEntity,returnStockReceiptSha=s.receipt,returnNativeFileSha=s.native_file,returnReservation=p.nonce)
