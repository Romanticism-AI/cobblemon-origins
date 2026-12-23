"""Corrected signature paid pilot genesis in SAME gear title database.
Separate SIGNATURE_CRAFT common lane; no old paid escrow migration or guessed broad issuance."""
from dataclasses import dataclass
from hashlib import sha256
from hmac import compare_digest,digest
import json
from corrected_owner_fence import Plan,Settlement,WOODLAND,GEOMETRY,PACKSET,canonical,uid,sh,tick,need
from corrected_gear_journal import CorrectedGearJournal,integer
SCHEMA="origins/corrected-woodland-signature-craft/1"
APPEARANCE="complete_signature_visual"
INDEX="7ca80bf3f6f3a49fa826de954434e7ab9afc82a9e7c1e2d0c09c065343be3176"
RECIPES="b41211f14c88724d4622f5d5a24cd65e4e02a2b5dd60564264b4f18104b6389c"
LANE="SIGNATURE_CRAFT"
def h(raw):return sha256(raw).hexdigest()
@dataclass(frozen=True)
class Rule:
    recipe:str;item:str;family:str;species:str;realm:str;profession:str;slot:str;grade:int;level:int;rank:int;practice:int;debits:tuple
def rule(family,rare):
    if family=="F028":
        item="trackplate_greaves";lines=[("origins:drop_shared_glacial_shard",0,5 if rare else 12)]
        if rare:lines.append(("origins:drop_f028_scentstone_nodule",0,1))
        lines.extend((("material/frostpine_timber",1,2),("material/frostiron_ingot",1,1)))
        species="swinub";realm="Articuno";slot="feet";grade=1;level=3;rank=1;practice=0
    else:
        item="pursuit_horn";lines=[("origins:drop_f075_dusk_soot",0,4 if rare else 11)]
        if rare:lines.append(("origins:drop_f075_hollow_hornstone",0,1))
        lines.extend((("material/cistern_fitting",3,1),("material/blackglass_rivet",3,1)))
        species="houndour";realm="Moltres";slot="relic";grade=3;level=7;rank=3;practice=3
    recipe=f"origins:signature_workshop/v1/{family.lower()}/{item}/{'rare_substitution'if rare else 'common_only'}/q{grade}"
    return Rule(recipe,f"origins_signature:{family.lower()}/{item}",family,"cobblemon:"+species,realm,"Artisan",slot,grade,level,rank,practice,tuple(lines))
RULES={r.recipe:r for r in (rule("F028",False),rule("F028",True),rule("F075",False),rule("F075",True))}
@dataclass(frozen=True)
class SignaturePlan:
    owner_plan:Plan;body:dict;raw:bytes;title_fingerprint:str;serial:str;runtime:str
@dataclass(frozen=True)
class SignatureReceipt:
    plan:SignaturePlan;raw:bytes;receipt_sha:str;native_file:str;committed_tick:int
def parse_plan(raw):
    need(type(raw)is bytes and 1<=len(raw)<=16384,"invalid corrected signature plan length")
    try:o=json.loads(raw)
    except (ValueError,UnicodeError)as e:raise ValueError("invalid corrected signature JSON")from e
    need(type(o)is dict and canonical(o)==raw and set(o)=={"schema","scope","lane","appearance","loadedVisualProfile","titleFingerprint","craft"} and o["schema"]==SCHEMA and o["lane"]==LANE and o["appearance"]==APPEARANCE and sh(o["loadedVisualProfile"]) and o["loadedVisualProfile"]!=PACKSET and sh(o["titleFingerprint"]),"exact corrected signature plan")
    s=o["scope"];need(type(s)is dict and set(s)=={"owner","session","world","deployment","nonce","stage","geometry","packset","runtime","revision","observed","expires"} and s["stage"]==WOODLAND and s["geometry"]==GEOMETRY[WOODLAND] and s["packset"]==PACKSET and sh(s["runtime"]),"exact corrected signature scope")
    p=Plan(s["stage"],s["geometry"],s["packset"],s["world"],s["deployment"],s["owner"],s["session"],s["nonce"],LANE,s["revision"],s["observed"],s["expires"],h(raw));need(p.valid(),"invalid corrected signature owner plan")
    d=o["craft"];need(type(d)is dict and set(d)=={"recipe","item","family","species","realm","profession","grade","outputSlot","serial","specimen","profileSha","profileRevision","characterLevel","rank","paidPractice","before","after","recipeIndex","debits"},"exact signature craft fields")
    r=RULES.get(d["recipe"]);need(r is not None and (d["item"],d["family"],d["species"],d["realm"],d["profession"],d["grade"])==(r.item,r.family,r.species,r.realm,r.profession,r.grade) and type(d["grade"])is int and d["recipeIndex"]==RECIPES,"unimplemented or changed signature pilot route")
    ids=(p.owner,p.session,p.world,p.deployment,p.nonce,d["serial"],d["specimen"])
    need(all(uid(x)for x in ids) and len(set(ids))==len(ids) and sh(d["profileSha"]) and integer(d["profileRevision"],0,2**63-1) and integer(d["characterLevel"],r.level,10) and integer(d["rank"],r.rank,3) and integer(d["paidPractice"],r.practice,1000000) and integer(d["outputSlot"],0,35) and sh(d["before"]) and sh(d["after"]) and d["before"]!=d["after"],"invalid corrected signature authority/conservation")
    expected={(key,grade):units for key,grade,units in r.debits};got={};previous=-1
    need(type(d["debits"])is list and 1<=len(d["debits"])<=35,"exact signature debit list")
    for x in d["debits"]:
        need(type(x)is dict and set(x)=={"slot","key","grade","before","after"} and integer(x["slot"],0,35) and x["slot"]>previous and x["slot"]!=d["outputSlot"] and integer(x["grade"],0,3) and integer(x["before"],1,64) and integer(x["after"],0,x["before"]-1),"invalid exact native signature slot debit")
        previous=x["slot"];k=(x["key"],x["grade"]);need(k in expected,"foreign signature material");got[k]=got.get(k,0)+x["before"]-x["after"]
    need(got==expected,"signature material grade/unit conservation")
    return SignaturePlan(p,o,raw,o["titleFingerprint"],d["serial"],s["runtime"])
def parse_receipt(raw,tag,key):
    need(type(raw)is bytes and 1<=len(raw)<=16384 and type(tag)is bytes and len(tag)==32 and type(key)is bytes and len(key)==32 and any(key) and compare_digest(tag,digest(key,(SCHEMA+"\0").encode("ascii")+raw,"sha256")),"unverified signature native receipt")
    try:o=json.loads(raw)
    except (ValueError,UnicodeError)as e:raise ValueError("invalid native signature JSON")from e
    need(type(o)is dict and canonical(o)==raw and "nativeFileSha"in o and "committedTick"in o,"noncanonical signature native receipt")
    native=o.pop("nativeFileSha");when=o.pop("committedTick");p=parse_plan(canonical(o));need(sh(native) and tick(when) and p.owner_plan.observed<=when<=p.owner_plan.expires and when-p.owner_plan.observed<=40,"wrong signature native file/clock")
    return SignatureReceipt(p,raw,h(raw),native,when)
class CorrectedSignatureJournal:
    def __init__(self,gear:CorrectedGearJournal,index:bytes,key:bytes,host):
        need(type(gear)is CorrectedGearJournal and type(index)is bytes and h(index)==INDEX and type(key)is bytes and len(key)==32 and any(key) and key not in gear.common.keys.values() and key not in (gear.key,gear.common._coordinator) and host is not None,"independent exact corrected signature authority")
        source=json.loads(index);need(source["nativeIssuance"] is False and source["recipeSource"]==RECIPES and len(source["rows"])==106 and sum(r["detachedEligible"]for r in source["rows"])==79,"exact detached source roster")
        self.gear=gear;self.db=gear.db;self.common=gear.common;self.key=key;self.host=host;self.index={r["identity"]:r for r in source["rows"]}
        for r in RULES.values():
            row=self.index[r.item];need(row["detachedEligible"]is True and (row["family"],row["species"],row["slot"],row["role"])==(r.family,r.species,r.slot,"Hunter"),"pilot policy disagrees with exact signature carrier roster")
        with gear.txn():
            self.db.execute("CREATE TABLE IF NOT EXISTS corrected_signature_profile_v1(index_sha TEXT PRIMARY KEY,recipe_sha TEXT NOT NULL)")
            stored=self.db.execute("SELECT * FROM corrected_signature_profile_v1").fetchall()
            if stored:need(stored==[(INDEX,RECIPES)],"wrong exact corrected signature profile")
            else:self.db.execute("INSERT INTO corrected_signature_profile_v1 VALUES(?,?)",(INDEX,RECIPES))
            self.db.execute("""CREATE TABLE IF NOT EXISTS corrected_signature_operation_v1(
                nonce TEXT PRIMARY KEY,owner TEXT NOT NULL,revision INTEGER NOT NULL,serial TEXT NOT NULL,plan BLOB NOT NULL,plan_sha TEXT UNIQUE NOT NULL,
                phase TEXT NOT NULL CHECK(phase IN ('reserved','committed','expired')),receipt BLOB,receipt_tag BLOB,receipt_sha TEXT UNIQUE,native_file TEXT UNIQUE,committed_tick INTEGER)""")
            self.db.execute("CREATE UNIQUE INDEX IF NOT EXISTS corrected_signature_live_serial_v1 ON corrected_signature_operation_v1(serial) WHERE phase IN ('reserved','committed')")
            self.db.execute("CREATE UNIQUE INDEX IF NOT EXISTS corrected_signature_live_owner_revision_v1 ON corrected_signature_operation_v1(owner,revision) WHERE phase IN ('reserved','committed')")
        gear.attach_signature(self)
    def scope(self,g):
        need(type(g)is SignaturePlan and parse_plan(g.raw)==g and g.runtime==self.gear.runtime and g.owner_plan.world==self.common.world and g.owner_plan.deployment==self.common.deployment,"foreign signature plan")
    def row_nonce_absent(self,nonce):return self.db.execute("SELECT 1 FROM corrected_signature_operation_v1 WHERE nonce=?",(nonce,)).fetchone()is None
    def receipt_file_absent(self,receipt,file):return self.db.execute("SELECT 1 FROM corrected_signature_operation_v1 WHERE receipt_sha=? OR native_file=?",(receipt,file)).fetchone()is None
    def no_live_serial(self,serial):
        return self.db.execute("SELECT 1 FROM corrected_signature_operation_v1 WHERE serial=? AND phase IN ('reserved','committed')",(serial,)).fetchone()is None
    def row(self,g):
        p=g.owner_plan;row=self.db.execute("SELECT owner,revision,serial,plan,plan_sha,phase,receipt,receipt_tag,receipt_sha,native_file,committed_tick FROM corrected_signature_operation_v1 WHERE nonce=?",(p.nonce,)).fetchone()
        need(row is not None and row[:5]==(p.owner,p.revision,g.serial,g.raw,p.intent),"unreserved or changed corrected signature");return row
    def current(self,g):
        need(self.db.execute("SELECT 1 FROM corrected_gear_title_v1 WHERE serial=?",(g.serial,)).fetchone()is None and self.db.execute("SELECT 1 FROM corrected_gear_operation_v1 WHERE serial=? AND lane='GEAR_CRAFT' AND phase IN ('reserved','committed')",(g.serial,)).fetchone()is None,"signature serial already claimed by ordinary or titled output")
    def reserve(self,raw):
        g=parse_plan(raw);self.scope(g);p=g.owner_plan
        with self.gear.txn():
            need(self.common.outstanding(p.owner)==(p,"reserved",None) and not self.common.death_held(p.owner),"exact unstarted common signature reservation")
            self.current(g);need(self.no_live_serial(g.serial) and self.db.execute("SELECT 1 FROM corrected_gear_operation_v1 WHERE nonce=?",(p.nonce,)).fetchone()is None,"duplicate signature serial or nonce")
            need(self.host.independently_authorized_signature_plan(g)is True and self.host.independently_authorized_signature_plan(g)is True,"exact native signature credit/affinity/visual authority not present")
            need(self.common.outstanding(p.owner)==(p,"reserved",None),"common signature reservation changed")
            self.db.execute("INSERT INTO corrected_signature_operation_v1(nonce,owner,revision,serial,plan,plan_sha,phase) VALUES(?,?,?,?,?,?,'reserved')",(p.nonce,p.owner,p.revision,g.serial,g.raw,p.intent))
        return g
    def expire_unstarted(self,raw):
        g=parse_plan(raw);self.scope(g);p=g.owner_plan
        with self.gear.txn():
            need(self.row(g)[5]=="reserved","not unstarted signature")
            permit=self.common.release_permit(p);need(permit is not None and json.loads(permit.payload).get("phase")=="EXPIRED","no exact common unstarted expiry")
            self.db.execute("UPDATE corrected_signature_operation_v1 SET phase='expired' WHERE nonce=?",(p.nonce,))
        return True
    def title_row(self,r):
        d=r.plan.body["craft"];rule=RULES[d["recipe"]];p=r.plan.owner_plan
        return (p.owner,rule.item,1,r.plan.title_fingerprint,APPEARANCE,rule.grade,rule.slot,4,rule.grade,p.nonce)
    def commit_native(self,raw,tag):
        r=parse_receipt(raw,tag,self.key);g=r.plan;self.scope(g);p=g.owner_plan;settlement=Settlement(p,r.receipt_sha,r.native_file,r.committed_tick)
        with self.gear.txn():
            row=self.row(g)
            if row[5]=="committed":
                need(row[6:]==(raw,tag,r.receipt_sha,r.native_file,r.committed_tick),"changed repeat signature receipt");return settlement
            current=self.common.outstanding(p.owner);need(row[5]=="reserved" and current is not None and current[0]==p and current[1]in ("started","quarantined") and tick(current[2]) and current[2]<=r.committed_tick,"no exact signature native STARTED")
            need(self.host.independently_durable_signature_receipt(r,tag)is True and self.host.independently_durable_signature_receipt(r,tag)is True,"independent actual signature primary save not durable")
            self.current(g);need(self.db.execute("SELECT 1 FROM corrected_gear_operation_v1 WHERE receipt_sha=? OR native_file=?",(r.receipt_sha,r.native_file)).fetchone()is None,"native primary already used for basic gear")
            self.db.execute("INSERT INTO corrected_gear_title_v1 VALUES(?,?,?,?,?,?,?,?,?,?,?)",(g.serial,*self.title_row(r)))
            self.db.execute("UPDATE corrected_signature_operation_v1 SET phase='committed',receipt=?,receipt_tag=?,receipt_sha=?,native_file=?,committed_tick=? WHERE nonce=?",(raw,tag,r.receipt_sha,r.native_file,r.committed_tick,p.nonce))
        return settlement
    def local_receipt(self,nonce):
        row=self.db.execute("SELECT phase,receipt,receipt_tag,receipt_sha,native_file,committed_tick FROM corrected_signature_operation_v1 WHERE nonce=?",(nonce,)).fetchone()
        if row is None or row[0]!="committed":return None
        r=parse_receipt(row[1],row[2],self.key);self.scope(r.plan);self.row(r.plan);need(r.plan.owner_plan.nonce==nonce and (r.receipt_sha,r.native_file,r.committed_tick)==row[3:],"changed signature primary receipt");return r
    def committed_operations(self,owner):
        return self.db.execute("SELECT nonce,revision FROM corrected_signature_operation_v1 WHERE owner=? AND phase='committed' ORDER BY revision",(owner,)).fetchall()
