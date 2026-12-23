"""Corrected selected ordinary DROP outbox and exact same-file inventory redemption.
Terminal source is the actual broker/selected Hunt journal, never XP amount or client claim.
Empty rolls persist, inventory-full retries preserve outcome, no paid re-dispatch."""
from dataclasses import dataclass
from pathlib import Path
from contextlib import contextmanager
from uuid import UUID
import json,sqlite3,os,hmac
from corrected_owner_fence import CorrectedOwnerFenceJournal,Plan,Settlement,WOODLAND,GEOMETRY,PACKSET,canonical,need,uid,tick,sh
from corrected_drop_book import DropBook,h,POLICY
SCHEMA="origins/corrected-woodland-drop-grant/1";CLAIM="origins/corrected-selected-drop-claim/1"
def native_uuid(x):
 try:u=UUID(hex=x);need(type(x)is str and x==u.hex and u.int!=0,"exact native terminal UUID");return str(u)
 except (TypeError,ValueError)as e:raise ValueError("invalid native terminal UUID")from e
@dataclass(frozen=True)
class Claim:
 body:dict;raw:bytes
 @property
 def id(self):return self.body["claim"]
 @property
 def owner(self):return native_uuid(self.body["source"]["actor"])
 @property
 def items(self):return tuple(self.body["items"])
@dataclass(frozen=True)
class DropPlan:
 owner_plan:Plan;body:dict;raw:bytes
@dataclass(frozen=True)
class DropReceipt:
 plan:DropPlan;raw:bytes;receipt_sha:str;native_file:str;committed_tick:int
def parse_plan(raw):
 need(type(raw)is bytes and 1<=len(raw)<=16384,"bounded corrected drop plan")
 try:o=json.loads(raw)
 except (ValueError,UnicodeError)as e:raise ValueError("invalid corrected drop JSON")from e
 need(type(o)is dict and canonical(o)==raw and set(o)=={"schema","scope","lane","claim","terminalSha","sourceSha","family","species","realm","slot","generation","battle","pokemon","terminalSession","policy","bookSha","placements","inventoryBefore","inventoryAfter","selected"} and o["schema"]==SCHEMA and o["lane"]=="DROP" and o["policy"]==POLICY and all(sh(o[k])for k in ("claim","terminalSha","sourceSha","bookSha","inventoryBefore","inventoryAfter")) and o["inventoryBefore"]!=o["inventoryAfter"],"exact corrected DROP fields")
 s=o["scope"];need(type(s)is dict and set(s)=={"owner","session","world","deployment","nonce","stage","geometry","packset","runtime","revision","observed","expires"} and s["stage"]==WOODLAND and s["geometry"]==GEOMETRY[WOODLAND] and s["packset"]==PACKSET and sh(s["runtime"]),"exact corrected drop scope")
 p=Plan(s["stage"],s["geometry"],s["packset"],s["world"],s["deployment"],s["owner"],s["session"],s["nonce"],"DROP",s["revision"],s["observed"],s["expires"],h(raw));need(p.valid(),"invalid corrected DROP owner plan")
 need(type(o["family"])is str and len(o["family"])==4 and o["family"][0]=="F" and o["family"][1:].isdigit() and 1<=int(o["family"][1:])<=90 and type(o["species"])is str and o["species"].startswith("cobblemon:") and o["realm"]in ("articuno","zapdos","moltres") and type(o["slot"])is str and 1<=len(o["slot"])<=128 and type(o["generation"])is int and o["generation"]>=1 and type(o["selected"])is int and 0<=o["selected"]<=8,"invalid selected terminal drop identity")
 for k in ("battle","pokemon","terminalSession"):native_uuid(o[k])
 need(type(o["placements"])is list and 1<=len(o["placements"])<=2,"exact nonempty item grant placement")
 prev="";slots=set()
 for x in o["placements"]:
  need(type(x)is dict and set(x)=={"item","slot","prior","after"} and type(x["item"])is str and x["item"].startswith("origins:drop_") and x["item"]>prev and type(x["slot"])is int and 0<=x["slot"]<36 and x["slot"]not in slots and type(x["prior"])is int and 0<=x["prior"]<64 and type(x["after"])is int and x["after"]==x["prior"]+1,"exact one-unit drop placement")
  slots.add(x["slot"]);prev=x["item"]
 return DropPlan(p,o,raw)
def parse_receipt(raw,tag,key):
 need(type(raw)is bytes and 1<=len(raw)<=16384 and type(tag)is bytes and len(tag)==32 and type(key)is bytes and len(key)==32 and any(key) and hmac.compare_digest(tag,hmac.digest(key,(SCHEMA+"\0").encode()+raw,"sha256")),"unverified corrected native DROP receipt")
 try:o=json.loads(raw)
 except (ValueError,UnicodeError)as e:raise ValueError("invalid native DROP JSON")from e
 need(type(o)is dict and canonical(o)==raw and "nativeFileSha"in o and "committedTick"in o,"noncanonical DROP receipt")
 native=o.pop("nativeFileSha");when=o.pop("committedTick");p=parse_plan(canonical(o));need(sh(native) and tick(when) and p.owner_plan.observed<=when<=p.owner_plan.expires and when-p.owner_plan.observed<=40,"wrong native DROP file/clock")
 return DropReceipt(p,raw,h(raw),native,when)
class CorrectedDropJournal:
 def __init__(self,path:Path,common,terminal,book,roll_key,receipt_key,runtime,host):
  from selected_ordinary_terminal_ingress import SelectedOrdinaryTerminalIngress
  need(isinstance(path,Path) and not path.is_symlink() and type(common)is CorrectedOwnerFenceJournal and common.stage==WOODLAND and common.geometry==GEOMETRY[WOODLAND] and common.packset==PACKSET and type(terminal)is SelectedOrdinaryTerminalIngress and terminal.xp.shared is common and type(book)is DropBook and sh(runtime) and host is not None,"exact corrected selected ordinary DROP deployment")
  forbidden=set(common.keys.values())|{common._coordinator};need(all(type(k)is bytes and len(k)==32 and any(k) and k not in forbidden for k in (roll_key,receipt_key)) and roll_key!=receipt_key,"distinct exact DROP roll/native receipt keys")
  self.common,self.terminal,self.book,self.roll_key,self.key,self.runtime,self.host=common,terminal,book,roll_key,receipt_key,runtime,host
  self.scope=dict(world=common.world,deployment=common.deployment,stage=common.stage,geometry=common.geometry,packset=common.packset,runtime=runtime)
  self.db=sqlite3.connect(path,isolation_level=None)
  try:
   self.db.execute("PRAGMA synchronous=EXTRA")
   with self.txn():
    self.db.execute("CREATE TABLE IF NOT EXISTS corrected_drop_meta_v1(scope BLOB,policy TEXT,book TEXT,roll_sha TEXT)")
    expected=(canonical(self.scope),book.policy,book.sha,h(hmac.digest(roll_key,b'origins/corrected-drop-roll-key-custody/1','sha256')))
    rows=self.db.execute("SELECT * FROM corrected_drop_meta_v1").fetchall()
    if not rows:self.db.execute("INSERT INTO corrected_drop_meta_v1 VALUES(?,?,?,?)",expected)
    else:need(rows==[expected],"changed DROP scope/policy/key; never reroll")
    self.db.execute("""CREATE TABLE IF NOT EXISTS corrected_drop_claim_v1(claim TEXT PRIMARY KEY,terminal TEXT UNIQUE NOT NULL,slot TEXT NOT NULL,generation INTEGER NOT NULL,battle TEXT UNIQUE NOT NULL,pokemon TEXT UNIQUE NOT NULL,owner TEXT NOT NULL,payload BLOB NOT NULL,state TEXT NOT NULL CHECK(state IN ('empty','held','committed')),UNIQUE(slot,generation))""")
    self.db.execute("""CREATE TABLE IF NOT EXISTS corrected_drop_attempt_v1(nonce TEXT PRIMARY KEY,claim TEXT NOT NULL,owner TEXT NOT NULL,revision INTEGER NOT NULL,plan BLOB NOT NULL,plan_sha TEXT UNIQUE NOT NULL,phase TEXT NOT NULL CHECK(phase IN ('reserved','committed','expired')),receipt BLOB,receipt_tag BLOB,receipt_sha TEXT UNIQUE,native_file TEXT UNIQUE,committed_tick INTEGER)""")
    self.db.execute("CREATE UNIQUE INDEX IF NOT EXISTS corrected_drop_live_claim ON corrected_drop_attempt_v1(claim) WHERE phase IN ('reserved','committed')")
    self.db.execute("CREATE UNIQUE INDEX IF NOT EXISTS corrected_drop_live_owner_revision ON corrected_drop_attempt_v1(owner,revision) WHERE phase IN ('reserved','committed')")
   fd=os.open(path.parent.resolve(),os.O_RDONLY|os.O_DIRECTORY)
   try:os.fsync(fd)
   finally:os.close(fd)
  except BaseException:self.db.close();raise
 def close(self):self.db.close()
 @contextmanager
 def txn(self):
  self.db.execute("BEGIN IMMEDIATE")
  try:yield;self.db.execute("COMMIT")
  except BaseException:
   if self.db.in_transaction:self.db.execute("ROLLBACK")
   raise
 def reviewed(self):
  need(self.host.independently_reviewed_drop_book(self.scope,self.book.policy,self.book.sha)is True and self.host.independently_reviewed_drop_book(self.scope,self.book.policy,self.book.sha)is True,"90-root candidate rates require independent exact review")
 def _claim(self,source):
  need(type(source)is dict and source["reason"]=="NATIVE_PVW_DEFEAT" and source["faced"]is True and source["sourceRawSha"]==source["terminalSha"] and source["runtimeSha"]==self.runtime and sh(source["ingressProofSha"]),"exact actual selected terminal ingress")
  sc=source["scope"];need(sc["stage"]==self.common.stage and sc["archive"]==self.common.geometry and sc["packset"]==self.common.packset and native_uuid(sc["world"])==self.common.world and native_uuid(sc["deployment"])==self.common.deployment,"foreign selected DROP terminal scope")
  for k in ("actor","session","battle","pokemon","entity","lead"):native_uuid(source[k])
  need(all(sh(source[k])for k in ("terminalSha","generationSha","engagementSha")) and tick(source["observed"]) and type(source["generation"])is int and source["generation"]>=1,"exact native terminal identity")
  items=self.book.roll(source,self.roll_key,self.scope);claim=h(canonical([CLAIM,self.scope,source["terminalSha"],source["battle"],source["pokemon"],source["slot"],source["generation"],self.book.policy,self.book.sha]))
  body=dict(schema=CLAIM,claim=claim,source=source,sourceSha=h(canonical(source)),policy=self.book.policy,bookSha=self.book.sha,items=list(items));return Claim(body,canonical(body))
 def stage(self,terminal_sha,now):
  self.reviewed();need(sh(terminal_sha) and tick(now),"exact terminal staging")
  with self.terminal.j.txn():
   source=self.terminal.source_locked(terminal_sha,now);claim=self._claim(source)
   with self.txn():
    old=self.db.execute("SELECT payload,state FROM corrected_drop_claim_v1 WHERE claim=?",(claim.id,)).fetchone()
    if old is not None:need(old[0]==claim.raw,"changed immutable terminal roll");return claim
    self.db.execute("INSERT INTO corrected_drop_claim_v1 VALUES(?,?,?,?,?,?,?,?,?)",(claim.id,terminal_sha,source["slot"],source["generation"],source["battle"],source["pokemon"],claim.owner,claim.raw,"held" if claim.items else "empty"))
   return claim
 def claim(self,ident):
  row=self.db.execute("SELECT terminal,slot,generation,battle,pokemon,owner,payload,state FROM corrected_drop_claim_v1 WHERE claim=?",(ident,)).fetchone()
  need(row is not None,"unknown immutable DROP claim")
  body=json.loads(row[6]);claim=self._claim(body["source"]);s=claim.body["source"];need(claim.id==ident and claim.raw==row[6] and (s["terminalSha"],s["slot"],s["generation"],s["battle"],s["pokemon"],claim.owner)==row[:6],"damaged immutable DROP outcome");return claim,row[7]
 def exact(self,g,claim):
  p=g.owner_plan;o=g.body;s=claim.body["source"];need((p.world,p.deployment,g.body["scope"]["runtime"])==(self.common.world,self.common.deployment,self.runtime) and p.owner==claim.owner and o["claim"]==claim.id and o["terminalSha"]==s["terminalSha"] and o["sourceSha"]==claim.body["sourceSha"] and o["bookSha"]==self.book.sha and o["policy"]==self.book.policy and all(o[k]==s[k]for k in ("family","species","realm","slot","generation","battle","pokemon")) and o["terminalSession"]==s["session"] and tuple(x["item"]for x in o["placements"])==claim.items,"DROP plan differs from immutable actual terminal roll")
 def reserve(self,raw):
  g=parse_plan(raw);p=g.owner_plan;claim,state=self.claim(g.body["claim"]);self.exact(g,claim);need(state=="held","empty or already delivered terminal")
  # Verify original source again. Current actor may have a NEW authenticated session, never reroll.
  need(self.stage(g.body["terminalSha"],p.observed)==claim,"actual selected terminal source changed")
  with self.txn():
   need(self.common.outstanding(p.owner)==(p,"reserved",None) and not self.common.death_held(p.owner),"exact common DROP reservation")
   need(self.claim(claim.id)==(claim,"held"),"drop outcome changed")
   need(self.host.independently_authorized_drop_plan(g,claim)is True and self.host.independently_authorized_drop_plan(g,claim)is True,"actual authenticated same owner and native capacity not independently verified")
   need(self.common.outstanding(p.owner)==(p,"reserved",None),"common DROP reserve changed")
   self.db.execute("INSERT INTO corrected_drop_attempt_v1(nonce,claim,owner,revision,plan,plan_sha,phase) VALUES(?,?,?,?,?,?,'reserved')",(p.nonce,claim.id,p.owner,p.revision,raw,p.intent))
  return g
 def row(self,g):
  p=g.owner_plan;row=self.db.execute("SELECT claim,owner,revision,plan,plan_sha,phase,receipt,receipt_tag,receipt_sha,native_file,committed_tick FROM corrected_drop_attempt_v1 WHERE nonce=?",(p.nonce,)).fetchone();need(row is not None and row[:5]==(g.body["claim"],p.owner,p.revision,g.raw,p.intent),"unreserved or changed DROP plan");return row
 def expire_unstarted(self,raw):
  g=parse_plan(raw);p=g.owner_plan;claim,state=self.claim(g.body["claim"]);self.exact(g,claim)
  with self.txn():
   need(self.row(g)[5]=="reserved" and state=="held","not unstarted DROP outcome");release=self.common.release_permit(p);need(release is not None and json.loads(release.payload).get("phase")=="EXPIRED","no independent unstarted expiry")
   self.db.execute("UPDATE corrected_drop_attempt_v1 SET phase='expired' WHERE nonce=?",(p.nonce,))
  return True
 def commit_native(self,raw,tag):
  r=parse_receipt(raw,tag,self.key);g=r.plan;p=g.owner_plan;claim,state=self.claim(g.body["claim"]);self.exact(g,claim);settlement=Settlement(p,r.receipt_sha,r.native_file,r.committed_tick)
  need(self.stage(g.body["terminalSha"],r.committed_tick)==claim,"actual terminal source changed before DROP commit")
  with self.txn():
   row=self.row(g)
   if row[5]=="committed":need(state=="committed" and row[6:]==(raw,tag,r.receipt_sha,r.native_file,r.committed_tick),"changed repeated native DROP receipt");return settlement
   current=self.common.outstanding(p.owner);need(row[5]=="reserved" and self.claim(claim.id)==(claim,"held") and current is not None and current[0]==p and current[1]in ("started","quarantined") and tick(current[2]) and current[2]<=r.committed_tick,"native DROP has no exact STARTED")
   need(self.host.independently_durable_drop_receipt(r,tag)is True and self.host.independently_durable_drop_receipt(r,tag)is True,"actual independently verified primary DROP save missing")
   self.db.execute("UPDATE corrected_drop_attempt_v1 SET phase='committed',receipt=?,receipt_tag=?,receipt_sha=?,native_file=?,committed_tick=? WHERE nonce=?",(raw,tag,r.receipt_sha,r.native_file,r.committed_tick,p.nonce));self.db.execute("UPDATE corrected_drop_claim_v1 SET state='committed' WHERE claim=?",(claim.id,))
  return settlement
 def local_receipt(self,nonce):
  row=self.db.execute("SELECT phase,receipt,receipt_tag,receipt_sha,native_file,committed_tick FROM corrected_drop_attempt_v1 WHERE nonce=?",(nonce,)).fetchone()
  if row is None or row[0]!="committed":return None
  r=parse_receipt(row[1],row[2],self.key);self.row(r.plan);claim,state=self.claim(r.plan.body["claim"]);self.exact(r.plan,claim);need(state=="committed" and r.plan.owner_plan.nonce==nonce and (r.receipt_sha,r.native_file,r.committed_tick)==row[3:],"changed exact native DROP committed outcome");return r
 def settled_receipt(self,nonce):
  r=self.local_receipt(nonce)
  if r is None:return None
  permit=self.common.release_permit(r.plan.owner_plan)
  if permit is None:return None
  need(permit.payload==canonical(dict(plan=r.plan.owner_plan.body(),phase="SETTLED",tick=r.committed_tick,receipt=r.receipt_sha)),"DROP local receipt differs from exact common settlement")
  claim,_=self.claim(r.plan.body["claim"])
  with self.terminal.j.txn():need(self._claim(self.terminal.source_locked(r.plan.body["terminalSha"],r.committed_tick))==claim,"settled DROP terminal source changed")
  return r
