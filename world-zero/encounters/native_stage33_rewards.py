"""Private development reward authority. No runtime host, key or game grant installed."""
from native_stage33_scheduler import (NativeStage33Scheduler,canonical,digest,need,hexid,
    hashid,ticks,signed,native_id,REALMS)
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"runtime"))
from stage33_owner_fence import Plan,Settlement,DOMAIN,canonical as fence_canonical
import corrected_owner_fence as corrected_fence
import hmac,json

REWARD='ORIGINS-STAGE33-REWARD-POLICY-V1'
BIND='ORIGINS-STAGE33-FACTION-ADMISSION-V1'
MEMBER='ORIGINS-STAGE33-FACTION-MEMBER-V1'
PROFILE='ORIGINS-STAGE33-DUNGEON-REWARD-PROFILE-V1'
RECEIPT='ORIGINS-STAGE33-DUNGEON-REWARD-SAVED-V1'
FACTION_EFFECT='ORIGINS-STAGE33-FACTION-HEALTH-LEASE-V1'
XP=(0,1,3,6,10,15,21,28,36,45)
SCHEMA="""
CREATE TABLE IF NOT EXISTS native33_reward_policy(singleton INTEGER PRIMARY KEY CHECK(singleton=1),raw BLOB NOT NULL,mac TEXT NOT NULL);
CREATE TABLE IF NOT EXISTS native33_reward_claim(id TEXT PRIMARY KEY,actor TEXT NOT NULL,site TEXT NOT NULL,run TEXT NOT NULL,lineage BLOB NOT NULL,UNIQUE(actor,site));
CREATE TABLE IF NOT EXISTS native33_reward_faction_binding(run TEXT PRIMARY KEY,raw BLOB NOT NULL,mac TEXT NOT NULL);
CREATE TABLE IF NOT EXISTS native33_reward_faction(realm TEXT PRIMARY KEY,run TEXT NOT NULL UNIQUE,faction TEXT NOT NULL,lineage BLOB NOT NULL);
CREATE TABLE IF NOT EXISTS native33_reward_operation(nonce TEXT PRIMARY KEY,claim TEXT NOT NULL UNIQUE,plan BLOB NOT NULL,marker BLOB NOT NULL,profile BLOB NOT NULL,profile_mac TEXT NOT NULL,phase TEXT NOT NULL,receipt BLOB,receipt_mac TEXT);
"""
class Rewards:
    def __init__(self,scheduler,shared,policy,policy_mac,policy_key,keys,now,*,effect_key=None):
        need(type(scheduler) is NativeStage33Scheduler,'exact private historical authority')
        self._initialize(scheduler,shared,policy,policy_mac,policy_key,keys,now,effect_key=effect_key,review='explicit-dungeon-reward-native-saved-no-item-grant')
    def _initialize(self,scheduler,shared,policy,policy_mac,policy_key,keys,now,*,effect_key,review,fresh_origin_key=None):
        need(set(keys)=={'binding','member','profile','receipt'},'exact private reward keys')
        self.s,self.shared,self.keys=scheduler,shared,dict(keys)
        self.corrected=type(shared) is corrected_fence.CorrectedOwnerFenceJournal
        if self.corrected:need(type(scheduler) is not NativeStage33Scheduler and (shared.stage,shared.geometry,shared.packset)==(scheduler.scope['stage'],scheduler.scope['archive'],scheduler.scope['packset']),'exact selected corrected reward owner fence only')
        self.Plan,self.Settlement,self.DOMAIN,self.fence_canonical=(corrected_fence.Plan,corrected_fence.Settlement,corrected_fence.DOMAIN,corrected_fence.canonical) if self.corrected else (Plan,Settlement,DOMAIN,fence_canonical)
        self.lane=shared.keys['DUNGEON_REWARD']
        self.effect_key=effect_key
        self.fresh_origin_key=fresh_origin_key
        all_keys=[policy_key,scheduler.deployment_key,*scheduler.event_keys.values(),*keys.values(),*shared.keys.values(),shared._coordinator]+([] if effect_key is None else [effect_key])+([] if fresh_origin_key is None else [fresh_origin_key])
        need(all(type(k) is bytes and len(k)==32 and any(k) for k in all_keys) and len(set(all_keys))==len(all_keys),'independent keys')
        need((native_id(scheduler.scope['world']),native_id(scheduler.scope['deployment']))==(shared.world,shared.deployment),'shared scope')
        body=signed(policy,policy_mac,policy_key,REWARD)
        need(body==dict(**({} if effect_key is None else {'effectKey':digest(effect_key)}),**({} if fresh_origin_key is None else {'freshOriginKey':digest(fresh_origin_key)}),scope=scheduler.scope,review=review,
          keys={k:digest(v) for k,v in keys.items()},lane=digest(self.lane),personalXp={'3':1,'6':2,'10':0},factionHealthBasisPoints=200),'wrong reward policy')
        self.s.db.executescript(SCHEMA)
        with self.s._verified_transaction():
            need(self.s._deployment(now),'inactive scheduler')
            self.s.db.execute('INSERT OR IGNORE INTO native33_reward_policy VALUES(1,?,?)',(policy,policy_mac))
            need(self.s.db.execute('SELECT raw,mac FROM native33_reward_policy').fetchone()==(policy,policy_mac),'changed reward policy')
        self.policy=(policy,policy_mac)
    def _gate(self,now):
        need(self.s._deployment(now) and self.s.db.execute('SELECT raw,mac FROM native33_reward_policy').fetchone()==self.policy,'inactive reward scope')
    def _envelope(self,raw,tag,key,domain,now,fresh=True):
        v=signed(raw,tag,self.keys[key],domain)
        need(v['scope']==self.s.scope and ticks(v['observed'])<=ticks(now) and (not fresh or now-v['observed']<=40),'stale reward authority')
        return v
    def _claim(self,actor,site,now):
        hexid(actor);e=self.s.entries[site];line=self.s._lineage(actor,site,now)
        need(line is not None and self.s._exact_run_lineage(actor,site,line['run'],now)==line,'exact signed terminal and return required')
        ident=digest(canonical([REWARD,self.s.scope,actor,site]))
        row=self.s.db.execute('SELECT id,actor,site,run,lineage FROM native33_reward_claim WHERE actor=? AND site=?',(actor,site)).fetchone()
        wanted=(ident,actor,site,line['run'],canonical(line))
        if row:
            need(row[0:3]==wanted[0:3],'wrong first-clear identity')
            if canonical(self.s._exact_run_lineage(actor,site,row[3],now))!=row[4]:
                # A read-only quote is not a grant; repair its pointer only if
                # no shared operation has ever been reserved/started/settled.
                need(not self.s.db.execute('SELECT 1 FROM native33_reward_operation WHERE claim=?',(ident,)).fetchone(),'damaged earlier first clear with reserved reward')
                self.s.db.execute('UPDATE native33_reward_claim SET run=?,lineage=? WHERE id=?',(wanted[3],wanted[4],ident))
        else:self.s.db.execute('INSERT INTO native33_reward_claim VALUES(?,?,?,?,?)',wanted)
        return ident,e
    def bind_faction(self,raw,tag,now):
        with self.s._verified_transaction():
            self._gate(now);v=self._envelope(raw,tag,'binding',BIND,now)
            need(set(v)=={'scope','run','realm','faction','admission','roster','observed','memberships'},'exact faction binding')
            hexid(v['faction']);hexid(v['run']);hexid(v['admission'])
            state=self.s.db.execute('SELECT dungeon,stage FROM runs WHERE id=?',(v['run'],)).fetchone()
            roster=self.s._roster(v['run'],now)
            need(state and state[1]==0 and roster and len(roster)==2 and self.s.entries[state[0]]['level']==10 and self.s.entries[state[0]]['realm']==v['realm'],'capstone original duo only')
            need(v['roster']==[[x['actor'],x['session']] for x in roster] and len(v['memberships'])==2 and len(set(map(hashid,v['memberships'])))==2,'independent original memberships')
            a=self.s.db.execute('SELECT event,raw FROM native33_events WHERE run=? AND kind="admit"',(v['run'],)).fetchone()
            need(a and a[0]==v['admission'] and json.loads(a[1])[1]['observed']==v['observed'],'original admission tick required')
            self.s.db.execute('INSERT OR IGNORE INTO native33_reward_faction_binding VALUES(?,?,?)',(v['run'],raw,tag))
            need(self.s.db.execute('SELECT raw,mac FROM native33_reward_faction_binding WHERE run=?',(v['run'],)).fetchone()==(raw,tag),'changed original faction binding')
    def faction_entitlement(self,raw,tag,now):
        with self.s._verified_transaction():
            self._gate(now);m=self._envelope(raw,tag,'member',MEMBER,now)
            need(set(m)=={'scope','actor','session','realm','faction','observed','expires','membershipProofSha'} and m['realm'] in REALMS,'exact member lease')
            for k in ('actor','session','faction'):hexid(m[k])
            hashid(m['membershipProofSha']);need(now<ticks(m['expires'])<=m['observed']+80,'expired member lease')
            candidates=[]
            for run,braw,btag in self.s.db.execute('SELECT run,raw,mac FROM native33_reward_faction_binding'):
                b=self._envelope(braw,btag,'binding',BIND,now,False)
                if b['realm']!=m['realm']:continue
                r=self.s.db.execute('SELECT dungeon,observed FROM runs WHERE id=? AND status="complete"',(run,)).fetchone()
                if not r:continue
                lines=[self.s._exact_run_lineage(actor,r[0],run,now) for actor,_ in b['roster']]
                if all(lines):candidates.append((max(x['completed'] for x in lines),run,b['faction'],canonical(lines)))
            need(candidates,'no exact victorious duo capstone')
            _,run,faction,lines=min(candidates)
            self.s.db.execute('INSERT OR IGNORE INTO native33_reward_faction VALUES(?,?,?,?)',(m['realm'],run,faction,lines))
            need(self.s.db.execute('SELECT run,faction,lineage FROM native33_reward_faction WHERE realm=?',(m['realm'],)).fetchone()==(run,faction,lines),'changed first faction lineage')
            need(faction==m['faction'],'not winning faction')
            return dict(scope=self.s.scope,realm=m['realm'],faction=faction,actor=m['actor'],session=m['session'],maxHealthBasisPoints=200,observed=m['observed'],expires=m['expires'],credentialProofSha=digest(lines))
    def faction_effect_wire(self,raw,tag,now):
        need(self.effect_key is not None,'native faction effect signer OFF')
        lease=self.faction_entitlement(raw,tag,now)
        wire=canonical([FACTION_EFFECT,lease])
        return wire,hmac.digest(self.effect_key,wire,'sha256').hex()
    @staticmethod
    def _level(xp):return max(i+1 for i,x in enumerate(XP) if x<=xp)
    def _profile(self,raw,tag,now):
        return self._checked_profile(self._envelope(raw,tag,'profile',PROFILE,now))
    def _checked_profile(self,v):
        fields={'scope','actor','session','realm','role','xp','level','points','talents','milestones','revision','observed','nativeFileSha','nativeProfileSha'}
        need(set(v)==fields or set(v)==fields|{'originRevision'},'exact native profile')
        if 'originRevision' in v:need(v['originRevision']==5 and type(v['originRevision']) is int and v['revision']==0 and v['xp']==3 and v['level']==3 and v['milestones']==0,'exact PAID origin migration')
        else:need(type(v['revision']) is int and v['revision']>0,'positive existing shared profile revision')
        for k in ('actor','session'):hexid(v[k])
        for k in ('nativeFileSha','nativeProfileSha'):hashid(v[k])
        need(v['realm'] in REALMS and type(v['xp']) is int and 0<=v['xp']<=45 and v['level']==self._level(v['xp']) and type(v['points']) is int and v['points']>=0 and type(v['role']) is int and 1<=v['role']<=6 and type(v['milestones']) is int and 0<=v['milestones']<=3 and (v['level']<4 or v['milestones']>=1) and (v['level']<7 or v['milestones']>=2) and (v['milestones']!=3 or v['level']==10) and type(v['talents']) is list and len(v['talents'])==4 and all(type(x) is int and 0<=x<=2 and (x==0 or v['level']>=unlock) for x,unlock in zip(v['talents'],(2,4,7,10))) and v['points']+sum(x!=0 for x in v['talents'])==v['level']-1,'native XP/points invalid')
        ticks(v['revision']);return v
    def quote(self,site,raw,tag,now):
        with self.s._verified_transaction():
            self._gate(now);p=self._profile(raw,tag,now);claim,e=self._claim(p['actor'],site,now)
            need(e['realm']==p['realm'] and p['level']>=e['level'],'realm/earned floor mismatch')
            need(not self.s.db.execute('SELECT 1 FROM native33_reward_operation WHERE claim=?',(claim,)).fetchone(),'reward already reserved')
            sites={x['level']:x['id'] for x in self.s.entries.values() if x['realm']==e['realm']};qual=0;last=-1
            for floor in (3,6,10):
                line=self.s._lineage(p['actor'],sites[floor],now)
                if line is None or line['completed']<last:break
                qual+=1;last=line['completed']
            need(qual>=max(p['milestones'],{3:1,6:2,10:3}[e['level']]),'exact ordered regional milestone lineage required')
            xp=min(45,p['xp']+{3:1,6:2,10:0}[e['level']]);level=self._level(xp)
            need((level<4 or qual>=1) and (level<7 or qual>=2),'XP crosses unmet milestone')
            lineage=self.s.db.execute('SELECT lineage FROM native33_reward_claim WHERE id=?',(claim,)).fetchone()[0]
            return dict(**({k:p[k] for k in ('originRevision','originBridgeSha','originFreshSha') if k in p}),claim=claim,terminal=digest(lineage),site=site,actor=p['actor'],session=p['session'],beforeProfileSha=p['nativeProfileSha'],beforeFileSha=p['nativeFileSha'],beforeRevision=p['revision'],beforeXp=p['xp'],beforeLevel=p['level'],beforePoints=p['points'],realm=p['realm'],afterRevision=p['revision']+1,xp=xp,level=level,points=p['points']+level-p['level'],role=p['role'],milestones=qual,talents=p['talents'],eggAttunement=(e['level']==10))
    def _plan_tag(self,p):return hmac.digest(self.lane,self.DOMAIN+b'PLAN\0'+self.fence_canonical(p.body()),'sha256')
    def prepare(self,p,site,raw,tag,now):
        marker=self.quote(site,raw,tag,now)
        need(type(p) is self.Plan and p.valid() and p.lane=='DUNGEON_REWARD' and p.intent==digest(canonical(marker)) and p.owner==native_id(marker['actor']) and p.session==native_id(marker['session']) and (p.world,p.deployment)==(self.shared.world,self.shared.deployment),'wrong common reward plan')
        permit=self.shared.reserve(p,self._plan_tag(p),now)
        with self.s._verified_transaction():
            self._gate(now);self.s.db.execute('INSERT INTO native33_reward_operation VALUES(?,?,?,?,?,?,?,NULL,NULL)',(p.nonce,marker['claim'],self.fence_canonical(p.body()),canonical(marker),raw,tag,'reserved'))
        return permit
    def _row(self,p):
        row=self.s.db.execute('SELECT plan,marker,phase,receipt,receipt_mac FROM native33_reward_operation WHERE nonce=?',(p.nonce,)).fetchone()
        need(row and row[0]==self.fence_canonical(p.body()) and digest(row[1])==p.intent,'wrong retained reward operation')
        return row
    def dispatch(self,p,now):
        with self.s._verified_transaction():
            self._gate(now);row=self._row(p);need(row[2]=='reserved','local reward not reserved')
            marker=json.loads(row[1]);raw,tag=self.s.db.execute('SELECT profile,profile_mac FROM native33_reward_operation WHERE nonce=?',(p.nonce,)).fetchone()
            profile=self._profile(raw,tag,now);need(profile['nativeProfileSha']==marker['beforeProfileSha'],'changed native profile')
            ident,_=self._claim(marker['actor'],marker['site'],now);need(ident==marker['claim'],'changed exact clear')
        permit=self.shared.start(p,self._plan_tag(p),now)
        try:
            with self.s._verified_transaction():
                self._gate(now);need(self._row(p)[2]=='reserved','local reward already started')
                self.s.db.execute('UPDATE native33_reward_operation SET phase="started" WHERE nonce=?',(p.nonce,))
        except BaseException:self.shared.quarantine(p);raise
        return permit
    def expire_unstarted(self,p,now):
        # Only a positively witnessed common unstarted expiry permits retry.
        need(self._row(p)[2]=='reserved','dispatched reward cannot expire')
        need(self.shared.expire(p,now) is True,'common unstarted expiry absent')
        with self.s._verified_transaction():
            self._gate(now);need(self._row(p)[2]=='reserved','reward was dispatched')
            self.s.db.execute('DELETE FROM native33_reward_operation WHERE nonce=?',(p.nonce,))
    def _settlement(self,p,raw,tag,now):
        v=self._envelope(raw,tag,'receipt',RECEIPT,now,False);row=self._row(p)
        need(set(v)=={'scope','claim','nonce','actor','session','markerSha','nativeFileSha','afterProfileSha','after','observed'} and (v['nonce'],v['actor'],v['session'],v['claim'],v['markerSha'])==(p.nonce,json.loads(row[1])['actor'],json.loads(row[1])['session'],json.loads(row[1])['claim'],p.intent),'wrong saved reward receipt')
        hashid(v['nativeFileSha']);hashid(v['afterProfileSha'])
        m=json.loads(row[1]);need(v['after']=={k:m[k] for k in ('afterRevision','xp','level','points','role','milestones','talents','eggAttunement')},'saved native character projection differs')
        need(v['nativeFileSha']!=json.loads(row[1])['beforeFileSha'] and v['afterProfileSha']!=json.loads(row[1])['beforeProfileSha'],'no native saved change')
        return self.Settlement(p,digest(raw+tag.encode()),v['nativeFileSha'],v['observed'])
    def durable_matches(self,s):
        try:
            row=self._row(s.plan)
            return row[2]=='settled' and self._settlement(s.plan,row[3],row[4],s.settled_tick)==s
        except (ValueError,TypeError,KeyError,AttributeError):return False
    def current_profile_matches(self,v):
        """Join an independently authenticated current native profile to its exact
        first-clear receipt and released owner fence. Current file may contain
        later unrelated attachment changes; signed current profile hash must match."""
        try:
            now=ticks(v['observed'])
            with self.s._verified_transaction():
                self._gate(now)
                if v['scope']!=self.s.scope or v['phase']!='DUNGEON_REWARD':return False
                for nonce,praw,mraw,receipt,tag in self.s.db.execute('SELECT nonce,plan,marker,receipt,receipt_mac FROM native33_reward_operation WHERE phase="settled"'):
                    m=json.loads(mraw)
                    if (m['actor'],m['afterRevision'])!=(v['actor'],v['profileRevision']):continue
                    body=json.loads(praw);body.pop('schema');
                    if not self.corrected:body.pop('stage')
                    p=self.Plan(**body)
                    s=self._settlement(p,receipt,tag,now);r=json.loads(receipt)[1]
                    if r['afterProfileSha']!=v['nativeProfileSha'] or (m['xp'],m['level'],m['role'],m['realm'])!=(v['xp'],v['characterLevel'],v['role'],v['realm'].lower()):continue
                    c=self.s.db.execute('SELECT run,lineage FROM native33_reward_claim WHERE id=?',(m['claim'],)).fetchone()
                    if c and canonical(self.s._exact_run_lineage(m['actor'],m['site'],c[0],now))==c[1] and self.shared.release_permit(p) is not None and s.valid():return True
                return False
        except (ValueError,TypeError,KeyError,AttributeError):return False
    def accept(self,p,raw,tag,now):
        s=self._settlement(p,raw,tag,now);state=self.shared.outstanding(p.owner)
        need((state is not None and state[0]==p and state[1] in ('started','quarantined') and state[2]<=s.settled_tick) or (state is None and self.durable_matches(s)),'not independently started')
        with self.s._verified_transaction():
            self._gate(now);row=self._row(p)
            if row[2]=='settled':need(row[3:]==(raw,tag),'changed saved reward receipt')
            else:
                need(row[2]=='started','native reward not started')
                self.s.db.execute('UPDATE native33_reward_operation SET phase="settled",receipt=?,receipt_mac=? WHERE nonce=?',(raw,tag,p.nonce))
        need(self.durable_matches(s),'saved reward receipt not retained')
        return self.shared.settle(s,hmac.digest(self.lane,self.DOMAIN+b'SETTLE\0'+self.fence_canonical(s.body()),'sha256'))
