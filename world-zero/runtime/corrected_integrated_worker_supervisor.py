"""One private worker process on one exact selected/common SQLite deployment.
Zero-player bootstrap publishes read-only signed frames using actual native
saved clock; active work drains only its own typed authenticated ingress.
One lane denial never creates a fake success or starves unrelated workers."""
from dataclasses import dataclass
from pathlib import Path
from time import monotonic,time
from uuid import UUID
import json
from corrected_owner_fence import CorrectedOwnerFenceJournal,Plan,uid,sh,need,canonical
from corrected_owner_cache import CACHE,frame,publish
from corrected_owner_runtime_mux import CorrectedOwnerRuntimeMux
from corrected_talent_worker import CorrectedTalentWorker
from corrected_origin_worker_loop import OriginWorkerLoop
from corrected_ordinary_worker import Worker as OrdinaryWorker
from corrected_capture_runtime_loop import Loop as CaptureLoop
from selected_guardian_worker import GuardianFileWorker
from selected_faction_worker import FactionFileWorker
from selected_faction_membership_issuer import MembershipFileWorker
from corrected_profession_runtime_views import RuntimeViews
from corrected_progression_mailbox import ProgressionMailbox
from corrected_gear_read_control import CorrectedGearReadSpoolWorker
from corrected_ordinary_gear_transport import CorrectedOrdinaryGearTransport
from corrected_drop_native_worker import CorrectedDropNativeWorkerClock
from hmac import digest,compare_digest

@dataclass(frozen=True)
class Step:
    name:str
    result:str

class CorrectedIntegratedWorkerSupervisor:
 def __init__(self,shared,mux,boot,runtime,owner_cache_path,owner_cache_key,*,origin,talent,talent_folder,ordinary,capture,guardian,faction,membership,economy,progression,gear_read,gear_commands,drop,explicit=False):
  need(explicit is True and type(shared)is CorrectedOwnerFenceJournal and type(mux)is CorrectedOwnerRuntimeMux and shared.host is mux and mux.shared is shared and mux.sealed and uid(boot) and mux.boot==boot and sh(runtime),'exact actual single native worker boot')
  expected=(OriginWorkerLoop,CorrectedTalentWorker,OrdinaryWorker,CaptureLoop,GuardianFileWorker,FactionFileWorker,MembershipFileWorker,RuntimeViews,ProgressionMailbox,CorrectedGearReadSpoolWorker,CorrectedOrdinaryGearTransport,CorrectedDropNativeWorkerClock)
  actual=(origin,talent,ordinary,capture,guardian,faction,membership,economy,progression,gear_read,gear_commands,drop)
  need(all(type(v)is t for v,t in zip(actual,expected)),'complete typed actual worker roster')
  j=progression.worker.xp.j
  need(origin.w.s is shared and talent.shared is shared and ordinary.terminal.ingress.xp is progression.worker.xp and capture.host.pop.stock.shared is shared and guardian.worker.j is j and guardian.faction is faction.w and faction.w.j is j and membership.i.w is faction.w and economy.spool.worker.shared is shared and progression.worker.shared is shared and gear_commands.b.c is shared and gear_read.control.j is gear_commands.b.j and drop.worker.common is shared and capture.scheduler is not None,'cross-lane actual journal identity mismatch')
  core={*shared.keys.values(),shared._coordinator}
  need(type(owner_cache_key)is bytes and len(owner_cache_key)==32 and any(owner_cache_key) and owner_cache_key not in core and isinstance(owner_cache_path,Path) and owner_cache_path.is_absolute() and owner_cache_path.parent.resolve()==owner_cache_path.parent,'independent owner cache source')
  self.shared,self.boot,self.runtime,self.cache,self.key=shared,boot,runtime,owner_cache_path,owner_cache_key
  self.origin,self.talent,self.talent_folder,self.ordinary,self.capture,self.guardian,self.faction,self.membership,self.economy,self.progression,self.gear_read,self.gear_commands,self.drop=origin,talent,talent_folder,ordinary,capture,guardian,faction,membership,economy,progression,gear_read,gear_commands,drop
  self.seq=0;self.cache_at=-1.;self.cache_changes=-1;self.frontier=-1;self.callback=-1;self.active=False
 def _owner_plans(self):
  out=[]
  for raw, in self.shared.db.execute("SELECT plan FROM owner_operation WHERE state IN ('settled','expired') ORDER BY rowid DESC LIMIT 1024"):
   body=json.loads(raw);p=Plan(**{k:v for k,v in body.items() if k!='schema'});self.shared._scope(p);need(canonical(p.body())==raw,'changed release roster plan');out.append(p)
  return tuple(out)
 def owner_cache(self,force=False):
  # Wall time only controls cache lease refresh, never gameplay tick.
  t=monotonic()
  changes=self.shared.db.total_changes
  if self.cache_at>=0 and t-self.cache_at<.5 and (not force or changes==self.cache_changes):return None
  if self.seq==0 and self.cache.exists():
   from corrected_talent_worker import private_read
   r=private_read(self.cache,8_000_032);raw=r[32:];need(compare_digest(r[:32],digest(self.key,(CACHE+'\0').encode()+raw,'sha256')),'changed previous owner coordinator frame')
   v=json.loads(raw);need(v['boot']==self.boot and v['scope']==dict(world=self.shared.world,deployment=self.shared.deployment,stage=self.shared.stage,geometry=self.shared.geometry,packset=self.shared.packset,runtime=self.runtime) and canonical(v)==raw and type(v['sequence'])is int and v['sequence']>0,'foreign previous owner coordinator boot')
   self.seq=v['sequence']
  self.seq+=1;out=publish(self.cache,self.shared,self.runtime,self.boot,self.seq,self.key,self._owner_plans());self.cache_at=t;self.cache_changes=changes;return out
 @staticmethod
 def _run(rows,name,fn):
  try:fn();rows.append(Step(name,'checked'))
  except (ValueError,TypeError,KeyError,OSError,AttributeError) as e:rows.append(Step(name,'held: '+type(e).__name__))
 def step(self):
  rows=[];self._run(rows,'origin',self.origin.step);self._run(rows,'ordinary',self.ordinary.step);self._run(rows,'capture-control',self.capture.control_step)
  try:
   now,cb,bootstrap=self.ordinary._clock()
   need(now>=self.frontier and cb>=self.callback and (not self.active or not bootstrap),'native clock regressed or bootstrap reentered')
  except (ValueError,TypeError,KeyError,OSError):
   self._run(rows,'owner-cache',self.owner_cache);return tuple(rows)
  if now==self.frontier:
   self._run(rows,'owner-cache',self.owner_cache);return tuple(rows)
  self.frontier,self.callback=now,cb;boot=UUID(self.boot).hex
  if bootstrap:
   self._run(rows,'talent-read-only',lambda:self.talent.pump(self.talent_folder,now,read_only=True))
   self._run(rows,'guardian-room-read-only',lambda:self.guardian.room_frame(now,boot))
   self._run(rows,'faction-effect-read-only',lambda:self.faction.publish(now,boot))
   self._run(rows,'faction-issuer-read-only',lambda:self.membership.publish(now,boot))
   self._run(rows,'profession-read-only',lambda:self.economy.step_clock(read_only=True))
  else:
   self.active=True
   self._run(rows,'talent',lambda:self.talent.pump(self.talent_folder,now))
   self._run(rows,'membership',lambda:self.membership.poll(now,boot))
   self._run(rows,'faction',lambda:self.faction.poll(now,boot))
   self._run(rows,'guardian',lambda:self.guardian.poll(now,boot))
   self._run(rows,'profession',self.economy.step_clock)
   self._run(rows,'gear-read',lambda:self.gear_read.poll(now))
   self._run(rows,'gear-commands',lambda:self.gear_commands.poll(now))
   self._run(rows,'progression',self.progression.step)
   self._run(rows,'drop',self.drop.step)
   self._run(rows,'capture-artifacts',self.capture.artifact_step)
  self._run(rows,'owner-cache',lambda:self.owner_cache(force=True));return tuple(rows)
