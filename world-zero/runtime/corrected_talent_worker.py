"""Private talent mailbox worker. Requires external authenticated world clock,
actual earned-profile authority, and shared owner journal dispatcher. No daemon
or keys generated; native events are signed and boot-bound, not user commands."""
import json,os,stat
from pathlib import Path
from time import time
from hmac import digest,compare_digest
from hashlib import sha256
from uuid import UUID
from corrected_owner_fence import Plan,DOMAIN,canonical,need,tick,sh,Refused
from corrected_nine_talent_bridge import CorrectedTalentBridge,strict,valid
IN='origins/corrected-talent-native-mailbox/1'
OUT='origins/corrected-talent-worker-frame/2'

def mac(key,domain,raw):return digest(key,(domain+'\0').encode('ascii')+raw,'sha256')
def packed(key,domain,body):
 raw=canonical(body);return mac(key,domain,raw)+raw
def unpack(key,domain,data):
 need(type(data) is bytes and 32<len(data)<=524288 and compare_digest(data[:32],mac(key,domain,data[32:])),'invalid signed mailbox event')
 b=json.loads(data[32:]);need(type(b)is dict and canonical(b)==data[32:],'noncanonical mailbox event');return b
def wire(raw,tag):return dict(raw=raw.hex(),tag=tag.hex())
def unwire(b):
 need(type(b)is dict and set(b)=={'raw','tag'} and all(type(x)is str and len(x)%2==0 and 0<len(x)<=16384 and all(c in '0123456789abcdef' for c in x) for x in b.values()) and len(b['tag'])==64,'invalid exact wire')
 return bytes.fromhex(b['raw']),bytes.fromhex(b['tag'])
def plan(b):return Plan(**{k:v for k,v in b.items() if k!='schema'})
def private_read(path,limit):
 a=path.lstat();need(stat.S_ISREG(a.st_mode) and stat.S_IMODE(a.st_mode)==0o600 and a.st_nlink==1 and a.st_uid==path.parent.stat().st_uid and 0<a.st_size<=limit,'private exact talent file')
 fd=os.open(path,os.O_RDONLY|os.O_NOFOLLOW)
 try:
  b=os.read(fd,limit+1);c=os.fstat(fd)
  need((a.st_dev,a.st_ino,a.st_size,a.st_mtime_ns)==(c.st_dev,c.st_ino,c.st_size,c.st_mtime_ns) and len(b)==a.st_size,'unstable talent read')
 finally:os.close(fd)
 return b
class CorrectedTalentWorker:
 def __init__(self,bridge,scope,boot,ingress,frame_key,proof_key,independent):
  need(type(bridge)is CorrectedTalentBridge and set(scope)=={'world','deployment','stage','geometry','packset','runtime'} and sh(scope['runtime']) and tuple(scope[k] for k in ('world','deployment','stage','geometry','packset'))==(bridge.shared.world,bridge.shared.deployment,bridge.shared.stage,bridge.shared.geometry,bridge.shared.packset) and str(UUID(boot))==boot and UUID(boot).int and boot not in (scope['world'],scope['deployment']),'wrong exact talent boot')
  keys={*bridge.shared.keys.values(),bridge.shared._coordinator,bridge.native_key,bridge.profile_key}
  new=(ingress,frame_key,proof_key);need(all(type(k)is bytes and len(k)==32 and any(k) and k not in keys for k in new) and len(set(new))==3 and independent is not None,'distinct independent talent keys')
  self.bridge=bridge;self.shared=bridge.shared;self.scope=dict(scope);self.boot=boot;self.ingress=ingress;self.frame_key=frame_key;self.proof_key=proof_key;self.independent=independent
  self.profiles={};self.earned_candidates={};self.intents={};self.frozen={};self.expired={};self.release_watch={};self.seq=0;self.bridge.host=self
 def _profile(self,raw,tag,now):
  v=strict(raw);need(compare_digest(tag,digest(self.bridge.profile_key,canonical(['ORIGINS-STAGE33-CURRENT-CHARACTER-PROFILE-V1',v]),'sha256')) and tick(v.get('observed')) and tick(now) and v['observed']<=now<=v['observed']+20 and self.independent.current_selected_profile_matches(v) is True,'unverified current native profile')
  owner=str(UUID(hex=v['actor']));session=str(UUID(hex=v['session']));need(owner!=session and (len(self.profiles)<50 or owner in self.profiles),'current profile roster limit')
  return v,owner,session
 def current_selected_profile_matches(self,v):return self.independent.current_selected_profile_matches(v)
 def legacy_talent_writer_off(self,m):return self.independent.legacy_talent_writer_off(m)
 def actual_corrected_talent_marker_observed(self,v,mark):
  try:
   owner=str(UUID(hex=v['actor']));r=self.profiles.get(owner)
   return r is not None and r[0]==v and r[3]==mark and self.independent.current_selected_profile_matches(v) is True
  except (ValueError,KeyError):return False
 def current_authenticated(self,p,now):
  if p.lane!='TALENT':return False
  r=self.intents.get(p.nonce);a=self.frozen.get(p.nonce)
  return r is not None and r[0]==p and r[1]['owner']==p.owner and r[1]['session']==p.session and p.observed<=now<=p.expires and ((now-p.observed<=20 and self.independent.current_selected_profile_matches(strict(r[2])) is True) or (a is not None and a[0]==p and 0<=now-a[1]<=5))
 def exclusive_native_freeze(self,p,now):
  a=self.frozen.get(p.nonce);return a is not None and a[0]==p and p.observed<=a[1]<=now<=p.expires and now-a[1]<=5
 def no_native_dispatch(self,p):
  a=self.expired.get(p.nonce);return a is not None and a[0]==p and a[1]>p.expires
 def independently_durable_lane_commit(self,s):return s.plan.lane=='TALENT' and self.bridge.durable_matches(s)
 def _retain_profile(self,raw,tag,marker,now):
  v,owner,session=self._profile(raw,tag,now);need(marker=='none' or sh(marker),'invalid actual talent marker')
  old=self.profiles.get(owner);need(old is None or v['observed']>=old[0]['observed'] and (v['observed']>old[0]['observed'] or (raw,tag,marker)==old[1:]),'regressed native profile')
  self.profiles[owner]=(v,raw,tag,marker);return owner
 def _retained_plan(self,p):
  row=self.bridge.db.execute('SELECT plan,profile,profile_tag,state FROM corrected_talent_order_v1 WHERE nonce=?',(p.nonce,)).fetchone()
  need(row is not None and row[3] in ('RESERVED','STARTED'),'no durable local talent intent')
  m=strict(row[0]);self.bridge._scope(p,m);return m,row[1],row[2],row[3]
 def _permit(self,b):
  raw,tag=unwire(b);need(compare_digest(tag,digest(self.shared._coordinator,DOMAIN+b'PERMIT\0'+raw,'sha256')),'unverified coordinator permit')
  a=strict(raw);need(set(a)=={'plan','phase','tick'} and a['phase']=='RESERVED','not RESERVED native ACK');p=plan(a['plan']);self.shared._scope(p);need(p.lane=='TALENT' and a['plan']==p.body() and p.observed<=a['tick']<=p.expires,'foreign talent permit')
  return p
 def ingest(self,data,now):
  b=unpack(self.ingress,IN,data);need(set(b)=={'schema','scope','boot','kind','body'} and b['schema']==IN and b['scope']==self.scope and b['boot']==self.boot and tick(now),'wrong boot/tick')
  x=b['body'];kind=b['kind'];need(type(x)is dict,'event shape')
  if kind=='EARNED_CANDIDATE':
   need(set(x)=={'profile'} and type(x['profile'])is str and len(x['profile'])<=16384,'earned candidate shape')
   v=strict(bytes.fromhex(x['profile']));need(set(v)=={'scope','actor','session','realm','role','characterLevel','xp','profileRevision','phase','observed','nativeProfileSha','playerFileSha'} and tick(v['observed']) and v['observed']<=now<=v['observed']+20 and self.independent.current_selected_profile_matches(v) is True,'not latest independently released earned profile')
   owner=str(UUID(hex=v['actor']));prior=self.earned_candidates.get(owner)
   need((prior is None and len(self.earned_candidates)<50) or prior is not None and v['observed']>=prior['observed'] and (v['observed']>prior['observed'] or v==prior),'regressed earned candidate')
   self.earned_candidates[owner]=v;return
  if kind=='PROFILE':
   need(set(x)=={'profile','marker'},'profile shape');raw,tag=unwire(x['profile']);self._retain_profile(raw,tag,x['marker'],now);return
  if kind=='INTENT':
   need(set(x)=={'profile','marker'} and type(x['marker'])is str and len(x['marker'])<=16384,'intent shape');raw,tag=unwire(x['profile']);v,owner,session=self._profile(raw,tag,now);m=strict(bytes.fromhex(x['marker']));need(valid(m) and (m['owner'],m['session'],m['tick'])==(owner,session,v['observed']),'wrong exact original talent intent')
   retained=self.shared.outstanding(owner)
   if retained is not None:
    p=retained[0];need(p.nonce==m['nonce'] and p.intent==self.bridge.intent(m),'overlapping native intent');return
   row=self.shared.db.execute('SELECT revision FROM owner_head WHERE owner=?',(owner,)).fetchone()
   p=Plan(self.shared.stage,self.shared.geometry,self.shared.packset,self.shared.world,self.shared.deployment,owner,session,m['nonce'],'TALENT',1 if row is None else row[0]+1,m['tick'],m['tick']+40,self.bridge.intent(m))
   self.intents[p.nonce]=(p,m,raw,tag)
   try:self.bridge.prepare(p,m,raw,tag,now)
   except BaseException:self.intents.pop(p.nonce,None);raise
   return
  if kind in ('FROZEN','UNSTARTED_EXPIRED'):
   need(set(x)=={'permit','observed'} and tick(x['observed']) and x['observed']<=now<=x['observed']+5,'stale native phase ACK');p=self._permit(x['permit'])
   common=self.shared.outstanding(p.owner)
   if common is None:need(self.shared.release_permit(p) is not None,'unknown closed native ACK');return
   need(common[0]==p,'changed shared owner scope');m,raw,tag,state=self._retained_plan(p);self.intents[p.nonce]=(p,m,raw,tag)
   if kind=='FROZEN':
    if common[1]!='reserved':return
    need(state=='RESERVED' and p.observed<=x['observed']<=now<=p.expires,'late native freeze');self.frozen[p.nonce]=(p,x['observed']);self.bridge.dispatch(p,m,now)
   else:
    need(common[1]=='reserved' and state=='RESERVED' and x['observed']>p.expires,'started operation never expires');self.expired[p.nonce]=(p,x['observed']);self.bridge.expire(p,m,now);self.release_watch[p.owner]=p
    self.intents.pop(p.nonce,None);self.frozen.pop(p.nonce,None);self.expired.pop(p.nonce,None)
   return
  if kind=='SAVED':
   need(set(x)=={'receipt'},'receipt shape');raw,tag=unwire(x['receipt']);m=strict(raw);nonce=m.get('nonce')
   row=self.shared.db.execute("SELECT plan FROM owner_operation WHERE nonce=? AND lane='TALENT'",(nonce,)).fetchone();need(row is not None,'unknown talent save');p=plan(strict(row[0]));self.bridge.accept(p,raw,tag);self.release_watch[p.owner]=p;self.intents.pop(nonce,None);self.frozen.pop(nonce,None);return
  if kind=='RELEASED':
   need(set(x)=={'permit','observed'} and tick(x['observed']) and x['observed']<=now<=x['observed']+20,'invalid release acknowledgement')
   raw,tag=unwire(x['permit']);need(compare_digest(tag,digest(self.shared._coordinator,DOMAIN+b'PERMIT\0'+raw,'sha256')),'unverified released permit')
   b=strict(raw);p=plan(b['plan']);self.shared._scope(p);q=self.shared.release_permit(p)
   need(p.lane=='TALENT' and q is not None and (raw,tag)==(q.payload,q.tag),'wrong exact released operation')
   if self.release_watch.get(p.owner)==p:self.release_watch.pop(p.owner)
   return
  raise Refused('unknown native event')
 def frame(self,now):
  need(tick(now),'authenticated saved clock required');cur=[];permits=[];settled=[];seen=set()
  for owner,r in list(self.profiles.items()):
   if now-r[0]['observed']>40 or now<r[0]['observed']:self.profiles.pop(owner,None);continue
   try:
    claim,tag=self.bridge.current_proof(r[1],r[2],now,self.proof_key);cur.append(wire(canonical(claim),tag))
   except (Refused,ValueError,KeyError):pass
  # Outstanding rows are durable; include even after native observation stops
  # because expiry ACK must be independently supplied, never guessed.
  rows=self.shared.db.execute("SELECT plan,state FROM owner_operation WHERE lane='TALENT' AND state IN ('reserved','started') ORDER BY owner").fetchall()
  for raw,state in rows:
   p=plan(strict(raw));self.shared._cache_verify(p);q=self.shared.recovery_permit(p);need(q is not None,'missing durable talent phase');permits.append(wire(q.payload,q.tag));seen.add(p.owner)
  for owner in sorted(set(self.profiles)|set(self.release_watch)|{p[0].owner for p in self.intents.values()}):
   if owner in seen:continue
   try:
    row=self.shared.db.execute("SELECT plan FROM owner_operation WHERE lane='TALENT' AND owner=? AND state IN ('settled','expired') ORDER BY revision DESC LIMIT 1",(owner,)).fetchone()
    if row:
     p=plan(strict(row[0]));q=self.shared.release_permit(p);need(q is not None,'missing talent release');permits.append(wire(q.payload,q.tag))
    value=self.bridge.current_settled(owner)
    if value:
     m,s=value;settled.append(dict(owner=owner,marker=self.bridge.intent(m),file=s.native_file,receipt=s.receipt))
   except (Refused,ValueError,KeyError):continue
  need(len(cur)<=50 and len(permits)<=100 and len(settled)<=50,'worker roster bound')
  earned=[]
  for owner,v in list(self.earned_candidates.items()):
   if not 0<=now-v['observed']<=20:self.earned_candidates.pop(owner,None);continue
   if self.independent.current_selected_profile_matches(v) is True:earned.append(v)
  self.seq+=1;issued=int(time());return packed(self.frame_key,OUT,dict(schema=OUT,scope=self.scope,boot=self.boot,sequence=self.seq,issued=issued,expires=issued+5,current=cur,permits=permits,settled=settled,earned=earned))
 def pump(self,folder,now,*,read_only=False):
  need(type(read_only)is bool,'explicit talent bootstrap mode')
  folder=Path(folder).absolute();a=folder.lstat();need(folder.resolve()==folder and stat.S_ISDIR(a.st_mode) and stat.S_IMODE(a.st_mode)==0o700,'private exact worker mailbox')
  if self.seq==0 and (folder/'latest.talent-frame').exists():
   prior=unpack(self.frame_key,OUT,private_read(folder/'latest.talent-frame',524288))
   need(prior.get('scope')==self.scope and prior.get('boot')==self.boot and prior.get('schema')==OUT and tick(prior.get('sequence')),'foreign worker frame on this boot')
   self.seq=prior['sequence']
  files=[] if read_only else sorted(folder.glob('*.talent-in'),key=lambda p:p.stat().st_mtime_ns)[:128]
  for p in files:
   raw=None
   try:
    raw=private_read(p,49152);need(p.name==sha256(raw).hexdigest()+'.talent-in','wrong immutable ingress filename');self.ingest(raw,now)
   except (Refused,ValueError,KeyError,TypeError): # refused source cannot become authority
    # Invalid input is not retried indefinitely; never delete an unstable or changed path.
    if raw is not None and private_read(p,49152)==raw:p.unlink()
   else:
    if private_read(p,49152)==raw:p.unlink()
  import tempfile
  fd,n=tempfile.mkstemp(prefix='.talent-',suffix='.tmp',dir=folder)
  try:
   with os.fdopen(fd,'wb') as f:f.write(self.frame(now));f.flush();os.fsync(f.fileno())
   os.replace(n,folder/'latest.talent-frame')
   d=os.open(folder,os.O_RDONLY|os.O_DIRECTORY)
   try:os.fsync(d)
   finally:os.close(d)
  finally:
   if os.path.exists(n):os.unlink(n)
