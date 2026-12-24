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
from corrected_gear_death_transport import CorrectedGearDeathTransport
from corrected_drop_native_worker import CorrectedDropNativeWorkerClock
from corrected_owner_cache_publisher import CorrectedOwnerCachePublisher

@dataclass(frozen=True)
class Step:
    name:str
    result:str

class CorrectedIntegratedWorkerSupervisor:
 def __init__(self,shared,mux,boot,runtime,owner_cache_path,owner_cache_key,*,origin,talent,talent_folder,ordinary,capture,guardian,faction,membership,economy,progression,gear_read,gear_commands,gear_death,drop,publisher=None,signature=None,fishing=None,explicit=False):
  need(explicit is True and type(shared)is CorrectedOwnerFenceJournal and type(mux)is CorrectedOwnerRuntimeMux and shared.host is mux and mux.shared is shared and mux.sealed and uid(boot) and mux.boot==boot and sh(runtime),'exact actual single native worker boot')
  expected=(OriginWorkerLoop,CorrectedTalentWorker,OrdinaryWorker,CaptureLoop,GuardianFileWorker,FactionFileWorker,MembershipFileWorker,RuntimeViews,ProgressionMailbox,CorrectedGearReadSpoolWorker,CorrectedOrdinaryGearTransport,CorrectedGearDeathTransport,CorrectedDropNativeWorkerClock)
  actual=(origin,talent,ordinary,capture,guardian,faction,membership,economy,progression,gear_read,gear_commands,gear_death,drop)
  need(all(type(v)is t for v,t in zip(actual,expected)),'complete typed actual worker roster')
  j=progression.worker.xp.j
  need(origin.w.s is shared and talent.shared is shared and ordinary.terminal.ingress.xp is progression.worker.xp and capture.host.pop.stock.shared is shared and guardian.worker.j is j and guardian.faction is faction.w and faction.w.j is j and membership.i.w is faction.w and economy.spool.worker.shared is shared and progression.worker.shared is shared and gear_commands.b.c is shared and gear_death.worker.ordinary is gear_commands.b and gear_read.control.j is gear_commands.b.j and drop.worker.common is shared and capture.nursery is not None and capture.procurement is not None and capture.procurement.host is capture.host,'cross-lane actual journal identity mismatch')
  # A caller cannot seal a minimal subset then advertise a full integrated
  # roster. Verify each advertised lane resolves to the exact native evidence
  # source (not merely the same journal or a compatible method signature).
  prof=economy.spool.worker.live
  expected_sources={'ORIGIN':origin.w,'FIELD_USE':origin.w,'TALENT':talent,'XP':progression.worker,'DUNGEON_REWARD':progression.worker,'CAPTURE_STOCK':capture.host,'GEAR':gear_commands.b,'GEAR_CRAFT':gear_commands.b,'DROP':drop.worker}
  from corrected_integrated_worker_bootstrap import CORE_LANES
  paid_profession=CORE_LANES-set(expected_sources)
  expected_sources.update({k:prof for k in paid_profession})
  need(prof is not None and all(mux.sources.get(k)is source for k,source in expected_sources.items()),'missing actual integrated paid lane authority')
  if signature is None:need('SIGNATURE_CRAFT' not in mux.sources and getattr(gear_commands.b,'signature_move',None) is None and getattr(gear_read.control,'signature_visual_profile',None) is None,'cannot seal an unserved signature lane')
  else:
   from corrected_signature_private_transport import CorrectedSignaturePrivateTransport
   from corrected_signature_move_worker import CorrectedSignatureMoveWorker
   move=gear_commands.b.signature_move
   need(type(signature)is CorrectedSignaturePrivateTransport and signature.b.c is shared and signature.b.ordinary is gear_commands.b and mux.sources.get('SIGNATURE_CRAFT') is signature.b and type(move)is CorrectedSignatureMoveWorker and move.s is signature.b and move.b is gear_commands.b and move.c is shared and gear_read.control.signature_visual_profile==signature.b.visual_profile,'exact actual signature source, move worker, signed native profile and shared journal')
  self.signature=signature
  if fishing is None:need('FISHING' not in mux.sources,'cannot seal unserved Fishing lane')
  else:
   from corrected_fishing_runtime_worker import Spool,CorrectedFishingRuntimeWorker
   need(type(fishing)is Spool and type(fishing.worker)is CorrectedFishingRuntimeWorker and fishing.worker.shared is shared and fishing.worker.boot==boot and fishing.worker.runtime==runtime and mux.sources.get('FISHING') is fishing.worker,'exact independent Fishing source and shared native owner journal')
   fishing.exact()
  self.fishing=fishing

  core={*shared.keys.values(),shared._coordinator}
  need(type(owner_cache_key)is bytes and len(owner_cache_key)==32 and any(owner_cache_key) and owner_cache_key not in core and isinstance(owner_cache_path,Path) and owner_cache_path.is_absolute() and owner_cache_path.parent.resolve()==owner_cache_path.parent,'independent owner cache source')
  self.shared,self.boot,self.runtime,self.cache,self.key=shared,boot,runtime,owner_cache_path,owner_cache_key
  self.origin,self.talent,self.talent_folder,self.ordinary,self.capture,self.guardian,self.faction,self.membership,self.economy,self.progression,self.gear_read,self.gear_commands,self.gear_death,self.drop=origin,talent,talent_folder,ordinary,capture,guardian,faction,membership,economy,progression,gear_read,gear_commands,gear_death,drop
  if publisher is None:publisher=CorrectedOwnerCachePublisher(shared,mux,boot,runtime,owner_cache_path,owner_cache_key,explicit=True)
  need(type(publisher)is CorrectedOwnerCachePublisher and publisher.shared is shared and publisher.mux is mux and publisher.boot==boot and publisher.runtime==runtime and publisher.cache==owner_cache_path and publisher.key==owner_cache_key,'exact same first-phase owner publisher')
  self.publisher=publisher;self.frontier=-1;self.callback=-1;self.active=False
 def owner_cache(self,force=False):
  return self.publisher.step(force)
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
   if self.fishing is not None:self._run(rows,'fishing-cue-read-only',lambda:self.fishing.publish_cue(now))
  else:
   self.active=True
   # READY is an actual vanilla bite window: service its signed ingress before
   # slower economy, reward or membership work, then promptly publish any
   # durable owner transition. No wall-clock time can substitute for now.
   if self.fishing is not None:
    self._run(rows,'fishing',lambda:self.fishing.drain(now))
    self._run(rows,'fishing-owner-cache',lambda:self.owner_cache(force=True))
    self._run(rows,'fishing-cue',lambda:self.fishing.publish_cue(now))
   self._run(rows,'talent',lambda:self.talent.pump(self.talent_folder,now))
   self._run(rows,'membership',lambda:self.membership.poll(now,boot))
   self._run(rows,'faction',lambda:self.faction.poll(now,boot))
   self._run(rows,'guardian',lambda:self.guardian.poll(now,boot))
   self._run(rows,'profession',self.economy.step_clock)
   self._run(rows,'gear-death',lambda:self.gear_death.poll(now))
   self._run(rows,'gear-read',lambda:self.gear_read.poll(now))
   self._run(rows,'gear-commands',lambda:self.gear_commands.poll(now))
   if self.signature is not None:self._run(rows,'signature',lambda:self.signature.poll(now))
   self._run(rows,'progression',self.progression.step)
   self._run(rows,'drop',self.drop.step)
  self._run(rows,'owner-cache',lambda:self.owner_cache(force=True));return tuple(rows)

class CorrectedIntegratedArtifactSupervisor:
 """Separate process-local capture artifact drain. Do not call this from the
 main coordinator tick: native saved-artifact proof may scan the entire world.
 A separate actual capture journal connection uses the same independently
 pinned native clock/boot and performs only the artifact lane."""
 def __init__(self,loop,boot,scope,*,explicit=False):
  need(explicit is True and type(loop)is CaptureLoop and loop.scheduler is not None and loop.host.boot==UUID(boot).hex and loop.host.pop.scope==scope,'exact independent artifact worker scope')
  self.loop=loop
 def step(self):
  return self.loop.artifact_step(limit=1)

class CorrectedIntegratedClassFieldSupervisor:
 """Separate process-local field worker: a full native absence scan may be
 slow and must never delay capture, progression or owner-control publication.
 The same actual signed native saved clock is the only tick source."""
 def __init__(self,worker,clock,boot,runtime,*,explicit=False):
  from corrected_class_field_file_worker import FileWorker
  from corrected_capture_runtime_loop import ClockSource
  need(explicit is True and type(worker)is FileWorker and type(clock)is ClockSource and uid(boot) and sh(runtime) and clock.host.boot==UUID(boot).hex and worker.boot==UUID(boot).hex and worker.runtime==runtime and worker.field.j is clock.host.pop.j and worker.field.p is clock.host.pop.physical,'exact shared class field/native clock and physical-mode authority')
  self.worker,self.clock=worker,clock;self.frontier=-1;self.callback=-1;self.active=False
 def step(self):
  v=self.clock.read();now,cb,bootstrap=v['tick'],v['callbackTick'],v['bootstrap']
  need(now>=self.frontier and cb>=self.callback and (not self.active or not bootstrap),'class field native clock regressed or bootstrap reentry')
  if now==self.frontier:return None
  if bootstrap:self.worker.status(now) # no ingress, generation, tickets or terminal writes
  else:self.worker.pump(now,limit=8);self.active=True
  self.frontier,self.callback=now,cb;return now
