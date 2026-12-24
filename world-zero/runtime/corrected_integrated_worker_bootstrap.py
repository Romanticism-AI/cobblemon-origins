"""Explicit two-phase common worker boot. This coordinator never fabricates
a permit, an elapsed gameplay tick, a native registry readback or a worker.
First phase may expose only the signed read-only owner cache. The actual
native registry can then be observed and the concrete workers constructed.
Only after the strict complete mux roster is bound may control work begin.
"""
from corrected_owner_fence import CorrectedOwnerFenceJournal,need,uid,sh
from corrected_owner_runtime_mux import CorrectedOwnerRuntimeMux
from corrected_owner_cache_publisher import CorrectedOwnerCachePublisher
CORE_LANES=frozenset(('ORIGIN','FIELD_USE','TALENT','XP','DUNGEON_REWARD','CAPTURE_STOCK','GEAR','GEAR_CRAFT','DROP','TOOL_ISSUE','HARVEST','STARTER_REPAIR_CRAFT','TOOL_REPAIR_CRAFT','TOOL_REPAIR_USE','WORKSHOP','COOK','ALCHEMY','ALCHEMY_USE','FOOD_HARVEST','FROSTIRON_TOOL','FROSTIRON_HARVEST','FROSTIRON_FORGE','FROSTIRON_BRACE'))
class CorrectedIntegratedWorkerBootstrap:
 def __init__(self,shared,mux,boot,runtime,owner_cache_path,owner_cache_key,*,explicit=False):
  need(explicit is True and type(shared)is CorrectedOwnerFenceJournal and type(mux)is CorrectedOwnerRuntimeMux and shared.host is mux and mux.shared is shared and not mux.sealed and uid(boot) and mux.boot==boot and sh(runtime),'exact unsealed native owner boot')
  self.shared,self.mux,self.boot,self.runtime=shared,mux,boot,runtime
  self.publisher=CorrectedOwnerCachePublisher(shared,mux,boot,runtime,owner_cache_path,owner_cache_key,explicit=True)
  self.supervisor=None;self.retired=False
 def read_only_step(self):
  need(not self.retired and self.supervisor is None and not self.mux.sealed,'first-phase cache only')
  return self.publisher.step()
 def prepare_capture(self,selected,physical,ranks,paths,keys,approvals,terrain,providers,cobblemon,policy_raw,*,create=False):
  from corrected_capture_worker_factory import assemble
  need(not self.retired and self.supervisor is None and not self.mux.sealed and self.publisher.seq>0 and 'CAPTURE_STOCK' not in self.mux.sources,'first phase must precede exact capture registry/source assembly')
  # assemble reads actual native stage, bootstrap clock and stock registry
  # receipt; caller has no option to supply a gameplay tick or fake readiness.
  return assemble(self.shared,self.mux,selected,physical,ranks,paths,keys,approvals,self.boot,self.runtime,terrain,providers,cobblemon,policy_raw,create=create,artifact_only=False,explicit=True)
 def complete(self,*,origin,talent,talent_folder,ordinary,capture,guardian,faction,membership,economy,progression,gear_read,gear_commands,gear_death,drop,signature=None,fishing=None):
  need(not self.retired and self.supervisor is None and not self.mux.sealed and self.publisher.seq>0,'actual first-phase owner cache must exist')
  required=CORE_LANES|({'SIGNATURE_CRAFT'} if signature is not None else set())|({'FISHING'} if fishing is not None else set())
  # Do not seal unserved lanes. This precheck is duplicated inside the
  # concrete supervisor using actual typed owner evidence, not a caller label.
  need(required<=set(self.mux.sources) and ('SIGNATURE_CRAFT' in self.mux.sources)==(signature is not None) and ('FISHING' in self.mux.sources)==(fishing is not None),'incomplete exact integrated mux')
  from corrected_integrated_worker_supervisor import CorrectedIntegratedWorkerSupervisor
  self.mux.seal(required)
  try:
   self.supervisor=CorrectedIntegratedWorkerSupervisor(self.shared,self.mux,self.boot,self.runtime,self.publisher.cache,self.publisher.key,origin=origin,talent=talent,talent_folder=talent_folder,ordinary=ordinary,capture=capture,guardian=guardian,faction=faction,membership=membership,economy=economy,progression=progression,gear_read=gear_read,gear_commands=gear_commands,gear_death=gear_death,drop=drop,signature=signature,fishing=fishing,publisher=self.publisher,explicit=True)
  except Exception:
   # A sealed but contradictory roster cannot silently reopen or accept
   # requests. The operator must create a fresh exact reviewed boot.
   self.retired=True;self.mux.retire();raise
  return self.supervisor
 def step(self):
  need(not self.retired and self.supervisor is not None and self.mux.sealed,'not an active integrated owner worker')
  return self.supervisor.step()
