"""One exact common corrected owner journal, many independent actual source
lanes. No worker may replace the common host with itself, and no unbound lane
or historical fixture can authorize a native owner effect."""
from corrected_owner_fence import CorrectedOwnerFenceJournal,Plan,Settlement,LANES,need,uid
from uuid import UUID
class CorrectedOwnerRuntimeMux:
 def __init__(self,boot,*,explicit=False):
  need(explicit is True and uid(boot),'explicit corrected native boot mux');self.boot=boot;self.shared=None;self.sources={};self.sealed=False;self.retired=False
 def attach(self,shared):
  need(not self.retired and self.shared is None and type(shared)is CorrectedOwnerFenceJournal and shared.host is self and self.boot not in (shared.world,shared.deployment),'exact common corrected owner journal')
  self.shared=shared;return self
 def _bind(self,source,lanes,shared):
  need(not self.retired and not self.sealed and self.shared is shared and shared is not None and shared.host is self and lanes and set(lanes)<=LANES and all(k not in self.sources for k in lanes),'distinct exact common lane binding')
  need(all(callable(getattr(source,n,None)) for n in ('current_authenticated','exclusive_native_freeze','no_native_dispatch','independently_durable_lane_commit')),'complete independent lane evidence')
  epoch=getattr(source,'boot',None)
  if epoch is not None:need(str(UUID(str(epoch)))==self.boot,'foreign native source boot')
  self.sources.update({k:source for k in lanes});return True
 def bind_origin(self,source):
  from corrected_origin_worker import CorrectedOriginWorker
  need(type(source)is CorrectedOriginWorker,'actual corrected origin worker');return self._bind(source,('ORIGIN','FIELD_USE'),source.s)
 def bind_talent(self,source):
  from corrected_talent_worker import CorrectedTalentWorker
  need(type(source)is CorrectedTalentWorker,'actual corrected talent worker');return self._bind(source,('TALENT',),source.shared)
 def bind_progression(self,source):
  from corrected_progression_worker import CorrectedProgressionWorker
  need(type(source)is CorrectedProgressionWorker,'actual progression worker');return self._bind(source,('XP','DUNGEON_REWARD'),source.shared)
 def bind_capture(self,source):
  from corrected_capture_runtime_worker_host import Host
  need(type(source)is Host,'actual capture host');return self._bind(source,('CAPTURE_STOCK',),source.pop.stock.shared)
 def bind_gear(self,source):
  from corrected_ordinary_gear_worker import CorrectedOrdinaryGearWorker
  need(type(source)is CorrectedOrdinaryGearWorker,'actual ordinary gear worker');return self._bind(source,('GEAR','GEAR_CRAFT'),source.c)
 def bind_signature(self,source):
  from corrected_signature_private_worker import CorrectedSignaturePrivateWorker
  need(type(source)is CorrectedSignaturePrivateWorker and source.ordinary.c is source.c and self.sources.get('GEAR') is source.ordinary,'exact independently constructed signature worker joins actual ordinary title source')
  return self._bind(source,('SIGNATURE_CRAFT',),source.c)
 def bind_drop(self,source):
  from corrected_drop_native_worker import CorrectedDropNativeWorker
  need(type(source)is CorrectedDropNativeWorker and source.drop is not None,'actual drop worker and durable journal');return self._bind(source,('DROP',),source.common)
 def bind_fishing(self,source):
  from corrected_fishing_runtime_worker import CorrectedFishingRuntimeWorker
  need(type(source)is CorrectedFishingRuntimeWorker and source.physical.paid is source.paid,'actual distinct corrected Fishing worker');return self._bind(source,('FISHING',),source.shared)
 def bind_profession(self,source,adapters):
  from corrected_profession_worker import LiveOwnerEvidence,StarterAdapters
  need(type(source)is LiveOwnerEvidence and type(adapters)is StarterAdapters and source.adapters is None,'exact actual profession sources')
  lanes={'TOOL_ISSUE','HARVEST'}
  optional={'kit':('STARTER_REPAIR_CRAFT',),'recurring':('TOOL_REPAIR_CRAFT','TOOL_REPAIR_USE'),'brace':('FROSTIRON_BRACE',),'food':('FOOD_HARVEST',),'cook':('COOK',),'alchemy':('ALCHEMY',),'salve':('ALCHEMY_USE',),'workshop':('WORKSHOP',),'commercial':('FROSTIRON_TOOL','FROSTIRON_HARVEST','FROSTIRON_FORGE')}
  for name,actual in optional.items():
   if getattr(adapters,name) is not None:lanes.update(actual)
  return self._bind(source,lanes,adapters.shared)
 def has_source(self,source):return any(x is source for x in self.sources.values())
 def seal(self,required):
  need(not self.retired and not self.sealed and self.shared is not None and type(required) in (list,tuple,set,frozenset) and set(required)<=set(self.sources) and set(required),'missing required independently bound native lanes')
  self.sealed=True;return frozenset(self.sources)
 def retire(self):
  self.retired=True;self.sealed=False;self.sources.clear()
 def _source(self,p):
  if self.retired or not self.sealed or type(p)is not Plan or not p.valid() or self.shared is None or self.shared.host is not self:return None
  try:self.shared._scope(p);return self.sources.get(p.lane)
  except (ValueError,TypeError,AttributeError):return None
 def _call(self,p,name,*args):
  s=self._source(p)
  try:return s is not None and getattr(s,name)(*args) is True
  except (ValueError,TypeError,KeyError,AttributeError):return False
 def current_authenticated(self,p,now):return self._call(p,'current_authenticated',p,now)
 def exclusive_native_freeze(self,p,now):return self._call(p,'exclusive_native_freeze',p,now)
 def no_native_dispatch(self,p):return self._call(p,'no_native_dispatch',p)
 def independently_durable_lane_commit(self,s):return type(s)is Settlement and s.valid() and self._call(s.plan,'independently_durable_lane_commit',s)
 def independently_authorized_corrected_gear_plan(self,g):
  try:
   p=g.owner_plan;return p.lane in ('GEAR','GEAR_CRAFT') and self._call(p,'independently_authorized_corrected_gear_plan',g)
  except (AttributeError,ValueError,TypeError):return False
 def independently_durable_corrected_gear_receipt(self,r,seal):
  try:
   p=r.plan.owner_plan;return p.lane in ('GEAR','GEAR_CRAFT') and self._call(p,'independently_durable_corrected_gear_receipt',r,seal)
  except (AttributeError,ValueError,TypeError):return False
 def independent_joint_native_commit(self,a,b):
  # No joint authority from a single-party worker or another lane.
  return False
