"""Read-only typed corrected cross-lane profession XP; no native scores or grants."""
from corrected_owner_fence import CorrectedOwnerFenceJournal,Plan,canonical,need
from corrected_starter_harvest import Journal as Starter
from corrected_lockbank_paid import Journal as Lockbank
from corrected_workshop_paid import Journal as Workshop
import json
class CommercialRanks:
 def __init__(self,shared,starter,lockbank,workshop,*,capture=None):
  need(type(shared)is CorrectedOwnerFenceJournal and type(starter)is Starter and type(lockbank)is Lockbank and type(workshop)is Workshop and starter.shared is shared and lockbank.shared is shared and workshop.shared is shared,'exact typed corrected profession sources')
  self.shared=shared;self.starter=starter;self.lockbank=lockbank;self.workshop=workshop;self.capture=None
  if capture is not None:self.attach_capture(capture)
 def attach_capture(self,capture):
  from corrected_capture_profession_progress import CaptureProfession
  need(type(capture)is CaptureProfession and capture.shared is self.shared,'exact independent paid copper/refinement source');self.capture=capture
 def _released_harvests(self,owner,journal):
  seen=set()
  for raw, in journal.db.execute("SELECT scope FROM orders WHERE owner=? AND phase IN ('COMMITTED','RELEASED') ORDER BY rowid",(owner,)):
   d=json.loads(raw);d.pop('schema');p=Plan(**d);need(p.lane=='HARVEST' and p.owner==owner and p.valid(),'foreign typed gathering lane')
   s=journal.durable(p);permit=self.shared.release_permit(p)
   if permit is None:need(self.shared.outstanding(owner) is not None and self.shared.outstanding(owner)[0]==p,'unsettled source outside native fence')
   else:
    need(permit.payload==canonical(dict(plan=p.body(),phase='SETTLED',tick=s.settled_tick,receipt=s.receipt)),'gathering independently durable release mismatch');seen.add(p.nonce)
  return seen
 def base(self,owner):
  starter=self._released_harvests(owner,self.starter);lockbank=self._released_harvests(owner,self.lockbank)
  outer={n for n, in self.shared.db.execute("SELECT nonce FROM owner_operation WHERE owner=? AND lane='HARVEST' AND state='settled'",(owner,))}
  need(not starter&lockbank and starter|lockbank==outer,'unknown or duplicate corrected paid gathering lane')
  sx=0
  if self.starter.head(owner) is not None:
   h=self.starter.custody(owner);sx=h.xp if h.realm==3 else 0
  lx=0 if self.lockbank.current(owner) is None else self.lockbank.xp(owner)
  craft=self.workshop.levels(owner)[0][1] if self.workshop.current(owner) is not None else 0
  if self.workshop.current(owner) is None:
   need(not self.shared.db.execute("SELECT 1 FROM owner_operation WHERE owner=? AND lane IN ('WORKSHOP','GEAR_CRAFT') AND state='settled'",(owner,)).fetchone(),'missing exact crafting progression journal')
  cx=cs=0
  if self.capture is not None:
   c=self.capture.calculate(owner);cx,cs=c.minerXP,c.smithXP
  else:need(not self.shared.db.execute("SELECT 1 FROM owner_operation WHERE owner=? AND lane='CAPTURE_STOCK' AND state='settled'",(owner,)).fetchone(),'missing exact corrected capture copper profession source')
  return min(720,sx+lx+cx),min(576,craft+cs)
 def commercial_xp(self,owner,commercial):
  from corrected_frostiron_paid import Journal
  need(type(commercial)is Journal and commercial.shared is self.shared,'foreign corrected Frostiron contribution')
  base=self.base(owner);extra=commercial.earned(owner);return min(720,base[0]+extra[0]),min(576,base[1]+extra[1])
