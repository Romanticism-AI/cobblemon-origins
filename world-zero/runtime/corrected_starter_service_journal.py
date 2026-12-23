"""Distinct corrected starter FIELD_USE durable receipt. Native preflight,
actual native inventory+wear same-file custody and summary independently signed.
Never trusts constructed evidence without re-verifying both native wire records.
"""
from dataclasses import dataclass
from hashlib import sha256
from hmac import digest
from uuid import UUID
import json
from corrected_owner_fence import CorrectedOwnerFenceJournal, Plan, Settlement, DOMAIN, canonical, need, sh, tick, WOODLAND, GEOMETRY, PACKSET
from corrected_origin_journal import CorrectedOriginJournal, auth, hexuid, hashraw, POLICY, BASIS, PAIR, SOLO, PAID
PREFLIGHT="ORIGINS-STAGE33-CORRECTED-PAID-STARTER-PREFLIGHT-V1"
PLANNED="ORIGINS-STAGE33-CORRECTED-PAID-STARTER-PLANNED-PREFLIGHT-V2"
CUSTODY="ORIGINS-STAGE33-CORRECTED-PAID-STARTER-CUSTODY-V1"
MARK_KEYS={"scope","owner","session","nonce","prior","realm","role","grade","selected","toolSerial","toolSha","toolIssueSha","wearBefore","wearAfter","partSha","partIssueSha","beforeInv","afterInv","pointsBefore","talents","tick"}

def exact_scope(p):
    return dict(deployment=UUID(p.deployment).hex,world=UUID(p.world).hex,archive=GEOMETRY[WOODLAND],stage=WOODLAND,packset=PACKSET,policy=POLICY,geometryBasis=BASIS,pairSelection=PAIR,soloSelection=SOLO)

def restore(realm,grade):
    return {1:{0:9},2:{1:8,2:10,3:12},3:{1:10,2:12,3:12}}.get(realm,{}).get(grade,0)

def marker(p,m):
    need(type(p)is Plan and p.valid() and p.lane=="FIELD_USE" and p.stage==WOODLAND and type(m)is dict and set(m)==MARK_KEYS and m["scope"]==exact_scope(p),"wrong corrected starter service scope")
    need(all(hexuid(m[k]) for k in ("owner","session","nonce","toolSerial")) and len({m["owner"],m["session"],m["nonce"],m["toolSerial"],m["scope"]["deployment"],m["scope"]["world"]})==6 and (m["owner"],m["session"],m["nonce"])==(UUID(p.owner).hex,UUID(p.session).hex,UUID(p.nonce).hex),"wrong actual corrected service custody identity")
    need(all(type(m[k])is int for k in ("realm","role","grade","selected","wearBefore","wearAfter","pointsBefore","tick")) and 1<=m["realm"]<=3 and 1<=m["role"]<=6 and 0<=m["selected"]<=8 and restore(m["realm"],m["grade"])>0 and 0<=m["wearBefore"]<m["wearAfter"]<=12 and m["wearAfter"]==m["wearBefore"]+restore(m["realm"],m["grade"]) and m["pointsBefore"]==1 and type(m["talents"])is list and m["talents"]==[0,0,0,0] and all(type(x)is int for x in m["talents"]) and p.observed<=m["tick"]<=p.expires and m["tick"]-p.observed<=40,"wrong exact grade/tool wear/profile")
    need(all(sh(m[k]) for k in ("prior","toolSha","toolIssueSha","partSha","partIssueSha","beforeInv","afterInv")) and m["beforeInv"]!=m["afterInv"] and hashraw(canonical(m))==p.intent,"wrong exact native inventory/issue/intent")
    return m

@dataclass(frozen=True)
class ServiceEvidence:
    marker:dict
    receiptSha:str
    nativeFileSha:str
    custodyRaw:bytes
    custodyTag:bytes
    summaryRaw:bytes
    summaryTag:bytes

def verify_native_custody(p,custody_raw,custody_tag,summary_raw,summary_tag,custody_key,paid_key):
    need(type(custody_key)is bytes and len(custody_key)==32 and any(custody_key) and type(paid_key)is bytes and len(paid_key)==32 and any(paid_key) and custody_key!=paid_key,"independent native custody/summary keys")
    v=auth(custody_raw,custody_tag,custody_key,CUSTODY);need(set(v)=={"marker","markerSha","nativeFileSha","summarySha"} and sh(v["nativeFileSha"]),"wrong native same-file custody body")
    m=marker(p,v["marker"]);need(v["markerSha"]==p.intent and v["summarySha"]==hashraw(summary_raw),"native full custody/summary mismatch")
    q=auth(summary_raw,summary_tag,paid_key,PAID);expected=dict(scope=m["scope"],actor=m["owner"],session=m["session"],nonce=m["nonce"],priorRevision=4,priorDigest=m["prior"],receiptSha=p.intent,nativeFileSha=v["nativeFileSha"],inventoryBeforeSha=m["beforeInv"],inventoryAfterSha=m["afterInv"],realm=("articuno","zapdos","moltres")[m["realm"]-1],role=m["role"],xpBefore=2,xpAfter=3,levelBefore=2,levelAfter=3,routeBefore=3,routeAfter=4,pointsBefore=m["pointsBefore"],pointsAfter=m["pointsBefore"]+1,talents=m["talents"],savedTick=m["tick"])
    need(canonical(q)==canonical(expected),"wrong independently signed paid summary")
    return ServiceEvidence(m,p.intent,v["nativeFileSha"],custody_raw,custody_tag,summary_raw,summary_tag)

class CorrectedStarterServiceJournal:
    def __init__(self,shared,origin,acquisition,preview_key,custody_key,paid_key,host):
        need(type(shared)is CorrectedOwnerFenceJournal and type(origin)is CorrectedOriginJournal and origin.s is shared and shared.stage==WOODLAND and acquisition is not None and host is not None,"exact corrected source composition")
        keys=(preview_key,custody_key,paid_key)
        need(all(type(k)is bytes and len(k)==32 and any(k) for k in keys) and len(set(keys)|set(shared.keys.values())|{shared._coordinator,origin.observe_key,origin.save_key})==len(shared.keys)+6 and origin.paid_key==paid_key and not ({preview_key,custody_key,paid_key}&({origin.resume_key,origin.no_effect_key}-{None})),"distinct shared/native/origin keys and same paid summary pin")
        self.s=shared;self.origin=origin;self.acquisition=acquisition;self.preview_key=preview_key;self.custody_key=custody_key;self.paid_key=paid_key;self.host=host;self.db=shared.db
        with shared.txn():
            self.db.execute("CREATE TABLE IF NOT EXISTS corrected_starter_expired_v1(nonce TEXT PRIMARY KEY,owner TEXT NOT NULL,plan BLOB NOT NULL,marker BLOB NOT NULL,preview BLOB NOT NULL,previewTag BLOB NOT NULL)")
            self.db.execute("CREATE TABLE IF NOT EXISTS corrected_starter_service_v1(nonce TEXT PRIMARY KEY,owner TEXT NOT NULL UNIQUE,plan BLOB NOT NULL,marker BLOB NOT NULL,preview BLOB NOT NULL,previewTag BLOB NOT NULL,custody BLOB,custodyTag BLOB,summary BLOB,summaryTag BLOB,receiptSha TEXT UNIQUE,nativeFile TEXT UNIQUE)")
    def _custody(self,p,m):
        c=self.acquisition.service_custody(p.owner,m["partSha"]);return type(c)is dict and c.get("owner")==p.owner and c.get("realm")==m["realm"] and UUID(c["toolSerial"]).hex==m["toolSerial"] and c.get("toolUnitSHA")==m["toolSha"] and c.get("toolIssueSHA")==m["toolIssueSha"] and c.get("wearBefore")==m["wearBefore"] and c.get("partIssueSHA")==m["partIssueSha"]
    def _field(self,p,m):
        f=self.origin._head(p.owner);return f is not None and f["phase"]=="FIELD" and hashraw(canonical(f))==m["prior"] and f["realm"]==m["realm"] and f["role"]==m["role"] and f["points"]==m["pointsBefore"] and f["talents"]==m["talents"]
    def _row(self,p):
        row=self.db.execute("SELECT plan,marker,preview,previewTag,custody,custodyTag,summary,summaryTag,receiptSha,nativeFile FROM corrected_starter_service_v1 WHERE nonce=?",(p.nonce,)).fetchone();need(row is not None and row[0]==canonical(p.body()),"wrong exact service plan");return row
    def reserve(self,p,raw,tag,now):
        need(type(raw)is bytes and 0<len(raw)<=8192,"bounded native preflight required");domain=json.loads(raw)[0]
        if domain==PLANNED:
            preview=auth(raw,tag,self.preview_key,PLANNED);need(set(preview)=={"marker","observed"} and preview["observed"]==p.observed and type(preview["observed"])is int,"wrong actual planned preflight clock");m=marker(p,preview["marker"]);need(p.observed<m["tick"] and p.observed<=now<=m["tick"],"missed actual due before reservation")
        else:m=marker(p,auth(raw,tag,self.preview_key,PREFLIGHT));need(now==p.observed==m["tick"],"wrong same-tick preflight")
        need(self._field(p,m) and self._custody(p,m) and self._custody(p,m) and self.host.exact_native_starter_preflight(p,m,now) is True and self.host.exact_native_starter_preflight(p,m,now) is True,"actual FIELD and earned tool/material custody required")
        pt=digest(self.s.keys["FIELD_USE"],DOMAIN+b"PLAN\0"+canonical(p.body()),"sha256")
        with self.s.txn():
            self.s._auth(p,pt);permit=self.s._reserve(p,now);self.db.execute("INSERT INTO corrected_starter_service_v1(nonce,owner,plan,marker,preview,previewTag) VALUES(?,?,?,?,?,?)",(p.nonce,p.owner,canonical(p.body()),canonical(m),raw,tag));return permit
    def expire_unstarted(self,p,now):
        with self.s.txn():
            row=self._row(p);m=marker(p,json.loads(row[1]))
            pre=auth(row[2],row[3],self.preview_key,PLANNED)
            need(pre["observed"]==p.observed and canonical(pre["marker"])==row[1] and all(v is None for v in row[4:]),"exact unstarted planned starter source")
            if not self.s._expire(p,now):return None
            self.db.execute("INSERT INTO corrected_starter_expired_v1 VALUES(?,?,?,?,?,?)",(p.nonce,p.owner,*row[:4]))
            self.db.execute("DELETE FROM corrected_starter_service_v1 WHERE nonce=?",(p.nonce,))
        return self.s.release_permit(p)
    def start(self,p,now):
        row=self._row(p);m=marker(p,json.loads(row[1]));need(p.observed<=now<=m["tick"] and row[4] is None and self._field(p,m) and self._custody(p,m) and self._custody(p,m),"starter service custody drift before dispatch")
        pt=digest(self.s.keys["FIELD_USE"],DOMAIN+b"PLAN\0"+canonical(p.body()),"sha256")
        return self.s.start(p,pt,now)
    def commit_native(self,p,custody_raw,custody_tag,summary_raw,summary_tag):
        e=verify_native_custody(p,custody_raw,custody_tag,summary_raw,summary_tag,self.custody_key,self.paid_key);row=self._row(p)
        held=self.s._row(p);need(held[1] in ("started","quarantined") and tick(held[2]) and held[2]<=e.marker["tick"] and row[1]==canonical(e.marker),"different actual native starter service")
        if row[4] is not None:need(row[4:10]==(custody_raw,custody_tag,summary_raw,summary_tag,e.receiptSha,e.nativeFileSha),"different repeated starter service");return e
        # Acquisition ledger owns tool wear and part credit. It independently
        # re-verifies these same two actual signed native wire records, and
        # commits once. Crash before this lane commit is idempotently recoverable.
        self.acquisition.settle_starter_service(p,custody_raw,custody_tag,summary_raw,summary_tag,self.custody_key,self.paid_key)
        need(self.acquisition.durable_starter_service(p,e.receiptSha) is True and self.acquisition.durable_starter_service(p,e.receiptSha) is True,"corrected acquisition wear/part debit not independently committed")
        with self.s.txn():
            need(self._row(p)==row and self.s._row(p)[1] in ("started","quarantined"),"changed exact starter service dispatch")
            self.db.execute("UPDATE corrected_starter_service_v1 SET custody=?,custodyTag=?,summary=?,summaryTag=?,receiptSha=?,nativeFile=? WHERE nonce=?",(custody_raw,custody_tag,summary_raw,summary_tag,e.receiptSha,e.nativeFileSha,p.nonce))
        return e
    def durable_lane_commit(self,s):
        try:
            row=self._row(s.plan);e=verify_native_custody(s.plan,*row[4:8],self.custody_key,self.paid_key)
            return e.receiptSha==s.receipt==row[8] and e.nativeFileSha==s.native_file==row[9] and s.settled_tick>=e.marker["tick"] and self.acquisition.durable_starter_service(s.plan,e.receiptSha) is True
        except (ValueError,TypeError,KeyError):return False
    def settle(self,p,now):
        row=self._row(p);e=verify_native_custody(p,*row[4:8],self.custody_key,self.paid_key);s=Settlement(p,e.receiptSha,e.nativeFileSha,now);need(self.durable_lane_commit(s),"actual native starter service not independently durable")
        tag=digest(self.s.keys["FIELD_USE"],DOMAIN+b"SETTLE\0"+canonical(s.body()),"sha256");self.s.settle(s,tag);return self.s.release_permit(p)
    def independently_durable_paid_source(self,body,raw,tag):
        try:
            q=auth(raw,tag,self.paid_key,PAID);need(canonical(q)==canonical(body),"different actual paid summary")
            row=self.db.execute("SELECT plan FROM corrected_starter_service_v1 WHERE nonce=? AND receiptSha=?",(str(UUID(q["nonce"])),q["receiptSha"])).fetchone();need(row is not None,"unrecognized actual native service")
            plan=json.loads(row[0]);plan.pop("schema");p=Plan(**plan);self.s._scope(p);stored=self._row(p)
            need(stored[6:8]==(raw,tag) and self.s._row(p)[1]=="settled" and self.s.release_permit(p) is not None,"starter service not shared released")
            e=verify_native_custody(p,*stored[4:8],self.custody_key,self.paid_key)
            return self.acquisition.durable_starter_service(p,e.receiptSha) is True
        except (ValueError,TypeError,KeyError):return False
