"""Independent current authenticated durable native profile + actual signed
Stage33 scheduler milestone lineage join. No scoreboard fallback or fixture source."""
import hmac,json,sys,re
from pathlib import Path
from hashlib import sha256
from cadence import require,_tick
from fifty_scope import FiftyScope,canonical,validhex
sys.path.insert(0,str(Path(__file__).resolve().parents[2]/'encounters'))
from native_stage33_scheduler import NativeStage33Scheduler
PROFILE='ORIGINS-STAGE33-CURRENT-CHARACTER-PROFILE-V1'
PROJECTION='ORIGINS-STAGE33-DURABLE-REGIONAL-PROJECTION-V1'
XP=(0,1,3,6,10,15,21,28,36,45)
class ProjectionIssuer:
    def __init__(self,scope,scheduler,profile_key,projection_key,reward_authority=None):
        require(type(scope) is FiftyScope and type(scheduler) is NativeStage33Scheduler and scheduler.scope==scope.fields(),'exact actual Stage33 scheduler scope')
        require(all(type(k) is bytes and len(k)==32 for k in (profile_key,projection_key)) and profile_key!=projection_key and all(k not in [scheduler.deployment_key,*scheduler.event_keys.values()] for k in (profile_key,projection_key)),'independent native profile and regional projection keys')
        self.scope=scope;self.scheduler=scheduler;self._profile=profile_key;self._projection=projection_key;self.reward_authority=reward_authority
    def join(self,profile_wire,tag):
        """Actual current native actor-signed observation plus committed scheduler
        reducer lineage. Returns only exact scoped projection; no grant or mutation."""
        try:
            if type(profile_wire) is not bytes or not 0<len(profile_wire)<=4096 or type(tag) is not bytes:return None
            p=json.loads(profile_wire)
            if canonical(p)!=profile_wire or set(p)!={'scope','actor','session','realm','role','characterLevel','xp','profileRevision','phase','observed','nativeProfileSha','playerFileSha'}:return None
            if not hmac.compare_digest(hmac.digest(self._profile,canonical([PROFILE,p]),'sha256'),tag):return None
            if p['scope']!=self.scope.fields() or p['realm'] not in ('Articuno','Zapdos','Moltres') or not all(validhex(p[k],32) for k in ('actor','session')) or p['actor']==p['session'] or not all(validhex(p[k],64) for k in ('nativeProfileSha','playerFileSha')) or not type(p['role']) is int or not 1<=p['role']<=5:return None
            _tick(p['observed']);need=type(p['xp']) is int and 0<=p['xp']<=45 and type(p['characterLevel']) is int and p['characterLevel']==max(i for i,x in enumerate(XP,1) if x<=p['xp']) and type(p['profileRevision']) is int and p['profileRevision']>0
            if not need:return None
            initial={'CLASS':(0,1,2),'MOUTH':(1,2,3),'FIELD':(2,2,4),'PAID':(3,3,5)}
            if p['phase'] in initial:
                if (p['xp'],p['characterLevel'],p['profileRevision'])!=initial[p['phase']]:return None
            elif p['phase']=='HUNT_XP':
                if p['xp']<3:return None
            elif p['phase']=='DUNGEON_REWARD':
                if p['xp']<3 or self.reward_authority is None or self.reward_authority.s is not self.scheduler or self.reward_authority.current_profile_matches(p) is not True:return None
            else:return None
            m=self.scheduler.milestone(p['actor'],p['realm'].lower(),p['observed'])
            if m is None or (m['scope'],m['actor'],m['realm'],m['observed'])!=(p['scope'],p['actor'],p['realm'],p['observed']) or m['regionalMilestoneLevel'] not in (0,3,6) or not validhex(m['schedulerMilestoneProofSha'],64):return None
            if p['characterLevel']>=4 and m['regionalMilestoneLevel']<3 or p['characterLevel']>=7 and m['regionalMilestoneLevel']<6:return None
            joined=sha256(canonical([PROFILE,p['nativeProfileSha'],p['playerFileSha'],sha256(profile_wire).hexdigest(),m['schedulerMilestoneProofSha']])).hexdigest()
            f={k:p[k] for k in ('scope','actor','session','realm','characterLevel','observed')}
            f.update(regionalMilestoneLevel=m['regionalMilestoneLevel'],nativeRegionalProofSha=joined)
            return f,hmac.digest(self._projection,canonical([PROJECTION,f]),'sha256')
        except (ValueError,TypeError,KeyError,RuntimeError,UnicodeError):return None
