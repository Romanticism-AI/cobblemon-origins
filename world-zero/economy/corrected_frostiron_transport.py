"""Actual corrected commercial qualification and Moraine paid worker adapter.
Only signed V2 native direct input, separately saved exact marker custody,
independently settled copper/Blacksmith rank sources. No rank injection."""
from dataclasses import asdict
from corrected_owner_fence import Plan,canonical,need,sh
import corrected_frostiron_paid as c
import corrected_frostiron_qualification as q
from iceglass_slot_plan import InventorySlots,Cell
from iceglass_commercial_miner import Tool,PICK
class Host:
 def __init__(self,lane,r,*,order=None,plan=None,wire=None,tick=None,file=None):
  self.lane=lane;self.r=r;self.order=order;self.plan=plan;self.wire=wire;self.tick=tick;self.file=file
 def exact_native_qualification_hit(self,hit,source):return self.r['kind']=='FROSTIRON_SAMPLE' and source==self.lane.j.book.identity and asdict(hit)==self.r['request']
 def exact_commercial_profile_and_native_source(self,seat,source):return self.r['kind']=='FROSTIRON_COMMERCIAL' and source==self.lane.j.book.identity and canonical(asdict(seat))==canonical(self.r['request'])
 def exact_commercial_slots(self,seat):return self.order.projection.after if self.file is not None else self.lane.slots(self.r['snapshot'])
 def exact_commercial_frozen(self,t,p):return self.order==t and self.plan==p
 def exact_commercial_saved_tick(self,t):need(self.order==t,'foreign native commercial save');return self.tick
 def exact_commercial_native_wire(self,t):need(self.order==t,'foreign native commercial save');return self.wire
 def exact_commercial_same_file_frozen(self,t,p,file):return self.order==t and self.plan==p and self.file==file
class Lane:
 def __init__(self,j):
  need(type(j)is c.Journal and type(j.qualification)is q.Journal and j.qualification.marker_journal is not None and j.progress.capture is not None,'exact actual qualification marker and paid commercial rank source')
  self.j=j;self.shared=j.shared;self.key=j.native_key;self.obs=j.obs_key;self.qual=j.qualification.key
 def slots(self,v):
  need(type(v)is dict and set(v)=={'owner','world','session','revision','selected','cells'} and type(v['cells'])is list and len(v['cells'])==41,'exact actual commercial inventory')
  return c.decode_slots(v)
 def prepare(self,r,revision):
  need(type(r)is dict and r.get('source')==self.j.book.identity,'exact corrected commercial source')
  host=Host(self,r)
  if r['kind']=='FROSTIRON_SAMPLE':
   need(set(r)=={'kind','source','request','observation','observationTag'},'exact sample native frame');hit=q.Hit(**r['request']);wire=c.Wire(bytes.fromhex(r['observation']),bytes.fromhex(r['observationTag']))
   old=self.j.qualification.db.execute('SELECT raw,tag FROM hits WHERE event=?',(hit.event,)).fetchone()
   if old is not None:need(old==(wire.raw,wire.tag),'changed sample replay');return None
   self.j.qualification.observe(host,hit,wire);return None
  need(r['kind']=='FROSTIRON_COMMERCIAL' and set(r)=={'kind','source','request','snapshot','observation','observationTag','markerProof'},'exact actual commercial frame')
  seat=c.decode_seat(r['request']);wire=c.Wire(bytes.fromhex(r['observation']),bytes.fromhex(r['observationTag']))
  if seat.action=='harvest':
   need(sh(r['markerProof']) and self.j.qualification.marker_journal.resolve('FROSTIRON_COMMERCIAL','commercial',seat.marker,r['markerProof']) is not None,'exact independently saved commercial workface marker')
  else:need(r['markerProof'] is None,'unexpected bench marker')
  old=self.j.db.execute('SELECT scope FROM orders WHERE nonce=?',(seat.nonce,)).fetchone()
  if old is not None:
   d=__import__('json').loads(old[0]);d.pop('schema');p=Plan(**d);row,t=self.j.row(p);need(p.revision==revision and t.seat==seat and t.projection.before==self.slots(r['snapshot']),'changed retained commercial request');return p,t
  prior=self.j.db.execute('SELECT raw,tag FROM witnesses WHERE nonce=?',(seat.nonce,)).fetchone()
  if prior is not None:need(prior==(wire.raw,wire.tag),'changed retained partial commercial strike');return None
  t=self.j.preview(host,seat,wire)
  if type(t)is c.Node:self.j.observe(host,seat,wire);return None
  p=Plan(self.shared.stage,self.shared.geometry,self.shared.packset,seat.world,seat.deployment,seat.owner,seat.session,seat.nonce,c.LANES[seat.action],revision,seat.tick,seat.tick+60,c.h(canonical(asdict(t))))
  return p,self.j.observe(host,seat,wire,p)
 def row(self,p):return self.j.row(p)
 def start(self,p,r):
  row,t=self.j.row(p)
  if row[0] not in ('STARTED','COMMITTED','RELEASED'):self.j.start(Host(self,r,order=t,plan=p),p)
  return t
 def marker(self,p,t,tick):return c.fields(self.j.book,t,p,tick)
 def durable(self,p):return self.j.durable(p)
 def recover(self,p,r,raw,tag):
  import json
  row,t=self.j.row(p);d=json.loads(raw);tick=d['tick'];file=d['nativeFileSha'];wire=c.Wire(raw,tag);v=c.verify(self.j.book,t,p,tick,wire,self.key)
  need(self.j.recover(Host(self,r,order=t,plan=p,wire=wire,tick=tick,file=file),p)==v,'changed actual same-file commercial proof');return v
 def release(self,p):return self.j.release(p)
