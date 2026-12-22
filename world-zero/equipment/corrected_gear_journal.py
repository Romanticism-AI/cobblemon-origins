"""Distinct Woodland corrected gear lane local journal; native receipt before common settlement.
No legacy DB adoption, native writer, runtime activation or user-facing actual gear grant.
"""
from dataclasses import dataclass
from pathlib import Path
from hashlib import sha256
from hmac import compare_digest,digest as hmac_digest
from contextlib import contextmanager
import json,os,sqlite3
from corrected_owner_fence import Plan,Settlement,WOODLAND,GEOMETRY,PACKSET,canonical,uid,sh,tick,need

SCHEMA="origins/corrected-woodland-gear-operation/1"
INDEX="9d03b41b544b30779969c0d8b13b87dd9ff84ec381475beed6bc67737b1170c0"
RECIPES="a42ec6cd10ea0a1a8707e5c62734cae93219e494b44ef0bb7789616402e83147"
DB_SCHEMA="origins/corrected-woodland-gear-journal/1"
SLOTS={"HEAD":"head","CHEST":"chest","LEGS":"legs","FEET":"feet","NECKLACE":"necklace","RING_1":"ring","RING_2":"ring","RELIC":"relic","WEAPON":"weapon","SHIELD":"shield"}
PHYSICAL={"HEAD":39,"CHEST":38,"LEGS":37,"FEET":36,"SHIELD":40}
MAX=2**63-1
def h(raw):return sha256(raw).hexdigest()
def integer(x,lo,hi):return type(x)is int and lo<=x<=hi

@dataclass(frozen=True)
class GearPlan:
    owner_plan:Plan
    body:dict
    raw:bytes
    title_fingerprint:str
    serial:str
    runtime:str

@dataclass(frozen=True)
class GearReceipt:
    plan:GearPlan
    raw:bytes
    receipt_sha:str
    native_file:str
    committed_tick:int

def parse_plan(raw):
    need(type(raw)is bytes and 1<=len(raw)<=8192,"invalid corrected gear plan length")
    try:o=json.loads(raw)
    except (ValueError,UnicodeError)as exc:raise ValueError("invalid corrected gear plan JSON")from exc
    need(type(o)is dict and canonical(o)==raw,"noncanonical corrected gear plan")
    lane=o.get("lane");keys={"schema","scope","lane","appearance","loadedVisualProfile","titleFingerprint","craft" if lane=="GEAR_CRAFT" else "move"}
    need(lane in ("GEAR","GEAR_CRAFT") and set(o)==keys and o["schema"]==SCHEMA and sh(o["titleFingerprint"]),"exact corrected gear plan schema")
    s=o["scope"];need(type(s)is dict and set(s)=={"owner","session","world","deployment","nonce","stage","geometry","packset","runtime","revision","observed","expires"} and s["stage"]==WOODLAND and s["geometry"]==GEOMETRY[WOODLAND] and s["packset"]==PACKSET and sh(s["runtime"]),"exact Woodland corrected scope")
    p=Plan(s["stage"],s["geometry"],s["packset"],s["world"],s["deployment"],s["owner"],s["session"],s["nonce"],lane,s["revision"],s["observed"],s["expires"],h(raw));need(p.valid(),"invalid corrected owner plan")
    loaded=o["loadedVisualProfile"];need(loaded=="none" or sh(loaded) and loaded!=PACKSET,"core packset is not visual profile")
    if lane=="GEAR_CRAFT":
        d=o["craft"];need(type(d)is dict and set(d)=={"item","realm","profession","rank","requestedGrade","actualGrade","outputSlot","serial","revision","tick","before","after","recipeIndex","outputFingerprint"},"exact corrected craft fields")
        serial=d["serial"];need(o["appearance"]in ("plain","complete_visual") and (o["appearance"]=="plain")== (loaded=="none") and d["realm"]in ("Articuno","Zapdos","Moltres") and type(d["item"])is str and d["item"].startswith("origins_equipment:"+d["realm"].lower()+"/") and d["profession"]in ("Artisan","Blacksmith") and integer(d["rank"],1,3) and integer(d["requestedGrade"],1,d["rank"]) and integer(d["actualGrade"],d["requestedGrade"],d["rank"]) and integer(d["outputSlot"],0,35) and d["recipeIndex"]==RECIPES and d["outputFingerprint"]==o["titleFingerprint"],"invalid corrected craft plan")
    else:
        d=o["move"];need(type(d)is dict and set(d)=={"slot","bag","selected","equip","instance","epoch","revision","tick","before","after"},"exact corrected move fields")
        serial=d["instance"];need(o["appearance"]=="title_move" and d["slot"]in SLOTS and integer(d["bag"],0,35) and integer(d["selected"],0,8) and type(d["equip"])is bool and integer(d["epoch"],1,MAX),"invalid corrected gear move")
        physical=d["selected"]if d["slot"]=="WEAPON" else PHYSICAL.get(d["slot"]);need(physical is None or physical!=d["bag"],"same physical destination")
    need(uid(serial) and serial not in (p.owner,p.session,p.world,p.deployment,p.nonce) and type(d["revision"])is int and d["revision"]==p.revision and type(d["tick"])is int and d["tick"]==p.observed and sh(d["before"]) and sh(d["after"]) and d["before"]!=d["after"],"invalid corrected receipt identity/conservation")
    return GearPlan(p,o,raw,o["titleFingerprint"],serial,s["runtime"])

def parse_receipt(raw,tag,key):
    need(type(raw)is bytes and 1<=len(raw)<=8192 and type(tag)is bytes and len(tag)==32 and type(key)is bytes and len(key)==32 and any(key) and compare_digest(tag,hmac_digest(key,(SCHEMA+"\0").encode("ascii")+raw,"sha256")),"unverified corrected native gear receipt")
    try:o=json.loads(raw)
    except (ValueError,UnicodeError)as exc:raise ValueError("invalid corrected gear receipt JSON")from exc
    need(type(o)is dict and canonical(o)==raw and "nativeFileSha"in o and "committedTick"in o,"noncanonical corrected receipt")
    native=o.pop("nativeFileSha");when=o.pop("committedTick");p=parse_plan(canonical(o));need(sh(native) and tick(when) and p.owner_plan.observed<=when<=p.owner_plan.expires and when-p.owner_plan.observed<=40,"invalid corrected save clock/file")
    return GearReceipt(p,raw,h(raw),native,when)


FRAME_SCHEMA="origins/corrected-woodland-gear-frame-debit/1"
def parse_frame_debit(raw,tag,key,receipt,recipes):
    need(type(raw)is bytes and 1<=len(raw)<=4096 and type(tag)is bytes and len(tag)==32 and type(key)is bytes and len(key)==32 and any(key) and compare_digest(tag,hmac_digest(key,(FRAME_SCHEMA+"\0").encode("ascii")+raw,"sha256")),"unverified native frame debit")
    try:o=json.loads(raw)
    except (ValueError,UnicodeError)as exc:raise ValueError("invalid frame debit JSON")from exc
    need(type(receipt)is GearReceipt and receipt.plan.owner_plan.lane=="GEAR_CRAFT" and recipes is not None and type(o)is dict and canonical(o)==raw and set(o)=={"schema","planSha","gearReceiptSha","nativeFileSha","committedTick","recipeIndex","item","realm","frame","frameCount","q1","q2","q3","common","commonCount"},"exact frame debit schema")
    d=receipt.plan.body["craft"];r=recipes.get(d["item"])
    need(r is not None and o["schema"]==FRAME_SCHEMA and o["planSha"]==receipt.plan.owner_plan.intent and o["gearReceiptSha"]==receipt.receipt_sha and o["nativeFileSha"]==receipt.native_file and type(o["committedTick"])is int and o["committedTick"]==receipt.committed_tick and o["recipeIndex"]==d["recipeIndex"]==RECIPES and o["item"]==d["item"]==r["identity"] and o["realm"]==d["realm"]==r["realm"] and d["profession"]==r["profession"] and o["frame"]==r["frame"] and type(o["frameCount"])is int and o["frameCount"]==r["frameCount"] and o["common"]==r["common"] and type(o["commonCount"])is int and o["commonCount"]==r["commonCount"],"frame debit differs from exact settled recipe/file")
    grades=[o["q"+str(q)] for q in (1,2,3)]
    need(all(integer(n,0,r["frameCount"]) for n in grades) and sum(grades)==r["frameCount"] and all(grades[q-1]==0 for q in range(1,d["requestedGrade"])) and min(min(q for q in (1,2,3) if grades[q-1]>0),d["rank"])==d["actualGrade"],"frame debit grade conservation")
    return o

class CorrectedGearJournal:
    """Local native receipt/title/binding ledger; owner fence remains held until common settle."""
    def __init__(self,path:Path,common,runtime:str,basic_index:bytes,receipt_key:bytes,host,recipe_index:bytes|None=None):
        need(isinstance(path,Path) and not path.is_symlink() and common is not None and common.stage==WOODLAND and common.geometry==GEOMETRY[WOODLAND] and common.packset==PACKSET and sh(runtime) and host is not None,"exact corrected Woodland gear deployment")
        need(type(basic_index)is bytes and h(basic_index)==INDEX and type(receipt_key)is bytes and len(receipt_key)==32 and any(receipt_key) and receipt_key not in common.keys.values() and receipt_key!=common._coordinator,"independent corrected receipt key and exact basic index")
        idx=json.loads(basic_index);need(not idx["nativeIssuance"] and len(idx["rows"])==126,"exact inactive basic catalog");self.index={r["identity"]:r for r in idx["rows"]};self.common=common;self.runtime=runtime;self.key=receipt_key;self.host=host
        self.signature=None;self.signature_required=False
        self.frame_recipes=None
        if recipe_index is not None:
            need(type(recipe_index)is bytes and h(recipe_index)==RECIPES,"exact native basic recipe index for frame debit")
            ri=json.loads(recipe_index);need(ri["schema"]=="origins/stage33-basic-craft-native-index/1" and ri["nativeIssue"] is False and len(ri["rows"])==126,"inactive exact frame recipes")
            self.frame_recipes={r["identity"]:r for r in ri["rows"]};need(set(self.frame_recipes)==set(self.index),"exact matching basic frame recipe roster")
        self.db=sqlite3.connect(path,isolation_level=None);self.db.execute("PRAGMA synchronous=EXTRA")
        try:
            with self.txn():
                self.db.execute("CREATE TABLE IF NOT EXISTS corrected_gear_meta_v1(schema TEXT,world TEXT,deployment TEXT,stage TEXT,geometry TEXT,packset TEXT,runtime TEXT)")
                scope=(DB_SCHEMA,common.world,common.deployment,WOODLAND,GEOMETRY[WOODLAND],PACKSET,runtime);rows=self.db.execute("SELECT * FROM corrected_gear_meta_v1").fetchall()
                if not rows:self.db.execute("INSERT INTO corrected_gear_meta_v1 VALUES(?,?,?,?,?,?,?)",scope)
                else:need(rows==[scope],"wrong corrected gear journal; no legacy DB migration")
                self.db.execute("""CREATE TABLE IF NOT EXISTS corrected_gear_operation_v1(
                    nonce TEXT PRIMARY KEY,owner TEXT NOT NULL,revision INTEGER NOT NULL,lane TEXT NOT NULL,serial TEXT NOT NULL,
                    plan BLOB NOT NULL,plan_sha TEXT NOT NULL UNIQUE,phase TEXT NOT NULL CHECK(phase IN ('reserved','committed','expired')),
                    receipt BLOB,receipt_tag BLOB,receipt_sha TEXT UNIQUE,native_file TEXT UNIQUE,committed_tick INTEGER)""")
                self.db.execute("CREATE UNIQUE INDEX IF NOT EXISTS corrected_gear_owner_revision_live_v1 ON corrected_gear_operation_v1(owner,revision) WHERE phase IN ('reserved','committed')")
                self.db.execute("CREATE UNIQUE INDEX IF NOT EXISTS corrected_gear_craft_serial_live_v1 ON corrected_gear_operation_v1(serial) WHERE lane='GEAR_CRAFT' AND phase IN ('reserved','committed')")
                self.db.execute("""CREATE TABLE IF NOT EXISTS corrected_gear_title_v1(
                    serial TEXT PRIMARY KEY,owner TEXT NOT NULL,item TEXT NOT NULL,epoch INTEGER NOT NULL,
                    fingerprint TEXT NOT NULL,appearance TEXT NOT NULL,grade INTEGER NOT NULL,slot_kind TEXT NOT NULL,
                    role_mask INTEGER NOT NULL,tier INTEGER NOT NULL,issued_nonce TEXT NOT NULL UNIQUE)""")
                self.db.execute("""CREATE TABLE IF NOT EXISTS corrected_gear_binding_v1(
                    owner TEXT NOT NULL,slot TEXT NOT NULL,serial TEXT NOT NULL UNIQUE,epoch INTEGER NOT NULL,
                    fingerprint TEXT NOT NULL,nonce TEXT NOT NULL UNIQUE,revision INTEGER NOT NULL,PRIMARY KEY(owner,slot))""")
                self.db.execute("""CREATE TABLE IF NOT EXISTS corrected_gear_frame_debit_v1(
                    nonce TEXT PRIMARY KEY,receipt_sha TEXT NOT NULL UNIQUE,raw BLOB NOT NULL,tag BLOB NOT NULL)""")
                self.db.execute("CREATE TABLE IF NOT EXISTS corrected_gear_frame_profile_v1(recipe_index TEXT PRIMARY KEY)")
                pinned=self.db.execute("SELECT recipe_index FROM corrected_gear_frame_profile_v1").fetchall()
                if pinned:need(pinned==[(RECIPES,)] and self.frame_recipes is not None,"corrected frame debit profile cannot downgrade or change")
                elif self.frame_recipes is not None:self.db.execute("INSERT INTO corrected_gear_frame_profile_v1 VALUES(?)",(RECIPES,))
                else:need(self.db.execute("SELECT count(*) FROM corrected_gear_frame_debit_v1").fetchone()==(0,),"orphan frame profile evidence")
            self.signature_required=self.db.execute("SELECT 1 FROM sqlite_master WHERE type='table' AND name='corrected_signature_profile_v1'").fetchone() is not None
            fd=os.open(path.parent.resolve(),os.O_RDONLY|os.O_DIRECTORY)
            try:os.fsync(fd)
            finally:os.close(fd)
        except BaseException:self.db.close();raise
    def attach_signature(self,signature):
        need(self.signature is None and signature.gear is self and signature.db is self.db,"exact same-file signature journal attachment")
        self.signature=signature;self.signature_required=True
    def close(self):self.db.close()
    @contextmanager
    def txn(self):
        self.db.execute("BEGIN IMMEDIATE")
        try:yield;self.db.execute("COMMIT")
        except BaseException:
            if self.db.in_transaction:self.db.execute("ROLLBACK")
            raise
    def _scope(self,g):
        need(not self.signature_required or self.signature is not None,"corrected signature profile may not silently downgrade")
        need(type(g)is GearPlan and parse_plan(g.raw)==g and g.runtime==self.runtime and g.owner_plan.world==self.common.world and g.owner_plan.deployment==self.common.deployment,"foreign corrected gear intent")
    def _open(self,g,states):
        p=g.owner_plan;current=self.common.outstanding(p.owner);need(current is not None and current[0]==p and current[1]in states,"exact common owner operation absent")
        return current
    def _row(self,g):
        p=g.owner_plan;row=self.db.execute("SELECT owner,revision,lane,plan,plan_sha,phase,receipt,receipt_tag,receipt_sha,native_file,committed_tick FROM corrected_gear_operation_v1 WHERE nonce=?",(p.nonce,)).fetchone()
        need(row is not None and row[:5]==(p.owner,p.revision,p.lane,g.raw,p.intent) and self.db.execute("SELECT serial FROM corrected_gear_operation_v1 WHERE nonce=?",(p.nonce,)).fetchone()==(g.serial,),"unreserved or changed corrected gear plan");return row
    def _current_title(self,g):
        d=g.body;owner=g.owner_plan.owner;row=self.db.execute("SELECT owner,item,epoch,fingerprint,appearance,grade,slot_kind,role_mask,tier,issued_nonce FROM corrected_gear_title_v1 WHERE serial=?",(g.serial,)).fetchone()
        if g.owner_plan.lane=="GEAR_CRAFT":
            need(row is None and d["craft"]["item"]in self.index and (self.signature is None or self.signature.no_live_serial(g.serial)),"serial already issued/claimed or absent exact basic item")
        else:
            m=d["move"];need(row is not None and row[0]==owner and row[2]==m["epoch"] and row[3]==g.title_fingerprint and row[6]==SLOTS[m["slot"]] and self.settled_title(g.serial)==row,"no exact settled corrected local title/fingerprint/slot; legacy title requires separate explicit admission")
            genesis=self.settled_receipt(row[-1]);need(genesis is not None and d["loadedVisualProfile"]==genesis.plan.body["loadedVisualProfile"],"loaded visual profile differs from corrected title genesis")
            bound=self.db.execute("SELECT serial,epoch,fingerprint FROM corrected_gear_binding_v1 WHERE owner=? AND slot=?",(owner,m["slot"])).fetchone()
            if m["equip"]:need(bound is None and self.db.execute("SELECT 1 FROM corrected_gear_binding_v1 WHERE serial=?",(g.serial,)).fetchone()is None,"occupied corrected binding")
            else:need(bound==(g.serial,m["epoch"],g.title_fingerprint),"stale corrected binding removal")
        return row
    def reserve(self,raw):
        g=parse_plan(raw);self._scope(g);p=g.owner_plan
        with self.txn():
            self._open(g,("reserved",));self._current_title(g)
            need(self.host.independently_authorized_corrected_gear_plan(g)is True and self.host.independently_authorized_corrected_gear_plan(g)is True,"no exact corrected paid craft or current title authority")
            need(self.common.outstanding(p.owner)==(p,"reserved",None),"common owner reservation changed")
            if self.signature is not None:need(self.signature.row_nonce_absent(p.nonce),"signature nonce already used")
            self.db.execute("INSERT INTO corrected_gear_operation_v1(nonce,owner,revision,lane,serial,plan,plan_sha,phase) VALUES(?,?,?,?,?,?,?,'reserved')",(p.nonce,p.owner,p.revision,p.lane,g.serial,g.raw,p.intent))
        return g
    def expire_unstarted(self,raw):
        g=parse_plan(raw);self._scope(g);p=g.owner_plan
        with self.txn():
            row=self._row(g);need(row[5]=="reserved","not an unstarted local reservation")
            permit=self.common.release_permit(p);need(permit is not None,"no independent common unstarted expiry")
            body=json.loads(permit.payload);need(body.get("phase")=="EXPIRED" and body.get("plan")==p.body(),"started or settled operation cannot expire locally")
            self.db.execute("UPDATE corrected_gear_operation_v1 SET phase='expired' WHERE nonce=?",(p.nonce,))
        return True
    def commit_native(self,raw,tag,frame_raw=None,frame_tag=None):
        r=parse_receipt(raw,tag,self.key);g=r.plan;self._scope(g);p=g.owner_plan;s=Settlement(p,r.receipt_sha,r.native_file,r.committed_tick)
        frame=None
        if p.lane=="GEAR_CRAFT" and self.frame_recipes is not None:
            frame=parse_frame_debit(frame_raw,frame_tag,self.key,r,self.frame_recipes)
        else:need(frame_raw is None and frame_tag is None,"frame debit on unsupported lane/profile")
        with self.txn():
            row=self._row(g)
            if row[5]=="committed":
                need(row[6:]==(r.raw,tag,r.receipt_sha,r.native_file,r.committed_tick),"changed repeat corrected gear commit")
                saved_frame=self.db.execute("SELECT receipt_sha,raw,tag FROM corrected_gear_frame_debit_v1 WHERE nonce=?",(p.nonce,)).fetchone()
                need(saved_frame==((r.receipt_sha,frame_raw,frame_tag) if frame is not None else None),"changed or missing repeat frame debit");return s
            need(row[5]=="reserved","invalid local receipt state");current=self._open(g,("started","quarantined"));need(tick(current[2]) and current[2]<=r.committed_tick,"native commit precedes frozen STARTED")
            need(self.host.independently_durable_corrected_gear_receipt(r,tag)is True and self.host.independently_durable_corrected_gear_receipt(r,tag)is True,"unverified independent primary native commit")
            self._current_title(g);d=g.body
            if p.lane=="GEAR_CRAFT":
                craft=d["craft"];item=self.index[craft["item"]]
                need(item["tier"]<=craft["rank"] and item["requiredLevel"]==1+(item["tier"]-1)*3,"canonical basic tier not earned")
                self.db.execute("INSERT INTO corrected_gear_title_v1 VALUES(?,?,?,?,?,?,?,?,?,?,?)",(g.serial,p.owner,craft["item"],1,g.title_fingerprint,d["appearance"],craft["actualGrade"],item["slot"],item["roleMask"],item["tier"],p.nonce))
            else:
                move=d["move"];prior=self.db.execute("SELECT serial,epoch,fingerprint FROM corrected_gear_binding_v1 WHERE owner=? AND slot=?",(p.owner,move["slot"])).fetchone()
                if move["equip"]:
                    need(prior is None and self.db.execute("SELECT 1 FROM corrected_gear_binding_v1 WHERE serial=?",(g.serial,)).fetchone()is None,"occupied corrected binding")
                    self.db.execute("INSERT INTO corrected_gear_binding_v1 VALUES(?,?,?,?,?,?,?)",(p.owner,move["slot"],g.serial,move["epoch"],g.title_fingerprint,p.nonce,p.revision))
                else:
                    need(prior==(g.serial,move["epoch"],g.title_fingerprint),"stale corrected binding removal")
                    self.db.execute("DELETE FROM corrected_gear_binding_v1 WHERE owner=? AND slot=?",(p.owner,move["slot"]))
            if self.signature is not None:need(self.signature.receipt_file_absent(r.receipt_sha,r.native_file),"native primary already used for signature")
            if frame is not None:self.db.execute("INSERT INTO corrected_gear_frame_debit_v1 VALUES(?,?,?,?)",(p.nonce,r.receipt_sha,frame_raw,frame_tag))
            self.db.execute("UPDATE corrected_gear_operation_v1 SET phase='committed',receipt=?,receipt_tag=?,receipt_sha=?,native_file=?,committed_tick=? WHERE nonce=?",(r.raw,tag,r.receipt_sha,r.native_file,r.committed_tick,p.nonce))
        return s
    def local_receipt(self,nonce):
        row=self.db.execute("SELECT phase,receipt,receipt_tag,receipt_sha,native_file,committed_tick FROM corrected_gear_operation_v1 WHERE nonce=?",(nonce,)).fetchone()
        if row is None:return self.signature.local_receipt(nonce) if self.signature is not None else None
        if row[0]!="committed":return None
        r=parse_receipt(row[1],row[2],self.key);self._scope(r.plan);self._row(r.plan);need(r.plan.owner_plan.nonce==nonce and (r.receipt_sha,r.native_file,r.committed_tick)==row[3:],"changed local native receipt")
        return r
    def settled_receipt(self,nonce):
        r=self.local_receipt(nonce)
        if r is None:return None
        permit=self.common.release_permit(r.plan.owner_plan)
        if permit is None:return None
        body=json.loads(permit.payload);need(body.get("phase")=="SETTLED" and body.get("receipt")==r.receipt_sha and body.get("plan")==r.plan.owner_plan.body() and body.get("tick")==r.committed_tick,"common fence not settled on exact local receipt")
        return r
    def settled_frame_debit(self,nonce):
        # Historical same-schema primary receipts have no grade evidence; never infer/migrate.
        if self.frame_recipes is None:return None
        r=self.settled_receipt(nonce)
        if r is None or r.plan.owner_plan.lane!="GEAR_CRAFT":return None
        row=self.db.execute("SELECT receipt_sha,raw,tag FROM corrected_gear_frame_debit_v1 WHERE nonce=?",(nonce,)).fetchone()
        if row is None:return None
        need(row[0]==r.receipt_sha,"frame debit primary receipt differs")
        return parse_frame_debit(row[1],row[2],self.key,r,self.frame_recipes)
    def settled_title(self,serial):
        row=self.db.execute("SELECT owner,item,epoch,fingerprint,appearance,grade,slot_kind,role_mask,tier,issued_nonce FROM corrected_gear_title_v1 WHERE serial=?",(serial,)).fetchone()
        if row is None:return None
        r=self.settled_receipt(row[-1])
        if r is None:return None
        if r.plan.owner_plan.lane=="SIGNATURE_CRAFT":
            need(self.signature is not None and r.plan.serial==serial and row==self.signature.title_row(r),"corrected signature title differs from exact settled genesis");return row
        d=r.plan.body;catalog=self.index.get(d.get("craft",{}).get("item"));need(catalog is not None and r.plan.serial==serial and r.plan.owner_plan.lane=="GEAR_CRAFT" and row==(r.plan.owner_plan.owner,d["craft"]["item"],1,r.plan.title_fingerprint,d["appearance"],d["craft"]["actualGrade"],catalog["slot"],catalog["roleMask"],catalog["tier"],r.plan.owner_plan.nonce),"corrected title differs from settled native genesis")
        return row
    def settled_binding(self,owner,slot):
        if self.common.outstanding(owner)is not None:return None
        row=self.db.execute("SELECT serial,epoch,fingerprint,nonce,revision FROM corrected_gear_binding_v1 WHERE owner=? AND slot=?",(owner,slot)).fetchone()
        if row is None:return None
        latest=self.db.execute("SELECT nonce,revision FROM corrected_gear_operation_v1 WHERE owner=? AND serial=? AND lane='GEAR' AND phase='committed' ORDER BY revision DESC LIMIT 1",(owner,row[0])).fetchone()
        need(latest==(row[3],row[4]),"stale binding replay after later corrected move")
        r=self.settled_receipt(row[3]);title=self.settled_title(row[0])
        if r is None or title is None:return None
        d=r.plan.body;need(r.plan.owner_plan.owner==owner and r.plan.owner_plan.lane=="GEAR" and d["move"]["equip"]is True and d["move"]["slot"]==slot and row==(r.plan.serial,d["move"]["epoch"],r.plan.title_fingerprint,r.plan.owner_plan.nonce,r.plan.owner_plan.revision) and title[0]==owner and title[2]==row[1] and title[3]==row[2] and d["loadedVisualProfile"]==self.settled_receipt(title[-1]).plan.body["loadedVisualProfile"],"corrected binding differs from exact settled native receipt/title")
        return row

def open_native_corrected_gear_journal(*_args,**_kwargs):raise PermissionError("no independently mounted corrected gear host")
