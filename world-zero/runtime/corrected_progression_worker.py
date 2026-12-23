"""Private earned XP/dungeon-reward worker. Independent native profile/freeze
wires, exact selected journal sources and one common owner custody. No native
playerdata access, no synthetic terminal, no automatic activation."""
from dataclasses import dataclass
from hmac import digest as mac, compare_digest
from uuid import UUID, uuid4
import json
from corrected_owner_fence import Plan, CorrectedOwnerFenceJournal, canonical, need, tick, sh, Refused, DOMAIN
from native_stage33_scheduler import signed, digest
from native_stage33_rewards import PROFILE as REWARD_PROFILE, RECEIPT as REWARD_RECEIPT
from selected_guardian_rewards import SelectedRewards, FRESH
from selected_hunt_xp import SelectedHuntXP, PROFILE as XP_PROFILE, SAVED as XP_RECEIPT

FRAME='ORIGINS-CORRECTED-PROGRESSION-NATIVE-FRAME-V1'
ACK='ORIGINS-CORRECTED-PROGRESSION-NATIVE-FREEZE-V1'
@dataclass(frozen=True)
class Proposal:
    plan:Plan
    target:str
    marker:bytes
    profile:bytes
    tag:str
    fresh:tuple|None

def _wire(w):
    need(type(w)is dict and set(w)=={'raw','tag'} and type(w['raw'])is str and 2<=len(w['raw'])<=16384 and len(w['raw'])%2==0 and set(w['raw'])<=set('0123456789abcdef') and type(w['tag'])is str and len(w['tag'])==64 and set(w['tag'])<=set('0123456789abcdef'),'exact signed raw wire')
    return bytes.fromhex(w['raw']),w['tag']

def _id(s):
    need(type(s)is str and str(UUID(s))==s and UUID(s).int,'exact native UUID')
    return s

class CorrectedProgressionWorker:
    def __init__(self,rewards,xp,boot,native_key,*,explicit=False):
        need(explicit is True and type(rewards)is SelectedRewards and type(xp)is SelectedHuntXP and rewards.journal is xp.j and rewards.shared is xp.shared and type(xp.shared)is CorrectedOwnerFenceJournal and xp.corrected and rewards.fresh_origin_key is not None,'explicit single corrected progression journals')
        s=xp.shared;self.shared=s;self.rewards=rewards;self.xp=xp;self.scope=xp.j.scope
        lanes=[*rewards.keys.values(),*xp.keys.values(),rewards.fresh_origin_key]
        need(len(lanes)==len(set(lanes)),'independent XP, dungeon and first-service keys')
        keys={*s.keys.values(),s._coordinator,*lanes}
        need(type(native_key)is bytes and len(native_key)==32 and any(native_key) and native_key not in keys and _id(boot) not in (s.world,s.deployment),'distinct native progression ingress')
        from corrected_earned_profile_authority import CorrectedEarnedProfileAuthority
        self.authority=CorrectedEarnedProfileAuthority(xp.j,s,xp,rewards,rewards.migration_authority,lambda _marker:False)
        self.key=native_key;self.boot=boot;self.frames={};self.proposals={};self.freeze={};self.expiry={}
    def ingest_frame(self,raw,tag,now):
        v=signed(raw,tag,self.key,FRAME)
        need(set(v)=={'scope','boot','owner','session','observed','reward','ordinaryXp','freshOrigin'} and v['scope']==self.scope and v['boot']==self.boot and tick(v['observed']) and v['observed']<=now<=v['observed']+15,'wrong or stale native progression frame')
        owner,session=_id(v['owner']),_id(v['session']);need(len({owner,session,self.shared.world,self.shared.deployment,self.boot})==5,'progression identity alias')
        rr,rt=_wire(v['reward']);reward=signed(rr,rt,self.rewards.keys['profile'],REWARD_PROFILE)
        need(reward['scope']==self.scope and reward['actor']==UUID(owner).hex and reward['session']==UUID(session).hex and reward['observed']==v['observed'],'native reward/profile identity mismatch')
        first=v['freshOrigin'] is not None
        need(first==(v['ordinaryXp'] is None),'exact early or earned branch')
        if first:
            fr,ft=_wire(v['freshOrigin'])
            f=signed(fr,ft,self.rewards.fresh_origin_key,FRESH)
            need(f['scope']==self.scope and reward.get('originFreshSha')==digest(fr) and reward['revision']==0 and reward.get('originRevision')==5 and all(f[k]==reward[k] for k in ('scope','actor','session','realm','role','level','xp','points','talents','originRevision','observed','nativeProfileSha','nativeFileSha')),'fresh origin differs from exact reward profile')
            need(self.authority._latest(owner) is None,'old first-service source after actual earned reward')
            fresh=(fr,ft);xp=None
        else:
            xr,xt=_wire(v['ordinaryXp']);p=signed(xr,xt,self.xp.keys['profile'],XP_PROFILE)
            need(reward['revision']>0 and all(p[k]==reward[k] for k in ('scope','actor','session','realm','role','level','xp','points','talents','observed','revision','milestones','nativeProfileSha','nativeFileSha')),'XP and reward sources disagree')
            latest=self.authority._latest(owner);need(latest is not None,'missing latest independently durable earned profile')
            phase='HUNT_XP' if latest[0].lane=='XP' else 'SCOPE_MIGRATION' if 'migrationProofSha' in reward else 'DUNGEON_REWARD'
            actual=dict(scope=reward['scope'],actor=reward['actor'],session=reward['session'],realm=reward['realm'].capitalize(),role=reward['role'],characterLevel=reward['level'],xp=reward['xp'],profileRevision=reward['revision'],phase=phase,observed=reward['observed'],nativeProfileSha=reward['nativeProfileSha'],playerFileSha=reward['nativeFileSha'])
            need(self.authority.current_selected_profile_matches(actual),'stale or changed signed earned profile')
            fresh=None;xp=(xr,xt)
        old=self.frames.get(owner);need((old is not None or len(self.frames)<50) and (old is None or v['observed']>old[0]['observed'] or v==old[0]),'regressed/excess native profile roster')
        self.frames[owner]=(v,(rr,rt),xp,fresh)
        return owner
    def _bridge(self,p):return self.rewards if p.lane=='DUNGEON_REWARD' else self.xp
    def _prune(self,now):
        self.frames={k:v for k,v in self.frames.items() if now<=v[0]['observed']+40 or self.shared.outstanding(k) is not None}
        for k,v in list(self.proposals.items()):
            if now>v.plan.expires+120 and self.shared.outstanding(v.plan.owner) is None:
                self.proposals.pop(k,None);self.freeze.pop(k,None);self.expiry.pop(k,None)
    def propose(self,owner,now):
        self._prune(now);r=self.frames.get(_id(owner))
        if r is None or now>r[0]['observed']+15 or self.shared.outstanding(owner) is not None:return None
        v,reward,xp,fresh=r;actor=UUID(owner).hex
        # Real original completed milestones before eligible ordinary terminals.
        # Unpayable/held rows cannot starve other sites or owners.
        candidates=[('DUNGEON_REWARD',x[0],reward) for x in self.xp.j.db.execute('SELECT site FROM selected_milestone WHERE actor=? ORDER BY completed,site',(actor,))]
        if xp is not None:
            candidates.extend(('XP',x[0],xp) for x in self.xp.j.db.execute("SELECT t.terminal FROM corrected_hunt_terminal t LEFT JOIN corrected_hunt_operation o ON o.terminal=t.terminal WHERE t.actor=? AND t.session=? AND o.nonce IS NULL ORDER BY t.rowid LIMIT 128",(actor,UUID(v['session']).hex)))
        for lane,target,w in candidates:
            try:
                bridge=self.rewards if lane=='DUNGEON_REWARD' else self.xp
                if fresh is not None:
                    if lane!='DUNGEON_REWARD':continue
                    bridge.register_fresh_origin(*fresh,now)
                marker=bridge.quote(target,*w,now);raw=canonical(marker)
                # Only valid current saved tick, exact owner session and one common durable revision.
                row=self.shared.db.execute('SELECT revision FROM owner_head WHERE owner=?',(owner,)).fetchone()
                p=Plan(self.shared.stage,self.shared.geometry,self.shared.packset,self.shared.world,self.shared.deployment,owner,v['session'],str(uuid4()),lane,1 if row is None else row[0]+1,now,min(now+35,v['observed']+40),digest(raw))
                need(p.valid() and len(self.proposals)<4096,'bounded exact progression plan')
                prop=Proposal(p,target,raw,*w,fresh);self.proposals[p.nonce]=prop
                return prop,bridge.prepare(p,target,*w,now)
            except (ValueError,TypeError,KeyError,Refused):
                if 'p' in locals() and self.shared.outstanding(owner) is None:self.proposals.pop(p.nonce,None)
                # If reservation was made but journal commit failed, never try another.
                if self.shared.outstanding(owner) is not None:return None
        return None
    def current_authenticated(self,p,now):
        q=self.proposals.get(p.nonce)
        if q is None or q.plan!=p:return False
        r=self.frames.get(p.owner)
        return bool(p.observed<=now<=p.expires and ((r is not None and r[0]['session']==p.session and now<=r[0]['observed']+15 and (q.profile,q.tag) in r[1:3]) or self.exclusive_native_freeze(p,now)))
    def exclusive_native_freeze(self,p,now):
        x=self.freeze.get(p.nonce);return x is not None and x[0]==p and p.observed<=x[1]<=now<=p.expires and now-x[1]<=5
    def no_native_dispatch(self,p):
        x=self.expiry.get(p.nonce);return x is not None and x[0]==p and x[1]>p.expires
    def ingest_ack(self,raw,tag,now):
        v=signed(raw,tag,self.key,ACK)
        need(set(v)=={'scope','boot','phase','plan','observed','permit'} and v['scope']==self.scope and v['boot']==self.boot and v['phase'] in ('FROZEN','UNSTARTED') and tick(v['observed']) and 0<=now-v['observed']<=5,'wrong native progression freeze/expiry')
        b=v['plan'];p=Plan(**{k:x for k,x in b.items() if k!='schema'})
        q=self.proposals.get(p.nonce);need(q is not None and q.plan==p and b==p.body(),'unknown exact progression proposal')
        pr,pt=_wire(v['permit']);need(compare_digest(bytes.fromhex(pt),mac(self.shared._coordinator,DOMAIN+b'PERMIT\0'+pr,'sha256')),'wrong common coordinator permit')
        a=json.loads(pr);need(canonical(a)==pr and set(a)=={'plan','phase','tick'} and a['phase']=='RESERVED' and a['plan']==p.body() and p.observed<=a['tick']<=p.expires,'not exact original RESERVED')
        if v['phase']=='UNSTARTED':
            need(v['observed']>p.expires,'unstarted expiry before original due');self.expiry[p.nonce]=(p,v['observed'])
            self._bridge(p).expire_unstarted(p,now);return self.shared.release_permit(p)
        need(p.observed<=v['observed']<=now<=p.expires,'native freeze outside plan')
        self.freeze[p.nonce]=(p,v['observed'])
        state=self.shared.outstanding(p.owner)
        if state is not None and state[0]==p and state[1] in ('started','quarantined'):return self.shared.recovery_permit(p)
        if state is None:
            prior=self.shared.release_permit(p)
            if prior is not None:return prior
        return self._bridge(p).dispatch(p,now)
    def accept(self,raw,tag,now):
        doc=json.loads(raw);need(type(doc)is list and len(doc)==2 and doc[0] in (XP_RECEIPT,REWARD_RECEIPT),'foreign native receipt')
        q=self.proposals.get(doc[1]['nonce']);need(q is not None and ((q.plan.lane=='XP')==(doc[0]==XP_RECEIPT)),'wrong retained progression operation')
        self._bridge(q.plan).accept(q.plan,raw,tag,now)
        r=self.frames.get(q.plan.owner)
        if r is not None and r[0]['session']==q.plan.session and r[0]['observed']<=doc[1]['observed']:
            self.frames.pop(q.plan.owner,None)
        return self.shared.release_permit(q.plan)
    def independently_durable_lane_commit(self,s):
        return s.plan.lane in ('XP','DUNGEON_REWARD') and self._bridge(s.plan).durable_matches(s)
