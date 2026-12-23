"""OFF/private corrected origin worker. Native presence/freeze acknowledgements
are boot-bound, exact owner/session/intent, and independently signed; an origin
proposal alone cannot grant STARTED. All ledger writes run off native thread."""
import json
from uuid import UUID, uuid4
from hmac import digest, compare_digest
from corrected_owner_fence import Plan, Settlement, canonical, need, tick
from corrected_origin_journal import auth, hashraw, PLANNED_CLASS, PLANNED_ROUTE, PLANNED_GUARDIAN, OBSERVED, DURABLE, NO_EFFECT, RESUME
from corrected_starter_service_journal import PLANNED as STARTER_PLANNED, marker as starter_marker

ACK="ORIGINS-CORRECTED-ORIGIN-NATIVE-ACK-V1"

class CorrectedOriginWorker:
    def __init__(self, origin, starter, ack_key, boot):
        self.origin=origin; self.starter=starter; self.s=origin.s
        need(starter.s is self.s and starter.origin is origin and isinstance(boot,UUID) and boot.int and
             str(boot) not in (self.s.world,self.s.deployment),"exact shared origin/starter boot")
        keys={*self.s.keys.values(),self.s._coordinator,origin.observe_key,origin.save_key,origin.no_effect_key,
              origin.paid_key,origin.resume_key,starter.preview_key,starter.custody_key}
        need(type(ack_key)is bytes and len(ack_key)==32 and any(ack_key) and ack_key not in keys,"distinct native ACK key")
        self.key=ack_key;self.boot=boot.hex;self.current={};self.resumes={}
    def ingest_ack(self,raw,tag):
        a=auth(raw,tag,self.key,ACK)
        need(set(a)=={"scope","boot","owner","session","phase","intent","nonce","tick","fresh"}
             and a["scope"]==self.origin.scope and a["boot"]==self.boot and a["phase"] in ("ADMISSION","PREFLIGHT","RESERVED","READBACK","UNSTARTED")
             and tick(a["tick"]) and type(a["fresh"])is bool,"wrong native ACK")
        owner=str(UUID(a["owner"]));session=str(UUID(a["session"]));need(UUID(owner).hex==a["owner"] and UUID(session).hex==a["session"] and owner!=session,"wrong native identity")
        need(type(a["intent"])is str and len(a["intent"])==64 and all(c in "0123456789abcdef" for c in a["intent"]),"wrong intent")
        need(a["nonce"]=="none" if a["phase"] in ("ADMISSION","PREFLIGHT") else UUID(a["nonce"]).hex==a["nonce"],"wrong phase nonce")
        key=(owner,a["phase"],a["intent"]);old=self.current.get(key)
        need(old is None or a["tick"]>=old["tick"] and (a["tick"]>old["tick"] or a==old),"regressed native ACK")
        need(len(self.current)<4096 or key in self.current,"native ACK cache capacity");self.current[key]=a
        return a
    def _exact(self,p,phase,now):
        a=self.current.get((p.owner,phase,p.intent))
        return a if a and a["session"]==UUID(p.session).hex and a["tick"]==now and (a["nonce"]=="none" if phase=="PREFLIGHT" else a["nonce"]==UUID(p.nonce).hex) else None
    def current_authenticated(self,p,now):
        return self._exact(p,"PREFLIGHT",now) is not None or self._exact(p,"RESERVED",now) is not None
    def exclusive_native_freeze(self,p,now):return self._exact(p,"RESERVED",now) is not None
    def no_native_dispatch(self,p):
        a=self.current.get((p.owner,"UNSTARTED",p.intent))
        return a is not None and a["session"]==UUID(p.session).hex and a["nonce"]==UUID(p.nonce).hex and a["tick"]>p.expires
    def exact_native_preflight(self,m,p,now):
        a=self._exact(p,"PREFLIGHT",now)
        return a is not None and hashraw(canonical(m))==p.intent and (m["phase"]!="HOME" or a["fresh"] and any(r["owner"]==p.owner and r["session"]==p.session and r["fresh"] for r in self.admission_rows(now)))
    def exact_native_starter_preflight(self,p,m,now):return self._exact(p,"PREFLIGHT",now) is not None and hashraw(canonical(m))==p.intent
    def ingest_resume(self,raw,tag):
        need(self.origin.resume_key is not None,"distinct actual resume source disabled")
        r=auth(raw,tag,self.origin.resume_key,RESUME)
        need(r["scope"]==self.origin.scope and type(r["observed"])is int,"exact resume scope")
        need(self.exact_paid_resume(r,r["observed"]),"missing exact current native resume ACK")
        k=(r["actor"],r["currentSession"],r["sourceReceiptSha"],r["observed"]);old=self.resumes.get(k)
        need((old is None or old==(raw,tag)) and (len(self.resumes)<256 or old is not None),"changed or excessive actual resume source");self.resumes[k]=(raw,tag)
    def exact_paid_resume(self,r,now):
        return r["scope"]==self.origin.scope and r["observed"]<=now and any(a["owner"]==r["actor"] and a["session"]==r["currentSession"] and a["tick"]==r["observed"] and a["phase"]=="PREFLIGHT" for a in self.current.values())
    def independently_durable_paid_source(self,*args):return self.starter.independently_durable_paid_source(*args)
    def independently_durable_lane_commit(self,s):
        if s.plan.lane=="ORIGIN":return self.origin.durable_lane_commit(s)
        if s.plan.lane=="FIELD_USE":return self.starter.durable_lane_commit(s)
        return False
    def _plan(self,m,lane,observed,due,nonce):
        owner=str(UUID(m["owner"]));session=str(UUID(m["session"]))
        # Shared revision authority comes only from durable coordinator head.
        row=self.s.db.execute("SELECT revision FROM owner_head WHERE owner=?",(owner,)).fetchone()
        return Plan(self.s.stage,self.s.geometry,self.s.packset,self.s.world,self.s.deployment,owner,session,nonce,lane,1 if row is None else row[0]+1,observed,due,hashraw(canonical(m)))
    def reserve(self,raw,tag,now):
        domain=json.loads(raw)[0]
        if domain in (PLANNED_CLASS,PLANNED_ROUTE,PLANNED_GUARDIAN):
            b=auth(raw,tag,self.origin.observe_key,domain);m=self.origin.marker(b["marker"]);p=self._plan(m,"ORIGIN",b["observed"],m["savedTick"]+20,str(uuid4()))
            return p,self.origin.reserve(p,raw,tag,now)
        if domain==OBSERVED:
            m=self.origin.marker(auth(raw,tag,self.origin.observe_key,OBSERVED));need(m["phase"]=="PAID","only paid observed source may reserve")
            owner=str(UUID(m["owner"]));r=self.s.db.execute("SELECT plan FROM corrected_starter_service_v1 WHERE owner=?",(owner,)).fetchone();need(r is not None,"no exact paid service")
            v=json.loads(r[0]);v.pop("schema");stored=self.starter._row(Plan(**v));actual=auth(stored[6],stored[7],self.starter.paid_key,"ORIGINS-STAGE33-CORRECTED-PAID-STARTER-SERVICE-V1")
            p=self._plan(m,"ORIGIN",now,now+40,str(uuid4()));need(self._exact(p,"PREFLIGHT",now) is not None,"missing actual paid native observation ACK")
            if actual["session"]!=m["session"]:
                resume=self.resumes.get((m["owner"],m["session"],m["proof"],m["savedTick"]));need(resume is not None,"actual distinct resume proof unavailable")
                return p,self.origin.reserve_paid(p,raw,tag,stored[6],stored[7],now,*resume)
            return p,self.origin.reserve_paid(p,raw,tag,stored[6],stored[7],now)
        need(domain==STARTER_PLANNED,"only planned source supported")
        b=auth(raw,tag,self.starter.preview_key,domain);m=b["marker"];p=self._plan(m,"FIELD_USE",b["observed"],m["tick"]+20,str(UUID(m["nonce"])));starter_marker(p,m)
        return p,self.starter.reserve(p,raw,tag,now)
    def start(self,p,now):
        need(self.exclusive_native_freeze(p,now),"missing actual native RESERVED ACK")
        if p.lane=="ORIGIN":return self.origin.start(p,now)
        need(p.lane=="FIELD_USE","not starter");return self.starter.start(p,now)
    def observe(self,p,raw,tag):
        return self.origin.observe(p,raw,tag)
    def commit_origin(self,p,raw,tag,now):
        need(self._exact(p,"READBACK",now) is not None,"actual readback not acknowledged")
        if json.loads(raw)[0]==NO_EFFECT:
            self.origin.commit_no_effect(p,raw,tag);return self.origin.settle_no_effect(p,now)
        self.origin.commit_native(p,raw,tag);return self.origin.settle(p,now)
    def commit_starter(self,p,custody,custody_tag,summary,summary_tag,now):
        need(self._exact(p,"READBACK",now) is not None,"actual readback not acknowledged")
        self.starter.commit_native(p,custody,custody_tag,summary,summary_tag);return self.starter.settle(p,now)

    def admission_rows(self,now):
        """Only exact currently authenticated native presence and durable ledger sources.
        Intended for externally signed, boot-bound complete worker control cache."""
        import base64
        from corrected_owner_fence import Refused
        def wire(raw,tag):return dict(raw=base64.b64encode(raw).decode("ascii"),tag=tag.hex())
        rows=[]
        for (owner,phase,_),a in self.current.items():
            if phase!="ADMISSION" or not 0<=now-a["tick"]<=20:continue
            head=self.origin._head(owner)
            head_revision=self.s.db.execute("SELECT revision FROM owner_head WHERE owner=?",(owner,)).fetchone()
            outstanding=self.s.outstanding(owner)
            home_pending=False;empty_history=True
            if head is None and outstanding and outstanding[0].lane=="ORIGIN" and outstanding[0].session==str(UUID(a["session"])):
                saved=self.origin._row(outstanding[0]);home_pending=self.origin.marker(json.loads(saved[1]))["phase"]=="HOME"
            if head is None:
                for historical,state,settlement in self.s.db.execute("SELECT plan,state,receipt FROM owner_operation WHERE owner=? ORDER BY revision",(owner,)):
                    b=json.loads(historical);b.pop("schema");old=Plan(**b)
                    if old.lane!="ORIGIN":empty_history=False;break
                    if outstanding and old==outstanding[0] and home_pending:continue
                    if state=="expired" and self.s.release_permit(old) is not None:continue
                    if state=="settled" and self.s.release_permit(old) is not None:
                        v=json.loads(settlement);proof=Settlement(old,v["receipt"],v["nativeFile"],v["settledTick"])
                        if self.origin.durable_lane_commit(proof) and self.origin._row(old)[6] is None:continue
                    empty_history=False;break
            fresh=a["fresh"] and head is None and empty_history and (outstanding is None or home_pending)
            self.s._cache_head_verify()
            all_ops=self.s.db.execute("SELECT plan,state FROM owner_operation WHERE owner=? ORDER BY revision",(owner,)).fetchall()
            settled_revisions=[];no_talent=True
            for old_raw,old_state in all_ops:
                old_body=json.loads(old_raw);old_body.pop("schema");old_plan=Plan(**old_body);self.s._cache_verify(old_plan)
                if old_state=="settled":settled_revisions.append(old_plan.revision)
                if old_plan.lane=="TALENT":no_talent=False
            continuity=len(settled_revisions)==(head_revision[0] if head_revision else 0) and all(r==i for i,r in enumerate(settled_revisions,1))
            no_talent=no_talent and continuity and (outstanding is None or outstanding[0].lane!="TALENT")
            row=dict(owner=owner,session=str(UUID(a["session"])),fresh=fresh,origin=None,guardianClass=None,emptyTalent=no_talent,service=None,custody=[],permits=[])
            for lane in ("ORIGIN","FIELD_USE"):
                q=self.s.db.execute("SELECT plan,state FROM owner_operation WHERE owner=? AND lane=? ORDER BY revision DESC LIMIT 1",(owner,lane)).fetchone()
                if q:
                    b=json.loads(q[0]);b.pop("schema");plan=Plan(**b)
                    if plan.session==row["session"]:
                        permit=self.s.recovery_permit(plan) if q[1] in ("reserved","started","quarantined") else self.s.release_permit(plan)
                        if permit is not None:row["permits"].append(wire(permit.payload,permit.tag))
            if head:
                r=self.s.db.execute("SELECT o.plan FROM corrected_origin_v1 o JOIN owner_operation x ON o.nonce=x.nonce WHERE o.owner=? AND x.state='settled' AND o.receipt IS NOT NULL ORDER BY x.revision DESC LIMIT 1",(owner,)).fetchone()
                b=json.loads(r[0]);b.pop("schema");p=Plan(**b);raw,tag=self.origin.recover(p);row["origin"]=wire(raw,tag)
                if head["role"]==6:
                    previous=None;guardian=None
                    for v, in self.s.db.execute("SELECT o.plan FROM corrected_origin_v1 o JOIN owner_operation x ON o.nonce=x.nonce WHERE o.owner=? AND x.state='settled' AND o.receipt IS NOT NULL ORDER BY x.revision",(owner,)):
                        b=json.loads(v);b.pop("schema");q=Plan(**b);rr,tt=self.origin.recover(q);m=self.origin.marker(auth(rr,tt,self.origin.save_key,DURABLE)["marker"]);self.origin._lineage(m,previous)
                        if m["phase"]=="CLASS" and m["role"]==6:guardian=wire(rr,tt)
                        previous=m
                    need(previous==head,"changed full actual Guardian origin lineage")
                    row["guardianClass"]=guardian
            r=self.s.db.execute("SELECT plan FROM corrected_starter_service_v1 WHERE owner=?",(owner,)).fetchone()
            if r:
                b=json.loads(r[0]);b.pop("schema");p=Plan(**b);stored=self.starter._row(p)
                if stored[6] is not None:
                    body=auth(stored[6],stored[7],self.starter.paid_key,"ORIGINS-STAGE33-CORRECTED-PAID-STARTER-SERVICE-V1")
                    if self.starter.independently_durable_paid_source(body,stored[6],stored[7]):row["service"]=dict(custody=wire(stored[4],stored[5]),summary=wire(stored[6],stored[7]))
            if head and head["phase"]=="FIELD" and not r:
                try:
                    from corrected_starter_parts import KIT
                    from stage33_gather_continuity import part_digest
                    parts=[KIT] if head["realm"]==1 else [part_digest("stormfern_wrap" if head["realm"]==2 else "cistern_fitting",g) for g in (1,2,3)]
                except ImportError:parts=[]
                for part in parts:
                    try:
                        c=self.starter.acquisition.service_custody(owner,part)
                        row["custody"].append(dict(owner=owner,serial=str(UUID(c["toolSerial"])),realm=c["realm"],toolSha=c["toolUnitSHA"],toolIssueSha=c["toolIssueSHA"],wear=c["wearBefore"],partSha=part,partIssueSha=c["partIssueSHA"]))
                    except (Refused,ValueError,KeyError,AttributeError):continue
            rows.append(row)
        need(len(rows)<=50,"current private native owner roster bound")
        return sorted(rows,key=lambda row:row["owner"])
    def control(self,sequence,now,frame_key):
        from time import time
        need(type(sequence)is int and sequence>0 and tick(now) and type(frame_key)is bytes and len(frame_key)==32 and any(frame_key) and frame_key not in {self.key,self.s._coordinator,self.origin.observe_key,self.origin.save_key,self.origin.no_effect_key,self.origin.resume_key,self.starter.preview_key,self.starter.custody_key,self.starter.paid_key,*self.s.keys.values()},"independent control key")
        issued=int(time())
        raw=canonical(dict(schema="origins/corrected-origin-worker-control/2",scope=self.origin.scope,boot=self.boot,sequence=sequence,issued=issued,expires=issued+5,tick=now,rows=self.admission_rows(now)))
        return raw,digest(frame_key,raw,"sha256")
