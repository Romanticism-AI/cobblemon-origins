"""Selected native capture actor gate derives real regional milestone
authority from independently retained actual dungeon journal and exact
signed current native earned/origin profile, never scores."""
from corrected_capture_population import *
from selected_guardian_journal import SelectedJournal
DOMAIN='ORIGINS-STAGE33-CORRECTED-CAPTURE-ACTOR-GATE-V1'
ORIGIN='ORIGINS-STAGE33-CORRECTED-CURRENT-CHARACTER-V1'
EARNED='ORIGINS-STAGE33-CURRENT-CHARACTER-PROFILE-V1'
def canonical_realm(kind,value):
 if kind=='origin' and value in ('articuno','zapdos','moltres'):return value
 if kind=='earned' and value in ('Articuno','Zapdos','Moltres'):return value.lower()
 return None
class Authority:
 def __init__(self,pop,origin_key,earned_key,gate_key,*,explicit=False):
  need(explicit is True and type(pop)is CorrectedCapturePopulation and type(pop.j)is SelectedJournal,'explicit actual selected signed native capture gate')
  keys=[origin_key,earned_key,gate_key,*pop.j.keys.values(),pop.j.deploy_key,*pop.keys.values(),pop.physical._key]
  need(all(type(k)is bytes and len(k)==32 and any(k) for k in keys) and len(set(keys))==len(keys),'separate actual origin, earned and selected regional gate keys')
  self.pop,self.origin_key,self.earned_key,self.gate_key=pop,origin_key,earned_key,gate_key
 def issue(self,raw,tag,kind,now):
  need(kind in ('origin','earned'),'actual selected current profile source kind')
  v=auth(raw,tag,self.origin_key if kind=='origin' else self.earned_key,ORIGIN if kind=='origin' else EARNED)
  need(v['scope']==self.pop.j.scope and canonical_realm(kind,v['realm']) is not None and hexid(v['actor'])!=hexid(v['session']) and type(v['role'])is int and 1<=v['role']<=6 and type(v['characterLevel'])is int and 1<=v['characterLevel']<=10 and type(v['profileRevision'])is int and v['profileRevision']>0 and hashid(v['nativeProfileSha']) and hashid(v['playerFileSha']) and ticks(v['observed'])<=now<=v['observed']+20,'actual independently signed current selected native profile/session')
  if kind=='origin':need(v['phase'] in ('CLASS','MOUTH','FIELD','PAID') and v['characterLevel']<=3,'actual native corrected class origin not admitted')
  else:need(v['phase'] in ('DUNGEON_REWARD','HUNT_XP','SCOPE_MIGRATION') and v['characterLevel']>=3,'actual selected earned native profile unverified')
  m=self.pop.j.milestone(v['actor'],v['realm'].lower(),now);need(m['scope']==self.pop.j.scope and m['actor']==v['actor'] and m['realm']==v['realm'].lower() and m['level'] in (0,3,6,10) and m['proofSha']==digest(canonical(m['proofs'])),'actual selected native regional milestone proof')
  auth_sha=digest(canonical([DOMAIN,'CURRENT_NATIVE_AUTHENTICATED_SESSION',self.pop.scope,v['actor'],v['session']]))
  return wrap(DOMAIN,dict(scope=self.pop.scope,actor=v['actor'],session=v['session'],realm={'articuno':'Articuno','zapdos':'Zapdos','moltres':'Moltres'}[v['realm'].lower()],characterLevel=v['characterLevel'],regionalMilestoneLevel=m['level'],profileProofSha=v['nativeProfileSha'],authProofSha=auth_sha,regionalProofSha=m['proofSha'],observed=now,expires=now+20),self.gate_key)
