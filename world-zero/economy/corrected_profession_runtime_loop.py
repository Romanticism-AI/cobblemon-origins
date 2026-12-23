"""Actual boot-bound world-clock driven profession worker spool.
Uses the existing independent native Woodland clock (common exact world,
not fabricated wall time). No server boot, activation, or inferred settlement.
The central owner-cache publisher may consume release_plans from this worker;
this loop never replaces another lane's coordinator frame.
"""
from corrected_profession_worker import Worker,Spool,LIVE,plan_doc
from corrected_owner_fence import need
from corrected_capture_runtime_loop import ClockSource
from uuid import UUID

class Loop:
 def __init__(self,worker,spool,clock,*,explicit=False):
  need(explicit is True and type(worker)is Worker and worker.live is not None and type(spool)is Spool and spool.worker is worker and type(clock)is ClockSource,'actual boot-bound profession worker and signed native clock')
  source=clock.host.pop.stock.shared
  need((source.world,source.deployment,source.stage,source.geometry,source.packset)==(worker.shared.world,worker.shared.deployment,worker.shared.stage,worker.shared.geometry,worker.shared.packset) and str(UUID(clock.host.boot))==worker.live.boot,'foreign actual native clock')
  self.worker,self.spool,self.clock=worker,spool,clock
  self.frontier=None
 def step(self,limit=16):
  v=self.clock.read();now,callback=v['tick'],v['callbackTick']
  if self.frontier is not None:
   need(now>=self.frontier[0] and callback>=self.frontier[1],'actual clock regressed')
   if now==self.frontier[0]:return None
  result=self.spool.drain(now,limit);self.frontier=(now,callback);return result
 def release_plans(self,limit=1024):
  need(type(limit)is int and 1<=limit<=1024,'bounded actual terminal plans')
  rows=self.worker.db.execute("SELECT plan FROM pending WHERE phase IN ('SETTLED','EXPIRED') ORDER BY rowid DESC LIMIT ?",(limit,)).fetchall()
  plans=tuple(plan_doc(r[0]) for r in rows)
  for p in plans:self.worker.shared._cache_verify(p);need(self.worker.shared.release_permit(p) is not None,'worker release not durably settled')
  return plans
