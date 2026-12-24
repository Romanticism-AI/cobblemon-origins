"""Independent optional six-site class-field worker supervisor.
No caller-supplied tick, bootstrap writes no native generation/terminal.
The actual capture clock and shared SQLite physical fence are retained.
"""
from uuid import UUID
from native_stage33_scheduler import need,hashid,digest
from corrected_physical_mode_fence import SUPPORT_FIELD_SITES
from corrected_support_field_file_worker import FileWorker
from corrected_capture_runtime_loop import ClockSource
class CorrectedIntegratedSupportFieldSupervisor:
 def __init__(self,workers,clock,boot,runtime,*,explicit=False):
  need(explicit is True and type(workers)is dict and set(workers)==set(SUPPORT_FIELD_SITES) and type(clock)is ClockSource and isinstance(boot,str) and str(UUID(boot))==boot and hashid(runtime),'exact six support field worker scope')
  boot_hex=UUID(boot).hex
  need(clock.host.boot==boot_hex and all(type(w)is FileWorker and w.field.slot==slot and w.boot==boot_hex and w.runtime==runtime and w.field.j is clock.host.pop.j and w.field.p is clock.host.pop.physical and digest(clock.key) not in set(w.field.sitePins.values())|set(w.workerPins.values()) for slot,w in workers.items()),'foreign support site worker/clock/shared physical authority')
  roots=[w.root for w in workers.values()];need(len(set(roots))==4 and all(not a.is_relative_to(b) and not b.is_relative_to(a) for i,a in enumerate(roots) for b in roots[i+1:]),'overlapping support mailbox roots')
  self.workers=dict(sorted(workers.items()));self.clock=clock;self.frontier=-1;self.callback=-1;self.active=False;self.cursor=0
 def step(self):
  v=self.clock.read();now,cb,bootstrap=v['tick'],v['callbackTick'],v['bootstrap']
  need(now>=self.frontier and cb>=self.callback and (not self.active or not bootstrap),'class field support native clock regressed or bootstrap reentry')
  if now==self.frontier:return None
  # Refresh signed status of every reviewed site even on a bootstrap clock.
  # Rotate bounded ingress processing order, no unapproved extra site.
  sites=list(self.workers.values());rot=sites[self.cursor:]+sites[:self.cursor]
  for w in rot:w.status(now)
  if not bootstrap:
   for w in rot:w.pump_control(now,limit=4)
   self.active=True
  self.cursor=(self.cursor+1)%len(sites);self.frontier,self.callback=now,cb;return now

class CorrectedIntegratedSupportFieldArtifactSupervisor:
 """Separate process per exact site; never called from status/control step."""
 def __init__(self,worker,clock,boot,runtime,*,explicit=False):
  need(explicit is True and type(worker)is FileWorker and worker.field.slot in SUPPORT_FIELD_SITES and worker.absence is not None and type(clock)is ClockSource and isinstance(boot,str) and str(UUID(boot))==boot and hashid(runtime),'exact independent field artifact scope')
  need(clock.host.boot==UUID(boot).hex and worker.boot==UUID(boot).hex and worker.runtime==runtime and worker.field.j is clock.host.pop.j and worker.field.p is clock.host.pop.physical and digest(clock.key) not in set(worker.field.sitePins.values())|set(worker.workerPins.values()),'foreign artifact site/native clock/shared physical fence')
  self.worker,self.clock=worker,clock;self.frontier=-1;self.callback=-1;self.active=False
 def step(self):
  v=self.clock.read();now,cb,bootstrap=v['tick'],v['callbackTick'],v['bootstrap']
  need(now>=self.frontier and cb>=self.callback and (not self.active or not bootstrap),'field artifact clock regression')
  if now==self.frontier:return None
  if not bootstrap:self.worker.pump_artifact(now,clock=self.clock);self.active=True
  self.frontier,self.callback=now,cb;return now
