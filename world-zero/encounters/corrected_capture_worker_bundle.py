"""Actual capture worker control envelope: native receipt drain, independently
durable stock start/recovery, removal and capture save work. Explicit private
worker only; no game boot, no fake native actor, no player mutation."""
from pathlib import Path
import json,hmac,os,stat,secrets
from corrected_capture_population import *
from corrected_capture_worker import Worker
from corrected_capture_saved_artifact import STAGE
BUNDLE='ORIGINS-STAGE33-CORRECTED-CAPTURE-WORKER-BUNDLE-V1'
WIRE='ORIGINS-STAGE33-CORRECTED-CAPTURE-WORKER-BUNDLE-FILE-V1'
def wire(raw,tag):return dict(raw=raw.hex(),tag=macstr(tag))
def common(p):return wire(p.payload,p.tag)
class Bundle:
 def __init__(self,worker,artifact,root,actor_gate,*,explicit=False):
  from corrected_capture_saved_artifact import CorrectedCaptureSavedArtifact
  from corrected_capture_actor_gate import Authority as GateAuthority
  need(explicit is True and type(worker)is Worker and type(artifact)is CorrectedCaptureSavedArtifact and artifact.pop is worker.pop and type(actor_gate)is GateAuthority and actor_gate.pop is worker.pop and type(root)is type(Path()) and root.is_absolute() and root.resolve(strict=True)==root,'explicit independent corrected capture worker bundle')
  need(worker.projection_key not in (artifact.stage_key,artifact.export_key,actor_gate.origin_key,actor_gate.earned_key,actor_gate.gate_key),'independent capture projection/actor/artifact keys')
  st=root.stat();need(stat.S_ISDIR(st.st_mode) and stat.S_IMODE(st.st_mode)==0o700 and st.st_uid==os.geteuid(),'private native worker control root')
  self.worker,self.pop,self.artifact,self.root=worker,worker.pop,artifact,root;self.pin=(st.st_dev,st.st_ino);self.cursor=None;self.actor_gate=actor_gate
  self.pop.j.db.execute('CREATE TABLE IF NOT EXISTS corrected_capture_bundle_sequence(boot TEXT PRIMARY KEY,sequence INTEGER NOT NULL,tick INTEGER NOT NULL)')
  self.pop.j.db.execute('CREATE TABLE IF NOT EXISTS corrected_capture_actor_gate_issued(sha TEXT PRIMARY KEY,actor TEXT NOT NULL,expires INTEGER NOT NULL,raw BLOB NOT NULL,mac TEXT NOT NULL)')
 def _root(self):
  s=self.root.stat();need(self.root.resolve(strict=True)==self.root and (s.st_dev,s.st_ino)==self.pin and stat.S_IMODE(s.st_mode)==0o700 and s.st_uid==os.geteuid(),'changed private native worker control root')
 def step(self,stage_raw,stage_tag,now,limit=8):
  need(type(limit)is int and 1<=limit<=16,'bounded actual native capture worker')
  s=auth(stage_raw,stage_tag,self.artifact.stage_key,STAGE);need(set(s)=={'scope','boot','policySha','rootPathSha','rootDevice','rootInode','issuedTick','expiresTick','nativeInstallationProofSha'} and s['scope']==self.pop.scope and s['policySha']==self.pop.a['policySha'] and hexid(s['boot']) and hashid(s['nativeInstallationProofSha']) and ticks(s['issuedTick'])<=ticks(now)<=ticks(s['expiresTick'])<=s['issuedTick']+1200 and stable(self.worker.host.current_capture_worker_stage,s,now) is True,'actual independently current native capture source stage')
  self.worker.drain(now,limit=min(64,limit*4));actions=[]
  with self.pop.j.txn():
   self.pop._gate(now);rows=self.pop.j.db.execute("SELECT slot,generation,state,reason FROM corrected_capture_generation WHERE state<>'retired' ORDER BY slot,generation").fetchall()
  if self.cursor is not None:rows=[x for x in rows if x[:2]>self.cursor]+[x for x in rows if x[:2]<=self.cursor]
  for slot,gen,state,reason in rows[:limit]:
   self.cursor=(slot,gen);r,p=self.worker._retained(slot,gen,now);actor=p['actor']
   def emit(kind,raw,tag):actions.append(dict(kind=kind,actor=actor,slot=slot,generation=gen,wire=wire(raw,tag)))
   def permit(kind,p):emit(kind,p.payload,p.tag)
   try:
    if state=='seated':
     permit('THROW_STARTED',self.worker.start_throw(slot,gen,now))
     try:
      ready=self.worker.confirm_throw(slot,gen,now);projection=self.worker.write_projection(slot,gen,now);emit('THROW_READY',*ready);emit('WRITE_PROJECTION',*projection)
     except ValueError:pass # native STARTED install not yet acknowledged
    elif state in ('debited','terminal','missed','removed'):
     try:permit('THROW_SETTLED',self.worker.recover_throw(slot,gen,now))
     except (ValueError,KeyError):pass # actual same-file stock receipt not yet available
     if state=='debited' and getattr(self.pop,'return_offers',None) is not None:
      try:
       pending_offer=self.pop.j.db.execute('SELECT plan FROM corrected_capture_return_offer WHERE slot=? AND generation=?',(slot,gen)).fetchone()
       if pending_offer is not None:
        from corrected_owner_fence import Plan
        x=json.loads(pending_offer[0]);x.pop('schema');plan=Plan(**x)
        if now>plan.expires:
         permit('RETURN_EXPIRED',self.pop.return_offers.cancel_expired(slot,gen,now));continue
       permit('RETURN_STARTED',self.pop.return_offers.start(slot,gen,now,self.worker.host))
       try:
        ready=self.pop.return_offers.confirm(slot,gen,self.worker.host,now);projection=self.worker.write_projection(slot,gen,now,returned=True);emit('RETURN_READY',*ready);emit('WRITE_PROJECTION',*projection)
       except ValueError:pass
      except ValueError:pass
     if state=='terminal' and reason=='NATIVE_CAPTURE_FAILED':emit('FAILED_REMOVAL',*self.pop.failure_permit(slot,gen,now))
     elif state=='terminal' and reason=='NATIVE_CAPTURE_MISSED_RETURN':
      row=self.pop.j.db.execute('SELECT return_plan FROM corrected_capture_return WHERE slot=? AND generation=?',(slot,gen)).fetchone();need(row is not None,'actual durable missed stock plan missing')
      from corrected_owner_fence import Plan
      q=json.loads(row[0]);q.pop('schema');plan=Plan(**q);release=self.pop.stock.shared.release_permit(plan);need(release is not None,'actual returned stock release missing')
      permit('RETURN_SETTLED',release);emit('MISSED_REMOVAL',*self.pop.miss_permit(slot,gen,plan,now))
   except (ValueError,TypeError,KeyError,OSError):continue # exact independent source remains held
  if getattr(self.pop,'requests',None) is not None:
   for raw,tag in self.pop.requests.pending_acks(now)[:limit]:
    q=auth(raw,tag,self.pop.keys['witness'],'ORIGINS-STAGE33-CORRECTED-CAPTURE-PLAYER-REQUEST-ACK-V1');actions.append(dict(kind='REQUEST_RESERVED',actor=q['actor'],slot=q['slot'],generation=q['generation'],wire=wire(raw,tag)))
  if getattr(self.pop,'return_offers',None) is not None:
   for raw,tag in self.pop.return_offers.pending_acks(now)[:limit]:
    q=auth(raw,tag,self.pop.keys['witness'],'ORIGINS-STAGE33-CORRECTED-MISSED-RETURN-RESERVED-V1');seat=q['seat'];actions.append(dict(kind='RETURN_RESERVED',actor=seat['actor'],slot=seat['slot'],generation=seat['generation'],wire=wire(raw,tag)))
  if getattr(self.pop,'return_offers',None) is not None:
   # Independently expired exact unstarted return may be replayed until the
   # active native lock receives the coordinator release, never as a refund.
   for slot,gen,nonce,raw,tag in self.pop.j.db.execute("SELECT e.slot,e.generation,e.nonce,e.raw,e.mac FROM corrected_capture_return_offer_expired e JOIN corrected_capture_generation g ON g.slot=e.slot AND g.generation=e.generation WHERE g.state='debited' AND NOT EXISTS(SELECT 1 FROM corrected_capture_return_offer o WHERE o.slot=e.slot AND o.generation=e.generation) ORDER BY e.rowid DESC LIMIT ?",(limit,)):
    try:
     from corrected_capture_return_offer import EXPIRED
     x=auth(raw,tag,self.pop.keys['witness'],EXPIRED);p=x['plan'];release=self.pop.return_offers.expired_ack(nonce,now)
     from uuid import UUID
     if not any(z['kind']=='RETURN_EXPIRED' and z['slot']==slot and z['generation']==gen for z in actions):actions.append(dict(kind='RETURN_EXPIRED',actor=UUID(p['owner']).hex,slot=slot,generation=gen,wire=common(release)))
    except (ValueError,TypeError,KeyError,OSError):continue
  if self.pop.custody is not None:
   with self.pop.j.txn():
    self.pop._gate(now);clear=self.pop.custody.pending_locked(now)
   for row in clear[:limit]:
    try:
     q=stable(self.worker.host.current_native_custody_session,row,now)
     if q is None:continue
     raw,tag=self.pop.custody.permit(row['slot'],row['generation'],q['session'],q['nonce'],self.worker.host,now)
     actions.append(dict(kind='CUSTODY_CLEAR',actor=row['actor'],slot=row['slot'],generation=row['generation'],wire=wire(raw,tag)))
    except (ValueError,TypeError,KeyError,OSError):continue
   from corrected_capture_custody_clear import CLEAR_SAVED,CLEAR_ACK
   # ACK is a distinct independently signed marker-free save proof. Native
   # clears the exact local pending marker only; no new owned grant.
   for slot,gen,raw,tag in self.pop.j.db.execute("SELECT slot,generation,saved,saved_mac FROM corrected_capture_custody_clear WHERE state='cleared' ORDER BY slot,generation"):
    try:
     saved=auth(raw,tag,self.pop.custody.saved_key,CLEAR_SAVED)
     if not saved['observed']<=now<=saved['observed']+120:continue
     ar,at=self.pop.custody.ack(slot,gen,now);ack=auth(ar,at,self.pop.custody.saved_key,CLEAR_ACK)
     if len(actions)>=128:break
     actions.append(dict(kind='CUSTODY_ACK',actor=ack['actor'],slot=slot,generation=gen,wire=wire(ar,at)))
    except (ValueError,TypeError,KeyError,OSError):continue
  frame=wire(*self.worker.control(now));roster=wire(*self.pop.pending_owned_roster(now));pending=self.pop.pending_native_terminals(now)
  source=stable(self.worker.host.current_native_profile_wires,now);need(type(source)is tuple and len(source)<=100,'bounded independently signed actual native profile roster');actor_gates=[];seen=set()
  for raw,tag,kind in source:
   try:
    gr,gt=self.actor_gate.issue(raw,tag,kind,now);g=auth(gr,gt,self.actor_gate.gate_key,'ORIGINS-STAGE33-CORRECTED-CAPTURE-ACTOR-GATE-V1');need(g['actor'] not in seen,'ambiguous native actor gate');seen.add(g['actor']);actor_gates.append(wire(gr,gt))
    with self.pop.j.txn():
     self.pop._gate(now);old=self.pop.j.db.execute('SELECT actor,expires,raw,mac FROM corrected_capture_actor_gate_issued WHERE sha=?',(digest(gr),)).fetchone();entry=(g['actor'],g['expires'],gr,macstr(gt))
     if old is None:self.pop.j.db.execute('INSERT INTO corrected_capture_actor_gate_issued VALUES(?,?,?,?,?)',(digest(gr),*entry))
     else:need(old==entry,'changed exact issued actor gate')
   except (ValueError,TypeError,KeyError):continue
  need(len(actions)<=128,'bounded actual native command bundle')
  with self.pop.j.txn():
   self.pop._gate(now);self.pop.j.db.execute('DELETE FROM corrected_capture_actor_gate_issued WHERE expires<?',(max(0,now-1200),));old=self.pop.j.db.execute('SELECT sequence,tick FROM corrected_capture_bundle_sequence WHERE boot=?',(s['boot'],)).fetchone();need(old is None or now>=old[1],'native worker saved tick regressed')
   seq=1 if old is None else old[0]+1;self.pop.j.db.execute('INSERT INTO corrected_capture_bundle_sequence VALUES(?,?,?) ON CONFLICT(boot) DO UPDATE SET sequence=excluded.sequence,tick=excluded.tick',(s['boot'],seq,now))
  body=dict(scope=self.pop.scope,boot=s['boot'],sequence=seq,observed=now,expires=min(now+20,s['expiresTick']),frame=frame,roster=roster,actorGates=actor_gates,pending=list(pending),actions=actions)
  raw,tag=wrap(BUNDLE,body,self.pop.keys['witness']);need(len(raw)<=1_000_000,'actual native worker control bundle size')
  self.publish(raw,tag);return seq
 def publish(self,raw,tag):
  self._root();auth_limit=2_100_000;doc=canonical([WIRE,wire(raw,tag)]);need(len(doc)<=auth_limit,'bounded private native worker control bytes')
  tmp=self.root/('.control-'+secrets.token_hex(16)+'.tmp');fd=os.open(tmp,os.O_WRONLY|os.O_CREAT|os.O_EXCL|os.O_NOFOLLOW,0o600)
  try:
   with os.fdopen(fd,'wb') as f:f.write(doc);f.flush();os.fsync(f.fileno())
   self._root();os.replace(tmp,self.root/'current.bundle');df=os.open(self.root,os.O_RDONLY|os.O_DIRECTORY|os.O_NOFOLLOW)
   try:os.fsync(df)
   finally:os.close(df)
   self._root()
  finally:
   if tmp.exists():tmp.unlink()
