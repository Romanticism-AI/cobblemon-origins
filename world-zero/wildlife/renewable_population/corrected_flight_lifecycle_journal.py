"""OFF one-use controlled-flight pilot journal, same global identity transaction.
Original physical policy remains 40 ground slots. Flight is one separately
reviewed previously held slot, never ordinary, capture, field or guardian.
No signed native callback/permit/absence supplied by a test is deployment proof.
"""
from pathlib import Path
import hmac,json
from native_stage33_scheduler import canonical,digest,signed,need,hexid,hashid,ticks
from corrected_physical_mode_fence import CorrectedPhysicalModeFence,IDENTITY,POLICY as BASE_POLICY
MODE='controlled-flight-review-v1';SLOT='rushwater-flats/bed-01'
POLICY='743f5ff0d85d161023c8fb6a860bd8b7084f9efdd19885e3233cea1734fa6dda'
PATH=Path(__file__).with_name('corrected-flight-pilot-policy-off.json')
APPROVAL='ORIGINS-CORRECTED-FLIGHT-PILOT-APPROVAL-V1';HEAD='ORIGINS-CORRECTED-FLIGHT-PILOT-HEAD-V1'
ROW='ORIGINS-CORRECTED-FLIGHT-PILOT-ROW-V1';PREPARED='ORIGINS-CORRECTED-FLIGHT-NATIVE-PREPARED-V1';INSERT='ORIGINS-CORRECTED-FLIGHT-INSERT-PERMIT-V1';BOUND='ORIGINS-CORRECTED-FLIGHT-NATIVE-BOUND-V1';DUE='ORIGINS-CORRECTED-FLIGHT-FUTURE-DUE-PERMIT-V1';ARM='ORIGINS-CORRECTED-FLIGHT-NATIVE-ARM-V1';END='ORIGINS-CORRECTED-FLIGHT-NATIVE-TERMINAL-V1';REMOVE='ORIGINS-CORRECTED-FLIGHT-REMOVE-PERMIT-V1';FLUSH='ORIGINS-CORRECTED-FLIGHT-NATIVE-FLUSH-V1';ABSENCE='ORIGINS-CORRECTED-FLIGHT-SAVED-ABSENCE-V1'
KEYS=('prepared','bound','arm','terminal','flush','absence')
PHASES=('RESERVED','BOUND','SCHEDULED','MOVING','STOPPED','RETIRED')
START=[933500,70000,569500]
def wire(domain,v,key):
 raw=canonical([domain,v]);return raw,hmac.digest(key,raw,'sha256').hex()
def validkey(k):return type(k)is bytes and len(k)==32 and any(k)
class Journal:
 def __init__(self,p,approval,tag,approval_key,extension_key,native_keys,now,*,explicit=False):
  need(explicit is True and type(p)is CorrectedPhysicalModeFence and set(native_keys)==set(KEYS),'explicit independent controlled flight preview')
  all_keys=[approval_key,extension_key,*native_keys.values(),p._key,p.j.deploy_key,*p.j.keys.values()]
  need(all(validkey(k) for k in all_keys) and len(set(all_keys))==len(all_keys) and all(digest(k)!=p.approval[2] for k in all_keys),'independent native flight, global identity and approval keys')
  self.p=p;self.j=p.j;self.key=extension_key;self.keys=dict(native_keys)
  policy=PATH.read_bytes();need(digest(policy)==POLICY,'wrong separate flight pilot policy');self.policy=json.loads(policy)
  need(self.policy['geometry']==self.j.scope['archive'] and self.policy['basePhysicalPolicy']==BASE_POLICY and self.policy['slot']==SLOT and SLOT not in p.sites and not any(self.policy[k] for k in ('nativeActivation','captureApproved','battleApproved','rewardApproved','productionApproval')),'wrong independently held physical seat scope')
  a=signed(approval,tag,approval_key,APPROVAL)
  want=dict(scope=self.j.scope,mode=MODE,slot=SLOT,policy=POLICY,basePhysicalApproval=p.approvalPin,review='explicit-flight-pilot-no-activation-or-reward',key=digest(extension_key),nativeKeys={k:digest(v) for k,v in self.keys.items()},issued=a.get('issued'),expires=a.get('expires'))
  need(a==want and ticks(a['issued'])<=ticks(now)<ticks(a['expires']),'wrong exact flight pilot approval')
  self.a=a;self.approval=(approval,tag,digest(approval_key))
  self.j.db.executescript("""CREATE TABLE IF NOT EXISTS corrected_flight_policy(id INTEGER PRIMARY KEY CHECK(id=1),raw BLOB NOT NULL,mac TEXT NOT NULL,pin TEXT NOT NULL);
  CREATE TABLE IF NOT EXISTS corrected_flight_head(id INTEGER PRIMARY KEY CHECK(id=1),raw BLOB NOT NULL,mac TEXT NOT NULL);
  CREATE TABLE IF NOT EXISTS corrected_flight_generation(generation INTEGER PRIMARY KEY,phase TEXT NOT NULL,raw BLOB NOT NULL,mac TEXT NOT NULL);""")
  with self.j.txn():
   self.j.db.execute('INSERT OR IGNORE INTO corrected_flight_policy VALUES(1,?,?,?)',self.approval);self._gate(now)
   if not self.j.db.execute('SELECT 1 FROM corrected_flight_head').fetchone():
    need(not self.j.db.execute('SELECT 1 FROM corrected_flight_generation').fetchone() and not self.j.db.execute('SELECT 1 FROM corrected_physical_identity WHERE mode=? OR slot=?',(MODE,SLOT)).fetchone(),'lost independently signed flight head')
    self._write_head(0)
   self._latest()
 def _gate(self,now=None):
  self.p._gate(now);need(self.j.db.execute('SELECT raw,mac,pin FROM corrected_flight_policy WHERE id=1').fetchone()==self.approval,'changed exact flight approval')
  if now is not None:need(self.a['issued']<=ticks(now)<self.a['expires'],'expired flight review')
 def _write_head(self,g):
  v=dict(scope=self.j.scope,slot=SLOT,mode=MODE,policy=POLICY,approvalSha=digest(self.approval[0]),generation=g)
  raw,mac=wire(HEAD,v,self.key);self.j.db.execute('INSERT OR REPLACE INTO corrected_flight_head VALUES(1,?,?)',(raw,mac))
 def _head(self):
  r=self.j.db.execute('SELECT raw,mac FROM corrected_flight_head WHERE id=1').fetchone();need(r is not None,'missing flight head')
  v=signed(r[0],r[1],self.key,HEAD);g=v['generation'];need(v==dict(scope=self.j.scope,mode=MODE,slot=SLOT,policy=POLICY,approvalSha=digest(self.approval[0]),generation=g) and type(g)is int and g>=0,'damaged signed flight head');return g
 def _common(self,v):
  return dict(scope=self.j.scope,mode=MODE,slot=SLOT,policy=POLICY,generation=v['generation'],entity=v['entity'],pokemon=v['pokemon'])
 def _verify_burn(self,v,k):
  want=dict(scope=self.j.scope,id=v[k],slot=SLOT,generation=v['generation'],mode=MODE,kind=k)
  need(self.p.identity_locked(v[k])==want,'missing or changed permanent flight identity')
 def _latest(self):
  self._gate();g=self._head();rows=self.j.db.execute('SELECT generation,phase,raw,mac FROM corrected_flight_generation ORDER BY generation').fetchall()
  need(len(rows)==g and all(a[0]==i for i,a in enumerate(rows,1)),'lost flight generation history')
  burns=self.j.db.execute('SELECT id,generation,kind,mode,slot FROM corrected_physical_identity WHERE mode=? OR slot=?',(MODE,SLOT)).fetchall();need(len(burns)==2*g and all(b[3:]==(MODE,SLOT) and b[2] in ('entity','pokemon') and 1<=b[1]<=g for b in burns),'orphan or competing flight slot identity')
  need(not self.j.db.execute('SELECT 1 FROM corrected_physical_generation WHERE slot=?',(SLOT,)).fetchone(),'conflicting old controlled slot')
  latest=None
  for gen,phase,raw,mac in rows:
   v=signed(raw,mac,self.key,ROW);need(v['phase']==phase and phase in PHASES and v['generation']==gen and self._common(v)=={k:v[k] for k in self._common(v)} and (phase=='RETIRED' or gen==g),'damaged flight state/overlap')
   self._verify_burn(v,'entity');self._verify_burn(v,'pokemon')
   for k in ('preparedSha','insertSha'):hashid(v[k])
   for k in ('boundSha','dueSha','armSha','endSha','absenceSha','removeSha'):
    if v[k] is not None:hashid(v[k])
   if phase=='RESERVED':need(all(v[k] is None for k in ('boundSha','dueSha','armSha','endSha','absenceSha')),'invalid reserved flight')
   elif phase=='BOUND':need(v['boundSha'] and all(v[k] is None for k in ('dueSha','armSha','endSha','absenceSha')),'invalid bound flight')
   elif phase=='SCHEDULED':need(v['boundSha'] and v['dueSha'] and not v['armSha'] and not v['endSha'] and not v['absenceSha'],'invalid scheduled flight')
   elif phase=='MOVING':need(v['boundSha'] and v['dueSha'] and v['armSha'] and not v['endSha'] and not v['absenceSha'],'invalid moving flight')
   elif phase=='STOPPED':need(v['boundSha'] and v['dueSha'] and v['armSha'] and v['endSha'] and v['endStatus'] in ('LANDED','HELD') and not v['absenceSha'],'invalid stopped flight')
   else:need(v['absenceSha'] and ticks(v['retiredAt'])>=ticks(v['observed']),'invalid retired flight')
   latest=v
  return latest
 def _burn(self,v,k):
  ident=hexid(v[k]);need(ident not in (self.j.scope['world'],self.j.scope['deployment']) and self.p.identity_locked(ident) is None and not self.p._reference(ident) and not self.j.db.execute('SELECT 1 FROM selected_specimen WHERE id=?',(ident,)).fetchone() and not self.j.db.execute('SELECT 1 FROM selected_battle WHERE id=?',(ident,)).fetchone() and not self.j.db.execute('SELECT 1 FROM selected_run WHERE run=? OR nonce=?',(ident,ident)).fetchone(),'physical flight UUID already burned or participant alias')
  data=dict(scope=self.j.scope,id=ident,slot=SLOT,generation=v['generation'],mode=MODE,kind=k);raw,mac=self.p._sign(IDENTITY,data);self.j.db.execute('INSERT INTO corrected_physical_identity VALUES(?,?,?,?,?,?,?)',(ident,SLOT,v['generation'],MODE,k,raw,mac))
 def _save(self,v,new=False):
  raw,mac=wire(ROW,v,self.key)
  if new:self.j.db.execute('INSERT INTO corrected_flight_generation VALUES(?,?,?,?)',(v['generation'],v['phase'],raw,mac))
  else:self.j.db.execute('UPDATE corrected_flight_generation SET phase=?,raw=?,mac=? WHERE generation=?',(v['phase'],raw,mac,v['generation']))
  need(self._latest()==v,'flight durable row write changed')
 def inspect(self,now):
  with self.j.txn():self._gate(now);return self._latest()
 def reserve(self,raw,tag,now):
  q=signed(raw,tag,self.keys['prepared'],PREPARED)
  with self.j.txn():
   self._gate(now);prior=self._latest();g=self._head()+1;need(now+20<min(self.a['expires'],self.p.a['expires'],self.j.a['expires']) and (prior is None or prior['phase']=='RETIRED'),'existing flight now unresolved')
   v=dict(scope=self.j.scope,mode=MODE,slot=SLOT,policy=POLICY,generation=g,entity=hexid(q['entity']),pokemon=hexid(q['pokemon']))
   need(v['entity']!=v['pokemon'] and q==dict(**self._common(v),species='cobblemon:spearow',level=2,positionMilli=START,originalUnowned=True,markerPresent=False,observed=q['observed']) and ticks(q['observed'])<=now<=q['observed']+20,'wrong native flight preparation')
   self._burn(v,'entity');self._burn(v,'pokemon')
   permit=self._common(v)|dict(preparedSha=digest(raw),issued=now,expires=now+20,insertOnce=True)
   p,pm=wire(INSERT,permit,self.key)
   v.update(phase='RESERVED',preparedSha=digest(raw),insertSha=digest(p),insertExpires=permit['expires'],boundSha=None,dueSha=None,armSha=None,endSha=None,endStatus=None,absenceSha=None,removeSha=None,removeExpires=None,removeReason=None,due=None,dueIssued=None,validThrough=None,retiredAt=None,observed=now)
   self._write_head(g);self._save(v,True);return p,pm
 def bind(self,raw,tag,now):
  q=signed(raw,tag,self.keys['bound'],BOUND)
  with self.j.txn():
   self._gate(now);v=self._latest();need(v and v['phase']=='RESERVED' and not v['removeSha'] and v['observed']<=ticks(now)<=v['insertExpires']+20,'missing exact insertion reservation')
   need(q==dict(**self._common(v),preparedSha=v['preparedSha'],insertSha=v['insertSha'],species='cobblemon:spearow',level=2,positionMilli=START,stockAssociation=True,markerPresent=False,originalUnowned=True,observed=q['observed']) and v['observed']<=ticks(q['observed'])<=v['insertExpires'] and q['observed']<=now,'wrong same original bound flight')
   v.update(phase='BOUND',boundSha=digest(raw),observed=now);self._save(v);return v
 def schedule(self,now,due):
  with self.j.txn():
   self._gate(now);v=self._latest();need(v and v['phase']=='BOUND' and not v['removeSha'] and v['observed']<=ticks(now) and now+2<=ticks(due)<=now+20 and due+107<min(self.a['expires'],self.p.a['expires'],self.j.a['expires']),'future one-use flight control due')
   q=dict(**self._common(v),boundSha=v['boundSha'],corridor=self.policy['corridorCorpus'],issued=now,due=due,validThrough=due+107,positionMilli=START,oneUse=True)
   raw,tag=wire(DUE,q,self.key);v.update(phase='SCHEDULED',dueSha=digest(raw),due=due,dueIssued=now,validThrough=due+107,observed=now);self._save(v);return raw,tag
 def arm(self,raw,tag,now):
  q=signed(raw,tag,self.keys['arm'],ARM)
  with self.j.txn():
   self._gate(now);v=self._latest();need(v and v['phase']=='SCHEDULED' and not v['removeSha'] and v['due']<=ticks(now)<=v['due']+20,'missing future arm or expiry')
   need(q==dict(**self._common(v),boundSha=v['boundSha'],dueSha=v['dueSha'],due=v['due'],observed=v['due'],positionMilli=START,stockAssociation=True,markerPresent=True,nativeGuardMounted=True,noGravity=True,flyPose=True),'wrong exact native arm at due')
   v.update(phase='MOVING',armSha=digest(raw),observed=now);self._save(v);return v
 def terminal(self,raw,tag,now):
  q=signed(raw,tag,self.keys['terminal'],END)
  with self.j.txn():
   self._gate(now);v=self._latest();need(v and v['phase']=='MOVING' and not v['removeSha'] and ticks(now)>=v['observed'],'missing retained flight arm')
   status=q['status'];at=ticks(q['observed']);moves=q['moves'];position=q['positionMilli']
   need(status in ('LANDED','HELD') and type(moves)is int and 0<=moves<=107 and v['due']<=at<=v['validThrough'] and at<=now and type(position)is list and len(position)==3 and all(type(c)is int for c in position),'wrong native flight terminal clock/bounds')
   if status=='LANDED':need(moves==107 and at==v['validThrough'] and position==START,'incomplete real landing')
   need(q==dict(**self._common(v),armSha=v['armSha'],dueSha=v['dueSha'],status=status,moves=moves,positionMilli=position,markerPresent=True,nativeGuardMounted=True,landingPose=status=='LANDED',noGravity=status!='LANDED',observed=at),'wrong exact native no-retry terminal')
   v.update(phase='STOPPED',endSha=digest(raw),endStatus=status,observed=now);self._save(v);return v
 def removal(self,now,reason):
  with self.j.txn():
   self._gate(now);v=self._latest();need(v and v['phase']!='RETIRED' and not v['removeSha'] and v['observed']<=ticks(now) and reason in ('CIRCUIT_COMPLETED','HELD_OR_UNCERTAIN') and (reason=='CIRCUIT_COMPLETED')==(v['phase']=='STOPPED' and v['endStatus']=='LANDED'),'separate one-use exact removal authorization')
   q=dict(**self._common(v),boundSha=v['boundSha'],dueSha=v['dueSha'],armSha=v['armSha'],endSha=v['endSha'],reason=reason,issued=now,expires=now+20,removeOnce=True)
   raw,tag=wire(REMOVE,q,self.key);v.update(removeSha=digest(raw),removeExpires=q['expires'],removeReason=reason,observed=now);self._save(v);return raw,tag
 def retire(self,flush,flush_tag,absence,absence_tag,now):
  f=signed(flush,flush_tag,self.keys['flush'],FLUSH);a=signed(absence,absence_tag,self.keys['absence'],ABSENCE)
  with self.j.txn():
   self._gate(now);v=self._latest();need(v and v['phase']!='RETIRED' and v['removeSha'] and v['observed']<=ticks(now),'no retained original to retire')
   want=dict(**self._common(v),boundSha=v['boundSha'],dueSha=v['dueSha'],armSha=v['armSha'],endSha=v['endSha'],removeSha=v['removeSha'],observed=f['observed'],flushTick=f['flushTick'],boot=hexid(f['boot']),actualRemoval=True,explicitFlush=True,loadedAbsence=True)
   need(f==want and f['boot'] not in (self.j.scope['world'],self.j.scope['deployment'],v['entity'],v['pokemon']) and v['observed']<=ticks(f['observed'])<=v['removeExpires'] and f['observed']<=ticks(f['flushTick'])<=now,'actual removal/flush boundary absent')
   need(a==dict(**want,flushSha=digest(flush),entityFileSha=hashid(a['entityFileSha']),durableNativeAbsence=True,flightOnly=True,rewardDelivered=False),'exact durable native absence absent')
   v.update(phase='RETIRED',absenceSha=digest(absence),retiredAt=now);self._save(v);return v
