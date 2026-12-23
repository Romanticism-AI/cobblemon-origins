"""Durable same-DB corrected marked-only death hold, not a 40-tick ordinary writer.
No title creation, no grade/item mutation, no automatic expiry or recovery. Exact native
start and replacement HMACs plus independently observed prior primary/readback are required."""
from dataclasses import dataclass
from hashlib import sha256
from hmac import compare_digest,digest
import json
from corrected_owner_fence import CorrectedOwnerFenceJournal,WOODLAND,GEOMETRY,PACKSET,canonical,uid,sh,tick,need
from corrected_gear_journal import CorrectedGearJournal
from corrected_gear_reconnect import sign_reconnect

HOLD="origins/corrected-woodland-gear-death-hold/1"
RECEIPT="origins/corrected-woodland-gear-death-retention/1"
def h(raw):return sha256(raw).hexdigest()
def auth(raw,tag,key,domain):
    need(type(raw)is bytes and 1<=len(raw)<=32768 and type(tag)is bytes and len(tag)==32 and compare_digest(tag,digest(key,(domain+"\0").encode("ascii")+raw,"sha256")),"unverified native death proof")
    try:o=json.loads(raw)
    except (ValueError,UnicodeError)as exc:raise ValueError("invalid native death JSON")from exc
    need(type(o)is dict and canonical(o)==raw and o.get("schema")==domain,"noncanonical native death proof")
    return o

@dataclass(frozen=True)
class Hold:
    raw:bytes
    tag:bytes
    body:dict
    @property
    def nonce(self):return self.body["nonce"]
    @property
    def owner(self):return self.body["owner"]

@dataclass(frozen=True)
class DeathReceipt:
    raw:bytes
    tag:bytes
    body:dict
    @property
    def sha(self):return h(self.raw)

class CorrectedGearDeathJournal:
    def __init__(self,common,gear,reconnect_key,death_key,host):
        need(type(common)is CorrectedOwnerFenceJournal and type(gear)is CorrectedGearJournal and gear.common is common and common.stage==WOODLAND and common.geometry==GEOMETRY[WOODLAND] and common.packset==PACKSET and host is not None,"exact Woodland death deployment")
        forbidden=set(common.keys.values())|{common._coordinator,gear.key}
        need(all(type(k)is bytes and len(k)==32 and any(k) and k not in forbidden for k in (reconnect_key,death_key)) and reconnect_key!=death_key,"independent native death/reconnect authority")
        self.common,self.gear,self.reconnect,self.key,self.host=common,gear,reconnect_key,death_key,host
        need(common.db.execute("SELECT 1 FROM sqlite_master WHERE type='table' AND name='owner_death_hold'").fetchone()==(1,),"same-DB death barrier is not installed")
    def parse_hold(self,raw,tag):
        o=auth(raw,tag,self.key,HOLD)
        need(set(o)=={"schema","owner","session","nonce","revision","observed","scope","priorFileSha","beforeInventorySha","retainedInventorySha"},"exact death hold fields")
        s=o["scope"]
        need(type(s)is dict and set(s)=={"schema","owner","session","world","deployment","stage","geometry","packset","runtime","revision","observed","nativeFileSha","inventoryDigest","lastGearPlanSha","bindings","titles"},"exact prior native title scope")
        need(all(uid(o[k]) for k in ("owner","session","nonce")) and len({o["owner"],o["session"],o["nonce"],self.common.world,self.common.deployment})==5 and type(o["revision"])is int and o["revision"]>=0 and tick(o["observed"]) and all(sh(o[k])for k in ("priorFileSha","beforeInventorySha","retainedInventorySha")),"invalid native death hold identity")
        need(s["owner"]==o["owner"] and s["session"]==o["session"] and s["world"]==self.common.world and s["deployment"]==self.common.deployment and s["stage"]==self.common.stage and s["geometry"]==self.common.geometry and s["packset"]==self.common.packset and s["runtime"]==self.gear.runtime and type(s["revision"])is int and s["revision"]==o["revision"] and type(s["observed"])is int and s["observed"]==o["observed"] and s["nativeFileSha"]==o["priorFileSha"],"foreign native prior title evidence")
        return Hold(raw,tag,o)
    def head(self,owner):
        row=self.common.db.execute("SELECT revision,tick FROM owner_head WHERE owner=?",(owner,)).fetchone()
        return row if row is not None else (0,0)
    def check_prior(self,hold):
        o=hold.body;s=o["scope"];titles=s["titles"]
        need(type(titles)is list and 1<=len(titles)<=45 and all(type(t)is dict and set(t)=={"serial","epoch","fingerprint","receipt"} for t in titles),"actual prior marked titles required")
        actual=[{k:t[k] for k in ("serial","epoch","fingerprint")} for t in titles]
        checked=sign_reconnect(self.gear,o["owner"],o["session"],o["observed"],o["revision"],o["priorFileSha"],s["inventoryDigest"],s["lastGearPlanSha"],actual,self.reconnect)
        need(checked.raw==canonical(s),"independent prior native title/binding scope changed")
    def begin(self,raw,tag):
        hold=self.parse_hold(raw,tag);o=hold.body
        with self.common.txn():
            self.common._death_cache_verify()
            head=self.head(hold.owner)
            need(head[0]==o["revision"] and head[1]<=o["observed"] and self.common.outstanding(hold.owner)is None and not self.common.death_held(hold.owner),"unresolved owner operation or death hold")
            need(self.common.db.execute("SELECT 1 FROM owner_death_hold WHERE nonce=?",(hold.nonce,)).fetchone()is None and self.common.db.execute("SELECT 1 FROM owner_operation WHERE nonce=?",(hold.nonce,)).fetchone()is None,"death nonce already consumed")
            self.check_prior(hold)
            need(self.host.independently_authenticated_death_start(hold) is True and self.host.independently_authenticated_death_start(hold) is True,"actual dead actor/primary source not independently verified")
            need(self.head(hold.owner)==head and self.common.outstanding(hold.owner)is None,"owner state changed during death start")
            self.common.db.execute("INSERT INTO owner_death_hold(nonce,owner,session,revision,observed,phase,start,start_tag,start_sha) VALUES(?,?,?,?,?,'held',?,?,?)",(hold.nonce,hold.owner,o["session"],o["revision"],o["observed"],raw,tag,h(raw)))
            self.common._death_cache_write()
        return hold
    def row(self,nonce):
        return self.common.db.execute("SELECT owner,session,revision,observed,phase,start,start_tag,start_sha,receipt,receipt_tag,receipt_sha,native_file,committed_tick FROM owner_death_hold WHERE nonce=?",(nonce,)).fetchone()
    def checked_row(self,nonce):
        row=self.row(nonce)
        if row is None:return None
        hold=self.parse_hold(row[5],row[6]);o=hold.body
        need((hold.nonce,hold.owner,o["session"],o["revision"],o["observed"],h(hold.raw))==(nonce,*row[:4],row[7]),"changed native death hold record")
        return hold,row
    def durable(self,nonce,owner,session,revision):
        checked=self.checked_row(nonce)
        if checked is None:return False
        hold,row=checked
        return row[:3]==(owner,session,revision) and row[4] in ("held","quarantined") and self.head(owner)[0]==revision and self.common.outstanding(owner)is None and self.common.death_held(owner)
    def quarantine(self,nonce,owner):
        with self.common.txn():
            self.common._death_cache_verify()
            checked=self.checked_row(nonce);need(checked is not None and checked[0].owner==owner and checked[1][4] in ("held","quarantined"),"no exact held death")
            self.common.db.execute("UPDATE owner_death_hold SET phase='quarantined' WHERE nonce=?",(nonce,))
            self.common._death_cache_write()
        return True
    def parse_receipt(self,raw,tag,hold):
        o=auth(raw,tag,self.key,RECEIPT);p=hold.body
        need(set(o)=={"schema","owner","session","nonce","revision","observed","committedTick","scope","priorFileSha","startSha","beforeInventorySha","retainedInventorySha","replacementFileSha","replacementInventorySha","stockKeep"},"exact death receipt fields")
        need(all(o[k]==p[k] for k in ("owner","session","nonce","revision","observed","scope","priorFileSha","beforeInventorySha","retainedInventorySha")) and type(o["revision"])is int and type(o["observed"])is int and o["startSha"]==h(hold.raw) and tick(o["committedTick"]) and o["committedTick"]>=p["observed"] and type(o["stockKeep"])is bool and sh(o["replacementFileSha"]) and o["replacementFileSha"]!=p["priorFileSha"] and o["replacementInventorySha"]==p["beforeInventorySha" if o["stockKeep"] else "retainedInventorySha"],"wrong native death replacement/retained custody")
        return DeathReceipt(raw,tag,o)
    def commit(self,raw,tag):
        # Parse MAC before lookup, then require immutable prior hold and same-file receipt.
        o=auth(raw,tag,self.key,RECEIPT);need(uid(o.get("nonce")),"invalid death receipt nonce")
        with self.common.txn():
            self.common._death_cache_verify()
            checked=self.checked_row(o["nonce"]);need(checked is not None,"missing durable death hold");hold,row=checked
            r=self.parse_receipt(raw,tag,hold);o=r.body
            if row[4]=="settled":
                need(row[8:]==(raw,tag,r.sha,o["replacementFileSha"],o["committedTick"]),"changed repeat death settlement");return r
            need(row[4] in ("held","quarantined") and self.durable(hold.nonce,hold.owner,o["session"],o["revision"]),"wrong unresolved death hold")
            head=self.head(hold.owner);need(head[0]==o["revision"] and head[1]<=o["committedTick"],"death replacement precedes owner durable clock")
            self.check_prior(hold)
            need(self.host.independently_durable_death_replacement(hold,r) is True and self.host.independently_durable_death_replacement(hold,r) is True,"native replacement primary readback not independently durable")
            need(self.head(hold.owner)==head and self.common.outstanding(hold.owner)is None,"owner state changed during death settlement")
            self.common.db.execute("UPDATE owner_death_hold SET phase='settled',receipt=?,receipt_tag=?,receipt_sha=?,native_file=?,committed_tick=? WHERE nonce=?",(raw,tag,r.sha,o["replacementFileSha"],o["committedTick"],hold.nonce))
            # Same title and common owner revision; durable clock advances only.
            self.common.db.execute("UPDATE owner_head SET tick=? WHERE owner=?",(o["committedTick"],hold.owner))
            self.common._death_cache_write()
        return r
