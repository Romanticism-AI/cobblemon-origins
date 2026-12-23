"""Durable corrected Woodland origin lane. Native signed preflight, exact shared
STARTED before score mutation, actual native observation and same-file receipt.
No runtime transport, key generation or activation is supplied here."""
from hashlib import sha256
from hmac import digest, compare_digest
from uuid import UUID
import json
from corrected_owner_fence import (CorrectedOwnerFenceJournal,Plan,Settlement,WOODLAND,GEOMETRY,PACKSET,DOMAIN,canonical,need,sh,tick)
PREFLIGHT="ORIGINS-STAGE33-CORRECTED-PREFLIGHT-ORIGIN-V1"
PLANNED_CLASS="ORIGINS-STAGE33-CORRECTED-PLANNED-CLASS-PREFLIGHT-V2"
PLANNED_ROUTE="ORIGINS-STAGE33-CORRECTED-PLANNED-ROUTE-PREFLIGHT-V2"
PLANNED_GUARDIAN="ORIGINS-STAGE33-CORRECTED-PLANNED-GUARDIAN-PREFLIGHT-V1"
OBSERVED="ORIGINS-STAGE33-CORRECTED-OBSERVED-ORIGIN-V1"
DURABLE="ORIGINS-STAGE33-CORRECTED-DURABLE-ORIGIN-V1"
PAID="ORIGINS-STAGE33-CORRECTED-PAID-STARTER-SERVICE-V1"
RESUME="ORIGINS-STAGE33-CORRECTED-PAID-STARTER-RESUME-V1"
NO_EFFECT="ORIGINS-STAGE33-CORRECTED-ORIGIN-NO-EFFECT-V1"
POLICY="1250634fb849a9e41ca7d46e4f420842ab413078e124acc25d1b4fbc2a4f6296"
BASIS="cb094dbb983a16ec2381f7ba904d0d0c5e4965dca66744402ec6c1d7f3d4ee4e"
PAIR="ee966285b6d20f836d5dcadddf54b662158964a1f21cd4f612517b313c651af1"
SOLO="cdb955c8a9795a2ffd6d2b4ad89c040b34deb0c2667c0a81c058992cd80e4b09"
PHASES=("HOME","CLASS","MOUTH","FIELD","PAID")

def hexuid(x):
    try:return type(x)is str and UUID(x).hex==x and UUID(x).int!=0
    except (ValueError,TypeError):return False

def hashraw(x):return sha256(x).hexdigest()
def auth(raw,tag,key,domain):
    need(type(raw)is bytes and 0<len(raw)<=8192 and type(tag)is bytes and len(tag)==32 and compare_digest(tag,digest(key,raw,"sha256")),"unverified native origin signature")
    obj=json.loads(raw);need(type(obj)is list and len(obj)==2 and obj[0]==domain and type(obj[1])is dict and canonical(obj)==raw,"wrong native origin domain or bytes")
    return obj[1]

class CorrectedOriginJournal:
    def __init__(self,shared,observed_key,save_key,host,paid_key=None,resume_key=None,no_effect_key=None):
        need(type(shared)is CorrectedOwnerFenceJournal and shared.stage==WOODLAND and host is not None,"exact Woodland shared origin required")
        need(all(type(k)is bytes and len(k)==32 and any(k) for k in (observed_key,save_key)) and len({observed_key,save_key,*shared.keys.values(),shared._coordinator})==len(shared.keys)+3,"origin proof keys independent")
        need(paid_key is None or type(paid_key)is bytes and len(paid_key)==32 and any(paid_key) and paid_key not in {observed_key,save_key,*shared.keys.values(),shared._coordinator},"independent paid source key required")
        need(resume_key is None or type(resume_key)is bytes and len(resume_key)==32 and any(resume_key) and resume_key not in {observed_key,save_key,paid_key,*shared.keys.values(),shared._coordinator},"independent paid resume key required")
        need(no_effect_key is None or type(no_effect_key)is bytes and len(no_effect_key)==32 and any(no_effect_key) and no_effect_key not in {observed_key,save_key,paid_key,resume_key,*shared.keys.values(),shared._coordinator},"independent no-effect native key required")
        self.s=shared;self.db=shared.db;self.observe_key=observed_key;self.save_key=save_key;self.host=host;self.paid_key=paid_key;self.resume_key=resume_key;self.no_effect_key=no_effect_key
        self.scope=dict(deployment=UUID(shared.deployment).hex,world=UUID(shared.world).hex,archive=GEOMETRY[WOODLAND],stage=WOODLAND,packset=PACKSET,policy=POLICY,geometryBasis=BASIS,pairSelection=PAIR,soloSelection=SOLO)
        with shared.txn():
            self.db.execute("CREATE TABLE IF NOT EXISTS corrected_origin_v1(nonce TEXT PRIMARY KEY,owner TEXT NOT NULL,plan BLOB NOT NULL,marker BLOB NOT NULL,preflight BLOB NOT NULL,preflightTag BLOB NOT NULL,observed BLOB,observedTag BLOB,receipt BLOB,receiptTag BLOB,receiptSha TEXT UNIQUE)")
            self.db.execute("CREATE TABLE IF NOT EXISTS corrected_origin_paid_v1(nonce TEXT PRIMARY KEY,raw BLOB NOT NULL,tag BLOB NOT NULL,receiptSha TEXT NOT NULL UNIQUE)")
            self.db.execute("CREATE TABLE IF NOT EXISTS corrected_origin_paid_resume_v1(nonce TEXT PRIMARY KEY,raw BLOB NOT NULL,tag BLOB NOT NULL)")
            self.db.execute("CREATE TABLE IF NOT EXISTS corrected_origin_no_effect_v1(nonce TEXT PRIMARY KEY,raw BLOB NOT NULL,tag BLOB NOT NULL,receiptSha TEXT UNIQUE NOT NULL)")
    def marker(self,m):
        need(type(m)is dict and set(m)=={"scope","owner","session","phase","realm","role","xp","level","points","talents","revision","savedTick","previous","proof"} and m["scope"]==self.scope and hexuid(m["owner"]) and hexuid(m["session"]) and len({m["owner"],m["session"],self.scope["world"],self.scope["deployment"]})==4,"wrong corrected marker scope")
        need(m["phase"] in PHASES and all(type(m[k])is int for k in ("realm","role","xp","level","points","revision","savedTick")) and 1<=m["realm"]<=3 and tick(m["savedTick"]) and sh(m["proof"]),"wrong corrected marker shape")
        phase=PHASES.index(m["phase"]);tal=m["talents"]
        need(type(tal)is list and len(tal)==4 and all(type(x)is int and 0<=x<=2 for x in tal) and tal[1:]==[0,0,0] and m["xp"]==[0,0,1,2,3][phase] and m["level"]==[1,1,2,2,3][phase] and m["revision"]==phase+1 and m["points"]>=0 and m["points"]+sum(x!=0 for x in tal)==m["level"]-1,"wrong corrected profile progression")
        need((phase==0 and m["role"]==0 and m["previous"]=="none") or (phase>0 and 1<=m["role"]<=6 and sh(m["previous"])),"wrong phase lineage")
        return m
    def _row(self,p):
        row=self.db.execute("SELECT plan,marker,preflight,preflightTag,observed,observedTag,receipt,receiptTag,receiptSha FROM corrected_origin_v1 WHERE nonce=?",(p.nonce,)).fetchone()
        need(row is not None and row[0]==canonical(p.body()),"unknown exact origin plan");return row
    def _head(self,owner):
        row=self.db.execute("SELECT o.marker,o.plan FROM corrected_origin_v1 o JOIN owner_operation x ON o.nonce=x.nonce WHERE o.owner=? AND x.state='settled' AND o.receipt IS NOT NULL ORDER BY x.revision DESC LIMIT 1",(owner,)).fetchone()
        if row is None:return None
        plan=json.loads(row[1]);plan.pop("schema");p=Plan(**plan);self.s._scope(p);raw,tag=self.recover(p);body=auth(raw,tag,self.save_key,DURABLE)
        need(canonical(body["marker"])==row[0] and body["nativeProfileSha"]==p.intent,"changed actual settled origin head")
        return self.marker(body["marker"])
    def _lineage(self,m,old):
        if old is None:need(m["phase"]=="HOME","fresh HOME required");return
        need(m["revision"]==old["revision"]+1 and PHASES.index(m["phase"])==PHASES.index(old["phase"])+1 and m["owner"]==old["owner"] and m["realm"]==old["realm"] and m["savedTick"]>=old["savedTick"] and m["previous"]==hashraw(canonical(old)) and m["proof"]!=old["proof"],"wrong previous durable origin")
        need((m["phase"]=="CLASS" or m["role"]==old["role"]) and m["talents"]==old["talents"] and m["points"]==old["points"]+(1 if m["phase"] in ("MOUTH","PAID") else 0),"changed role/talent/pending points")
    def reserve(self,p,raw,tag,now):
        need(type(raw)is bytes and 0<len(raw)<=8192,"bounded actual origin preflight");domain=json.loads(raw)[0]
        if domain in (PLANNED_CLASS,PLANNED_ROUTE,PLANNED_GUARDIAN):
            pre=auth(raw,tag,self.observe_key,domain);need(set(pre)=={"marker","observed"} and type(pre["observed"])is int and pre["observed"]==p.observed,"wrong actual class planned clock")
            m=self.marker(pre["marker"]);need(((domain==PLANNED_CLASS and m["phase"]=="CLASS" and 1<=m["role"]<=5) or (domain==PLANNED_GUARDIAN and m["phase"]=="CLASS" and m["role"]==6) or (domain==PLANNED_ROUTE and m["phase"] in ("HOME","MOUTH","FIELD"))) and m["savedTick"]-p.observed==8 and p.observed<=now<=m["savedTick"]<=p.expires,"wrong planned actual class click/due")
        else:
            m=self.marker(auth(raw,tag,self.observe_key,PREFLIGHT));need(m["phase"]!="PAID" and p.observed==m["savedTick"]==now,"paid service needs independent actual source or exact same-tick preflight")
        self.s._scope(p);need(p.lane=="ORIGIN" and UUID(p.owner).hex==m["owner"] and UUID(p.session).hex==m["session"] and p.intent==hashraw(canonical(m)) and p.observed<=now<=m["savedTick"] and self.host.exact_native_preflight(m,p,now) is True and self.host.exact_native_preflight(m,p,now) is True,"wrong native preflight/plan")
        pt=digest(self.s.keys["ORIGIN"],DOMAIN+b"PLAN\0"+canonical(p.body()),"sha256")
        with self.s.txn():
            self._lineage(m,self._head(p.owner));self.s._auth(p,pt);permit=self.s._reserve(p,now)
            self.db.execute("INSERT INTO corrected_origin_v1(nonce,owner,plan,marker,preflight,preflightTag) VALUES(?,?,?,?,?,?)",(p.nonce,p.owner,canonical(p.body()),canonical(m),raw,tag))
            return permit
    def reserve_paid(self,p,observed,observed_tag,paid,paid_tag,now,resume=None,resume_tag=None):
        need(self.paid_key is not None,"corrected paid source disabled")
        m=self.marker(auth(observed,observed_tag,self.observe_key,OBSERVED));body=auth(paid,paid_tag,self.paid_key,PAID)
        need(m["phase"]=="PAID" and set(body)=={"scope","actor","session","nonce","priorRevision","priorDigest","receiptSha","nativeFileSha","inventoryBeforeSha","inventoryAfterSha","realm","role","xpBefore","xpAfter","levelBefore","levelAfter","routeBefore","routeAfter","pointsBefore","pointsAfter","talents","savedTick"},"wrong corrected actual paid source")
        need(body["scope"]==self.scope and body["actor"]==m["owner"] and hexuid(body["session"]) and hexuid(body["nonce"]) and body["nonce"] not in {m["owner"],m["session"],self.scope["world"],self.scope["deployment"],UUID(p.nonce).hex} and body["priorRevision"]==4 and body["priorDigest"]==m["previous"] and body["receiptSha"]==m["proof"] and body["realm"]==["articuno","zapdos","moltres"][m["realm"]-1] and body["role"]==m["role"] and body["talents"]==m["talents"] and body["pointsAfter"]==m["points"] and body["pointsBefore"]+1==m["points"] and [body[k] for k in ("xpBefore","xpAfter","levelBefore","levelAfter","routeBefore","routeAfter")]==[2,3,2,3,3,4] and tick(body["savedTick"]) and body["savedTick"]<=m["savedTick"] and all(sh(body[k]) for k in ("receiptSha","nativeFileSha","inventoryBeforeSha","inventoryAfterSha")) and body["inventoryBeforeSha"]!=body["inventoryAfterSha"],"wrong exact paid inventory/profile source")
        if body["session"]==m["session"]:
            need(resume is None and resume_tag is None and body["savedTick"]==m["savedTick"],"same session paid source needs original clock")
        else:
            need(self.resume_key is not None,"distinct authenticated resume disabled")
            r=auth(resume,resume_tag,self.resume_key,RESUME);expected=dict(scope=m["scope"],actor=m["owner"],sourceSession=body["session"],currentSession=m["session"],sourceReceiptSha=body["receiptSha"],nativeFileSha=body["nativeFileSha"],priorDigest=body["priorDigest"],savedTick=body["savedTick"],observed=m["savedTick"])
            need(canonical(r)==canonical(expected) and self.host.exact_paid_resume(r,now) is True and self.host.exact_paid_resume(r,now) is True,"wrong actual resumed actor/source")
        self.s._scope(p);need(p.lane=="ORIGIN" and UUID(p.owner).hex==m["owner"] and UUID(p.session).hex==m["session"] and p.intent==hashraw(canonical(m)) and m["savedTick"]<=p.observed==now and self.host.independently_durable_paid_source(body,paid,paid_tag) is True and self.host.independently_durable_paid_source(body,paid,paid_tag) is True,"actual paid source not independently durable")
        pt=digest(self.s.keys["ORIGIN"],DOMAIN+b"PLAN\0"+canonical(p.body()),"sha256")
        with self.s.txn():
            self._lineage(m,self._head(p.owner));self.s._auth(p,pt);permit=self.s._reserve(p,now)
            self.db.execute("INSERT INTO corrected_origin_v1(nonce,owner,plan,marker,preflight,preflightTag,observed,observedTag) VALUES(?,?,?,?,?,?,?,?)",(p.nonce,p.owner,canonical(p.body()),canonical(m),paid,paid_tag,observed,observed_tag))
            self.db.execute("INSERT INTO corrected_origin_paid_v1 VALUES(?,?,?,?)",(p.nonce,paid,paid_tag,body["receiptSha"]))
            if resume is not None:self.db.execute("INSERT INTO corrected_origin_paid_resume_v1 VALUES(?,?,?)",(p.nonce,resume,resume_tag))
            return permit
    def expire_planned(self,p,now):
        row=self._row(p);need(row[4] is None and row[6] is None and self.s._row(p)[1]=="reserved","only actual unstarted planned origin may expire")
        domain=json.loads(row[2])[0];need(domain in (PLANNED_CLASS,PLANNED_ROUTE,PLANNED_GUARDIAN),"not a planned native ingress")
        v=auth(row[2],row[3],self.observe_key,domain);need(canonical(v["marker"])==row[1] and v["observed"]==p.observed,"changed planned native ingress")
        if not self.s.expire(p,now):return None
        return self.s.release_permit(p)
    def start(self,p,now):
        pt=digest(self.s.keys["ORIGIN"],DOMAIN+b"PLAN\0"+canonical(p.body()),"sha256")
        with self.s.txn():
            row=self._row(p);m=self.marker(json.loads(row[1]));paid=m["phase"]=="PAID"
            need(row[6] is None and ((not paid and row[4] is None and p.observed<=now<=m["savedTick"]) or (paid and row[4] is not None and self.db.execute("SELECT 1 FROM corrected_origin_paid_v1 WHERE nonce=?",(p.nonce,)).fetchone() is not None and p.observed<=now<=p.expires)),"wrong pre-score or paid marker start")
            self.s._auth(p,pt);return self.s._start(p,now)
    def observe(self,p,raw,tag):
        m=self.marker(auth(raw,tag,self.observe_key,OBSERVED))
        with self.s.txn():
            row=self._row(p);shared=self.s._row(p)
            need(self.db.execute("SELECT 1 FROM corrected_origin_no_effect_v1 WHERE nonce=?",(p.nonce,)).fetchone() is None and shared[1]=="started" and tick(shared[2]) and p.observed<=shared[2]<=m["savedTick"] and row[1]==canonical(m) and hashraw(row[1])==p.intent,"native score observation without exact prior STARTED")
            if row[4] is not None:need(row[4:6]==(raw,tag),"different repeated native observation");return "replay"
            self.db.execute("UPDATE corrected_origin_v1 SET observed=?,observedTag=? WHERE nonce=?",(raw,tag,p.nonce));return "observed"
    def commit_native(self,p,raw,tag):
        body=auth(raw,tag,self.save_key,DURABLE);need(set(body)=={"marker","nativeProfileSha","nativeFileSha","actualWriteTick","originAttachment"} and body["originAttachment"]=="origins:corrected_origin_profile" and sh(body["nativeFileSha"]) and tick(body["actualWriteTick"]),"wrong same-file native origin receipt")
        m=self.marker(body["marker"]);need(body["nativeProfileSha"]==hashraw(canonical(m))==p.intent and p.observed<=body["actualWriteTick"]<=p.expires,"wrong durable origin receipt lineage/time")
        with self.s.txn():
            row=self._row(p);need(self.db.execute("SELECT 1 FROM corrected_origin_no_effect_v1 WHERE nonce=?",(p.nonce,)).fetchone() is None and self.s._row(p)[1] in ("started","quarantined") and row[1]==canonical(m) and row[4] is not None and self.marker(auth(row[4],row[5],self.observe_key,OBSERVED))==m,"missing exact native observed score transition")
            if row[6] is not None:need(row[6:9]==(raw,tag,hashraw(raw)),"different repeated native receipt");return "replay"
            self.db.execute("UPDATE corrected_origin_v1 SET receipt=?,receiptTag=?,receiptSha=? WHERE nonce=?",(raw,tag,hashraw(raw),p.nonce));return "committed"
    def _no_effect(self,p,raw,tag):
        need(self.no_effect_key is not None,"native no-effect route disabled");v=auth(raw,tag,self.no_effect_key,NO_EFFECT);row=self._row(p);m=self.marker(json.loads(row[1]))
        need(set(v)=={"scope","owner","session","intended","prior","due","observed","nativeFileSha","outcome"} and v["scope"]==self.scope and v["owner"]==m["owner"] and v["session"]==m["session"] and v["intended"]==p.intent==hashraw(row[1]) and v["prior"]==m["previous"] and v["due"]==m["savedTick"] and tick(v["observed"]) and v["observed"]>v["due"] and sh(v["nativeFileSha"]) and v["outcome"]=="NO_NATIVE_SCORE_DISPATCH" and row[4] is None and row[6] is None,"wrong native no-effect outcome")
        domain=json.loads(row[2])[0];need(domain in (PLANNED_CLASS,PLANNED_ROUTE,PLANNED_GUARDIAN),"no-effect only exact planned ingress")
        pre=auth(row[2],row[3],self.observe_key,domain);need(canonical(pre["marker"])==row[1] and pre["observed"]==p.observed,"changed original planned ingress")
        return v
    def commit_no_effect(self,p,raw,tag):
        v=self._no_effect(p,raw,tag)
        with self.s.txn():
            row=self._row(p);held=self.s._row(p);need(held[1] in ("started","quarantined") and tick(held[2]) and p.observed<=held[2]<=v["due"] and row[4] is None and row[6] is None,"native no-effect without actual prior STARTED")
            prior=self._head(p.owner);need(v["prior"]==("none" if prior is None else hashraw(canonical(prior))),"wrong unchanged actual origin head")
            old=self.db.execute("SELECT raw,tag,receiptSha FROM corrected_origin_no_effect_v1 WHERE nonce=?",(p.nonce,)).fetchone()
            if old is not None:need(old==(raw,tag,hashraw(raw)),"different repeated native no-effect");return "replay"
            self.db.execute("INSERT INTO corrected_origin_no_effect_v1 VALUES(?,?,?,?)",(p.nonce,raw,tag,hashraw(raw)));return "committed"
    def settle_no_effect(self,p,now):
        row=self.db.execute("SELECT raw,tag,receiptSha FROM corrected_origin_no_effect_v1 WHERE nonce=?",(p.nonce,)).fetchone();need(row is not None,"missing exact no-effect native file")
        v=self._no_effect(p,row[0],row[1]);s=Settlement(p,row[2],v["nativeFileSha"],now);need(self.durable_lane_commit(s),"no durable actual unchanged native file")
        tag=digest(self.s.keys["ORIGIN"],DOMAIN+b"SETTLE\0"+canonical(s.body()),"sha256");self.s.settle(s,tag);return self.s.release_permit(p)
    def durable_lane_commit(self,s):
        try:
            p=s.plan;row=self._row(p)
            if row[6] is None:
                no=self.db.execute("SELECT raw,tag,receiptSha FROM corrected_origin_no_effect_v1 WHERE nonce=?",(p.nonce,)).fetchone()
                if no is None:return False
                v=self._no_effect(p,no[0],no[1]);return s.receipt==no[2]==hashraw(no[0]) and s.native_file==v["nativeFileSha"] and s.settled_tick>=v["observed"]
            body=auth(row[6],row[7],self.save_key,DURABLE)
            if body["marker"]["phase"]=="PAID":
                paid=self.db.execute("SELECT raw,tag,receiptSha FROM corrected_origin_paid_v1 WHERE nonce=?",(p.nonce,)).fetchone()
                if self.paid_key is None or paid is None:return False
                source=auth(paid[0],paid[1],self.paid_key,PAID)
                actual_marker=body["marker"]
                if source["session"]!=actual_marker["session"]:
                    resume=self.db.execute("SELECT raw,tag FROM corrected_origin_paid_resume_v1 WHERE nonce=?",(p.nonce,)).fetchone()
                    if self.resume_key is None or resume is None:return False
                    r=auth(resume[0],resume[1],self.resume_key,RESUME)
                    if canonical(r)!=canonical(dict(scope=actual_marker["scope"],actor=actual_marker["owner"],sourceSession=source["session"],currentSession=actual_marker["session"],sourceReceiptSha=source["receiptSha"],nativeFileSha=source["nativeFileSha"],priorDigest=source["priorDigest"],savedTick=source["savedTick"],observed=actual_marker["savedTick"])):return False
                if source["receiptSha"]!=paid[2] or paid[2]!=body["marker"]["proof"] or row[2:4]!=paid[:2] or self.host.independently_durable_paid_source(source,paid[0],paid[1]) is not True or self.host.independently_durable_paid_source(source,paid[0],paid[1]) is not True:return False
            return s.receipt==row[8]==hashraw(row[6]) and s.native_file==body["nativeFileSha"] and s.settled_tick>=body["actualWriteTick"] and body["nativeProfileSha"]==p.intent and self.marker(body["marker"])==self.marker(auth(row[4],row[5],self.observe_key,OBSERVED))
        except (ValueError,TypeError,KeyError):return False
    def settle(self,p,now):
        row=self._row(p);body=auth(row[6],row[7],self.save_key,DURABLE);s=Settlement(p,row[8],body["nativeFileSha"],now)
        need(self.durable_lane_commit(s),"missing exact durable origin commit")
        tag=digest(self.s.keys["ORIGIN"],DOMAIN+b"SETTLE\0"+canonical(s.body()),"sha256")
        self.s.settle(s,tag);return self.s.release_permit(p)
    def recover(self,p):
        permit=self.s.release_permit(p);row=self._row(p)
        need(permit is not None and self.s._row(p)[1]=="settled" and row[6] is not None and row[8]==hashraw(row[6]),"no independently settled origin receipt")
        auth(row[6],row[7],self.save_key,DURABLE);return row[6],row[7]
