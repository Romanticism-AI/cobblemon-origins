"""Private actual profession worker spool + independent custody publications.
No clock, owner identity, runtime, key or source is manufactured here.
The explicitly bound private operator calls step with the current saved native
world tick and current individually authenticated owner roster.
"""
from corrected_profession_worker import Spool
from corrected_owner_fence import canonical,need,uid,sh
from hashlib import sha256
import corrected_starter_custody_frame as starter
import corrected_frostiron_runtime_frame as frostiron
import corrected_recurring_runtime_frame as recurring
import corrected_food_runtime_frame as food
import corrected_cook_runtime_frame as cook
import corrected_alchemy_runtime_frame as alchemy
import corrected_salve_runtime_frame as salve
import corrected_brace_runtime_frame as brace
from hmac import digest,compare_digest
import json
CLOCK="origins/corrected-profession-runtime-clock/1"
class RuntimeViews:
 def __init__(self,spool,runtime,starter_key,*,commercial_key=None,recurring_key=None,food_key=None,cook_key=None,alchemy_key=None,salve_key=None,brace_key=None,clock_key=None,marker_admission=None):
  need(type(spool)is Spool and spool.worker.live is not None and sh(runtime),'actual boot-scoped live profession spool only')
  w=spool.worker;a=w.adapters
  need(a.harvest.marker_journal.scope[:3]==(w.shared.world,w.shared.deployment,runtime) and (commercial_key is None)==(a.commercial is None) and (recurring_key is None)==(a.recurring is None) and (food_key is None)==(a.food is None) and (cook_key is None)==(a.cook is None),'exact independently configured actual profession view roster')
  lanes=[a.issue.key,a.harvest.hit_key,a.harvest.native_key,a.harvest.marker_journal.key,a.harvest.marker_journal.native,w.request_key,w.ack_key,*w.shared.keys.values(),w.shared._coordinator]
  for lane in (a.kit,a.recurring,a.brace,a.food,a.cook,a.alchemy,a.salve,a.workshop,a.commercial):
   if lane is None:continue
   for name in ('key','hit_key','native_key','craft_key','repair_key','obs','qual'):
    if hasattr(lane,name):lanes.append(getattr(lane,name))
  if a.kit is not None and a.kit.service_keys is not None:lanes.extend(a.kit.service_keys)
  if a.commercial is not None:
   c=a.commercial.j;lanes.extend((c.qualification.key,c.qualification.marker_journal.key,c.qualification.marker_journal.native))
   capture=c.progress.capture
   if capture is not None:
    for name in ('key','native_key','_native_key','_stock_native_key','_throw_native_key','_miss_key','_return_key','_debit_key'):
     if hasattr(capture,name):lanes.append(getattr(capture,name))
  need(alchemy_key is None or a.alchemy is not None and a.alchemy.material_budget is not None and a.alchemy.food_credit is not None,"exact attached earned Alchemy ledger for runtime source")
  need(salve_key is None or a.salve is not None and a.salve.credit is not None and alchemy_key is not None,"exact attached actual paid Salve source and Alchemy runtime ledger required")
  need(brace_key is None or a.brace is not None and commercial_key is not None and recurring_key is not None,"exact paid commercial/earned graded material Brace source required")
  keys=[key for key in (starter_key,commercial_key,recurring_key,food_key,cook_key,alchemy_key,salve_key,brace_key,clock_key) if key is not None]
  need(all(type(k)is bytes and len(k)==32 and any(k) and k not in lanes for k in keys) and len(set(keys))==len(keys),'distinct independent runtime view keys')
  if marker_admission is not None:
   from corrected_profession_admission import MarkerAdmission
   need(type(marker_admission)is MarkerAdmission and marker_admission.spool is spool and marker_admission.runtime==runtime and marker_admission.frame_key not in keys and marker_admission.event_key not in keys and marker_admission.frame_key not in lanes and marker_admission.event_key not in lanes,'exact independently keyed actual marker control')
  if marker_admission is not None:
   review=a.harvest.marker_journal.offline_review_key
   need(review is None or review not in lanes+keys+[marker_admission.frame_key,marker_admission.event_key],'distinct offline marker review authority from every runtime lane')
  self.marker_admission=marker_admission
  self.spool=spool;self.runtime=runtime;self.clock_key=clock_key;self.views=[('starter-custody.cache',starter,a.harvest,starter_key)]
  if a.commercial is not None:self.views.append(('frostiron-runtime.cache',frostiron,a.commercial.j,commercial_key))
  if a.recurring is not None:self.views.append(('recurring-runtime.cache',recurring,a.recurring,recurring_key))
  if a.food is not None:self.views.append(('food-runtime.cache',food,a.food,food_key))
  if a.cook is not None:self.views.append(('cook-runtime.cache',cook,a.cook,cook_key))
  if alchemy_key is not None:self.views.append(('alchemy-runtime.cache',alchemy,a.alchemy,alchemy_key))
  if salve_key is not None:self.views.append(('salve-runtime.cache',salve,a.salve,salve_key))
  if brace_key is not None:self.views.append(('brace-runtime.cache',brace,a.brace,brace_key))
  if clock_key is None:
   need(w.db.execute("SELECT 1 FROM sqlite_master WHERE type='table' AND name='runtime_clock_cursor'").fetchone() is None,'no implicit removal of native clock authority')
  if clock_key is not None:
   w.db.execute('CREATE TABLE IF NOT EXISTS runtime_clock_cursor(boot TEXT PRIMARY KEY,keyPin TEXT,sequence INTEGER,tick INTEGER,frameSha TEXT)')
   row=w.db.execute('SELECT boot,keyPin,sequence,tick,frameSha FROM runtime_clock_cursor').fetchall()
   if not row:w.db.execute("INSERT INTO runtime_clock_cursor VALUES(?,?,0,0,'')",(w.live.boot,sha256(clock_key).hexdigest()))
   else:need(len(row)==1 and row[0][:2]==(w.live.boot,sha256(clock_key).hexdigest()) and type(row[0][2]) is int and type(row[0][3]) is int and 0<=row[0][2]<2**63-1 and row[0][3]>=0 and (row[0][4]=='' if row[0][2]==0 else sh(row[0][4])),'exact private saved clock cursor')

 def _next(self,name,codec,key,tick):
  p=self.spool.root/name
  if not p.exists() and not p.is_symlink():return 1
  raw=self.spool._read(name);need(33<=len(raw)<=128032 and compare_digest(raw[:32],digest(key,raw[32:],'sha256')),'exact prior signed runtime view')
  v=json.loads(raw[32:]);need(type(v)is list and len(v)==2 and v[0]==codec.DOMAIN and canonical(v)==raw[32:],'exact prior canonical runtime view')
  m=v[1];w=self.spool.worker;need(m['scope']==dict(w.scope,runtime=self.runtime) and m['boot']==w.live.boot and type(m['sequence'])is int and 1<=m['sequence']<2**63-1 and type(m['observed'])is int and m['observed']<=tick,'no changed boot/scope or backward world clock on existing mailbox')
  return m['sequence']+1
 def _validate(self,tick,owners):
  self.spool.exact();need(type(tick)is int and 0<=tick<2**63-80 and type(owners) in (list,tuple) and len(owners)<=64 and len(set(owners))==len(owners) and all(map(uid,owners)),'exact current native clock/owner roster')
 def _publish(self,tick,owners):
  self._validate(tick,owners)
  out=[]
  for name,codec,source,key in self.views:
   try:
    seq=self._next(name,codec,key,tick)
    size=codec.publish(self.spool.root/name,source,self.spool.worker.live.boot,self.runtime,seq,tick,owners,key);self.spool.exact()
    out.append((name,'published',seq,size))
   except (OSError,ValueError,KeyError,TypeError) as refused:
    # Preserve prior exact immutable signed frame; it expires independently.
    out.append((name,'held',str(refused)))
  if self.marker_admission is not None:
   try:seq,size=self.marker_admission.publish(tick,owners);out.append(('profession-admission.cache','published',seq,size))
   except (OSError,ValueError,KeyError,TypeError) as refused:out.append(('profession-admission.cache','held',str(refused)))
  return tuple(out)
 def publish(self,tick,owners):
  need(self.clock_key is None,'actual native clock required for configured source')
  return self._publish(tick,owners)
 def step(self,tick,owners,limit=16):
  need(self.clock_key is None,'actual native clock required for configured source')
  self._validate(tick,owners)
  native=self.spool.drain(tick,limit);markers=() if self.marker_admission is None else self.marker_admission.drain(tick);return native+markers,self._publish(tick,owners)
 def step_clock(self,limit=16,*,read_only=False):
  key=self.clock_key;w=self.spool.worker;need(key is not None,'explicit actual native clock source required')
  raw=self.spool._read('profession-runtime.clock')
  need(33<=len(raw)<=32768 and compare_digest(raw[:32],digest(key,raw[32:],'sha256')),'exact actual native clock signature')
  v=json.loads(raw[32:]);need(type(v)is list and len(v)==2 and v[0]==CLOCK and canonical(v)==raw[32:],'exact native clock wire')
  m=v[1];need(type(m)is dict and set(m)=={'scope','boot','sequence','observed','actors'} and m['scope']==dict(w.scope,runtime=self.runtime) and m['boot']==w.live.boot,'exact current native clock boot/scope')
  seq,tick,rows=m['sequence'],m['observed'],m['actors'];need(type(seq)is int and 1<=seq<2**63-1 and type(tick)is int and 0<=tick<2**63-80 and type(rows)is list and len(rows)<=64,'exact current native clock and authenticated roster')
  owners=[];ids={w.shared.world,w.shared.deployment,w.live.boot}
  for a in rows:
   need(type(a)is dict and set(a)=={'owner','session'} and uid(a['owner']) and uid(a['session']) and a['owner']!=a['session'] and not ids.intersection((a['owner'],a['session'])),'unique current actor/session')
   owners.append(a['owner']);ids.update((a['owner'],a['session']))
  need(owners==sorted(owners) and type(read_only)is bool and (not read_only or not owners),'canonical native clock roster / zero-authenticated boot read-only only')
  cursor=w.db.execute('SELECT sequence,tick,frameSha FROM runtime_clock_cursor WHERE boot=? AND keyPin=?',(w.live.boot,sha256(key).hexdigest())).fetchone()
  need(cursor is not None and seq>=cursor[0] and tick>=cursor[1],'foreign/backward native clock')
  if seq==cursor[0]:
   need(tick==cursor[1] and cursor[2]==sha256(raw[32:]).hexdigest(),'changed replayed native clock')
   return (),()
  self._validate(tick,owners);native=() if read_only else self.spool.drain(tick,limit);markers=() if read_only or self.marker_admission is None else self.marker_admission.drain(tick);out=native+markers,self._publish(tick,owners)
  need(w.db.execute('UPDATE runtime_clock_cursor SET sequence=?,tick=?,frameSha=? WHERE boot=? AND keyPin=? AND sequence=? AND tick=? AND frameSha=?',(seq,tick,sha256(raw[32:]).hexdigest(),w.live.boot,sha256(key).hexdigest(),*cursor)).rowcount==1,'concurrent clock worker cursor changed')
  return out
