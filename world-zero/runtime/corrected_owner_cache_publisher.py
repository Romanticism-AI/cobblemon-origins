"""Read-only first-phase owner cache for actual boot before action workers exist.
No native lane can reserve, start or settle until the independent mux is sealed.
The exact persisted sequence is adopted by the full supervisor, not reset.
"""
from pathlib import Path
from time import monotonic
import json
from hmac import digest,compare_digest
from corrected_owner_fence import CorrectedOwnerFenceJournal,Plan,uid,sh,need,canonical
from corrected_owner_cache import CACHE,publish
from corrected_owner_runtime_mux import CorrectedOwnerRuntimeMux

class CorrectedOwnerCachePublisher:
 def __init__(self,shared,mux,boot,runtime,path,key,*,explicit=False):
  need(explicit is True and type(shared)is CorrectedOwnerFenceJournal and type(mux)is CorrectedOwnerRuntimeMux and shared.host is mux and mux.shared is shared and uid(boot) and mux.boot==boot and sh(runtime),'exact actual coordinator boot')
  core={*shared.keys.values(),shared._coordinator}
  need(type(key)is bytes and len(key)==32 and any(key) and key not in core and isinstance(path,Path) and path.is_absolute() and path.parent.resolve()==path.parent,'independent owner cache source')
  self.shared,self.mux,self.boot,self.runtime,self.cache,self.key=shared,mux,boot,runtime,path,key
  self.seq=0;self.cache_at=-1.;self.cache_changes=-1
 def _owner_plans(self):
  out=[]
  for raw, in self.shared.db.execute("SELECT plan FROM owner_operation WHERE state IN ('settled','expired') ORDER BY rowid DESC LIMIT 1024"):
   body=json.loads(raw);p=Plan(**{k:v for k,v in body.items() if k!='schema'});self.shared._scope(p);need(canonical(p.body())==raw,'changed release roster plan');out.append(p)
  return tuple(out)
 def step(self,force=False):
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
