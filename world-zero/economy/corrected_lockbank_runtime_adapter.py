"""Exact distinct Lockbank subkind on existing common TOOL_ISSUE/HARVEST lane.
No starter-plan alias, no fake discovery or practical. Native worker only."""
from corrected_owner_fence import Plan,canonical,need
from corrected_lockbank_grade_issuer import Journal as Issuer,fields as issuer_fields,intent as issuer_intent
from corrected_lockbank_practical import Journal as Practical
from corrected_lockbank_paid import Journal as Clay,Hit,Wire,Node,Order,fields as clay_fields,verify as clay_verify,signed,HIT,h
from corrected_starter_harvest import Cell
from corrected_lockbank_grade_choice import QuoteJournal
import json
def cells(raw):return tuple(None if c is None else Cell(**c) for c in raw)
class Host:
 def __init__(self,adapter,r,*,frozen=False,order=None,raw=None,tag=None,tick=None,after=None):
  self.a=adapter;self.r=r;self.frozen=frozen;self.order=order;self.raw=raw;self.tag=tag;self.tick=tick;self.after=after
 def exact_grade_issuer_inventory(self,owner):
  need(self.r['kind']=='LOCKBANK_GRADE_ISSUE' and self.r['request']['owner']==owner,'exact native paid Lockbank issuer owner');return self.after if self.after is not None else cells(self.r['cells'])
 def exact_grade_issuer_gate(self,q,c,source):
  r=self.r['request'];return self.r['kind']=='LOCKBANK_GRADE_ISSUE' and self.r['source']==source and self.r['gate']=='AUTHENTICATED_NATIVE_CONFIRMED_LOCKBANK_COURT' and (r['owner'],r['session'],r['world'],r['deployment'],r['nonce'],r['tick'],r['quoteSha'])==(q.request.owner,q.request.session,q.request.world,q.request.deployment,q.request.nonce,c.tick,q.sha())
 def exact_grade_issuer_frozen(self,t,p):return self.frozen and self.order==t and p.nonce==t.quote.request.nonce
 def exact_grade_issuer_saved_tick(self,t):need(self.order==t,'exact retained paid pick');return self.tick
 def exact_grade_issuer_saved_wire(self,t):need(self.order==t,'exact retained paid pick');return self.raw,self.tag
 def exact_grade_issuer_same_file(self,t,p,file):return self.frozen and self.order==t and json.loads(self.raw)['nativeFileSha']==file
 def clay_hit(self):return Hit(**self.r['request'])
 def exact_current_corrected_paid_pick_and_practical(self,owner):
  q=self.clay_hit();need(q.owner==owner and self.actual_current_corrected_lockbank_hit(q) and q.uses==12 and cells(self.r['cells'])[q.selected]==Cell(q.tool_digest,1,None,None),'actual paid pick at first supervised enrollment')
  return self.a.practical.enrollment_head(owner)
 def exact_current_corrected_pick_issuer_and_discovery(self,q,source):
  i=self.clay_hit();return source==self.a.clay.book.identity and (q.owner,q.serial,q.issuer,q.discovery,q.practical)==(i.owner,i.serial,i.paid_tool_proof,i.earned_discovery_proof,i.practical_proof)
 def actual_current_corrected_lockbank_hit(self,q):
  return self.r['kind']=='LOCKBANK_HIT' and self.r['source']==self.a.clay.book.identity and self.r['gate']=='AUTHENTICATED_NATIVE_PAID_LOCKBANK_DIRECT_STRIKE' and q==self.clay_hit() and signed(HIT,q.fields(),self.clay_wire(),self.a.clay.hit_key) is not None
 def clay_wire(self):return Wire(bytes.fromhex(self.r['observation']),bytes.fromhex(self.r['observationTag']))
 def native_corrected_lockbank_inventory(self,owner,session):
  q=self.clay_hit();need((owner,session)==(q.owner,q.session),'exact native clay actor/session');return self.after if self.after is not None else cells(self.r['cells'])
 def exact_corrected_lockbank_frozen(self,t,p):return self.frozen and self.order==t and p.nonce==t.hit.event
 def native_corrected_lockbank_saved_tick(self,t):need(self.order==t,'exact retained clay order');return self.tick
 def native_corrected_lockbank_wire(self,t):need(self.order==t,'exact retained clay order');return Wire(self.raw,self.tag)
 def exact_corrected_lockbank_same_file_frozen(self,t,p,file):return self.frozen and self.order==t and json.loads(self.raw)['nativeFileSha']==file
class Adapter:
 def __init__(self,issuer,practical,clay):
  need(type(issuer)is Issuer and type(practical)is Practical and practical.issuer is issuer and type(clay)is Clay and clay.shared is issuer.shared and clay.marker_journal is practical.marker and clay.marker_seat==practical.seat and issuer.material.lockbank_grade_issuer is issuer and issuer.material.l is clay,'exact fully independently wired paid Lockbank source adapters')
  self.issuer=issuer;self.practical=practical;self.clay=clay;self.shared=issuer.shared
 def keys(self):
  q=self.issuer.quotes;m=self.practical.marker;return tuple(k for k in (self.issuer.key,self.clay.hit_key,self.clay.native_key,self.practical.key,q.key,q.reply_key,q.issuer.key,q.issuer.discovery.key,m.key,m.native,m.offline_review_key) if k is not None)
 def owns(self,p,include_expired=False):
  j=self.issuer if p.lane=='TOOL_ISSUE' else self.clay if p.lane=='HARVEST' else None
  if j is None:return False
  col='plan' if j is self.issuer else 'scope';row=j.db.execute(f'SELECT {col} FROM orders WHERE nonce=?',(p.nonce,)).fetchone()
  if row is None and include_expired and j.db.execute("SELECT 1 FROM sqlite_master WHERE type='table' AND name='worker_expired'").fetchone() is not None:row=j.db.execute('SELECT plan FROM worker_expired WHERE nonce=?',(p.nonce,)).fetchone()
  if row is None:return False
  need(row[0]==canonical(p.body()),'foreign same-nonce distinct Lockbank plan');return True
 def journal(self,p):
  need(self.owns(p),'exact distinct Lockbank plan');return self.issuer if p.lane=='TOOL_ISSUE' else self.clay
 def prepare(self,r,revision):
  from corrected_profession_worker import Dispatch,plan_doc
  host=Host(self,r)
  if r['kind']=='LOCKBANK_GRADE_ISSUE':
   need(set(r)=={'kind','source','request','cells','gate'} and set(r['request'])=={'owner','world','deployment','session','nonce','tick','quoteSha'} and r['source']==self.issuer.source,'exact native quote-confirmed paid Lockbank request')
   q=r['request'];t=self.issuer.preview(host,q['owner'],q['quoteSha'],q['tick']);p=Plan(self.shared.stage,self.shared.geometry,self.shared.packset,q['world'],q['deployment'],q['owner'],q['session'],q['nonce'],'TOOL_ISSUE',revision,q['tick'],t.quote.expires,issuer_intent(self.issuer.source,t))
   old=self.issuer.db.execute('SELECT plan FROM orders WHERE nonce=?',(p.nonce,)).fetchone()
   if old is not None:need(plan_doc(old[0])==p and self.issuer.row(p)[1]==t,'changed retained actual paid pick order');return Dispatch(p,t,r['kind'])
   return Dispatch(p,self.issuer.prepare(host,q['owner'],q['quoteSha'],p),r['kind'])
  need(r['kind']=='LOCKBANK_HIT' and set(r)=={'kind','source','request','cells','gate','observation','observationTag'} and r['source']==self.clay.book.identity,'exact native distinct Lockbank direct strike')
  q=host.clay_hit();wire=host.clay_wire();need(host.actual_current_corrected_lockbank_hit(q),'exact actual signed Lockbank strike')
  if self.clay.current(q.owner) is None:self.clay.enroll(host,q.owner)
  old=self.clay.db.execute('SELECT scope FROM orders WHERE nonce=?',(q.event,)).fetchone()
  if old is not None:
   p=plan_doc(old[0]);_,t=self.clay.row(p);need(t.hit==q and t.beforeCells==cells(r['cells']) and p.revision==revision,'changed retained clay request');return Dispatch(p,t,r['kind'])
  seen=self.clay.db.execute('SELECT raw,tag FROM events WHERE event=?',(q.event,)).fetchone()
  if seen is not None:need(seen==(wire.raw,wire.tag),'changed exact retained clay hit');return None
  t=self.clay.preview(host,q,wire)
  if type(t)is Node:self.clay.observe(host,q,wire);return None
  need(type(t)is Order,'exact native paid clay projection')
  # canonical dataclass must use exact typed bytes, never Python repr.
  from dataclasses import asdict
  p=Plan(self.shared.stage,self.shared.geometry,self.shared.packset,q.world,q.deployment,q.owner,q.session,q.event,'HARVEST',revision,q.tick,q.tick+60,h(canonical(asdict(t))))
  return Dispatch(p,self.clay.observe(host,q,wire,p),r['kind'])
 def start(self,p,r):
  j=self.journal(p);row,t=j.row(p)
  return t if row[0] in ('STARTED','COMMITTED','RELEASED') else j.start(Host(self,r,frozen=True,order=t),p)
 def marker(self,p,t,tick):return issuer_fields(self.issuer.source,t,p,tick) if self.journal(p) is self.issuer else clay_fields(t,p,tick)
 def receipt_key(self,p):return self.issuer.key if self.journal(p) is self.issuer else self.clay.native_key
 def recover(self,p,r,raw,tag):
  j=self.journal(p);_,t=j.row(p);doc=json.loads(raw);tick=doc['tick']
  if j is self.issuer:v=j.verify(p,t,tick,raw,tag);after=t.after
  else:v=clay_verify(t,p,tick,Wire(raw,tag),j.native_key);after=t.afterCells
  if j.row(p)[0] in ('COMMITTED','RELEASED'):actual=j.durable(p)
  else:actual=j.recover(Host(self,r,frozen=True,order=t,raw=raw,tag=tag,tick=tick,after=after),p)
  need(actual==v,'exact retained native Lockbank same-file proof');return actual
 def release(self,p):return self.issuer.durable(p) if self.journal(p) is self.issuer else self.clay.release(p)
 def cancel_expired(self,p):
  from dataclasses import asdict
  need(self.owns(p,include_expired=True),'exact expired Lockbank plan');j=self.issuer if p.lane=='TOOL_ISSUE' else self.clay;permit=self.shared.release_permit(p);need(permit is not None and permit.payload==canonical(dict(plan=p.body(),phase='EXPIRED',tick=p.expires)),'exact no native started expiry')
  with j.tx():
   j.db.execute('CREATE TABLE IF NOT EXISTS worker_expired(nonce PRIMARY KEY,plan,document,permit,tag)')
   old=j.db.execute('SELECT plan,permit,tag FROM worker_expired WHERE nonce=?',(p.nonce,)).fetchone()
   if old is not None:need(old==(canonical(p.body()),permit.payload,permit.tag),'changed exact archived Lockbank expiry');return
   row,t=j.row(p);need(row[0]=='PREPARED','only actual unstarted paid Lockbank operation')
   j.db.execute('INSERT INTO worker_expired VALUES(?,?,?,?,?)',(p.nonce,canonical(p.body()),canonical(asdict(t)),permit.payload,permit.tag))
   if j is self.clay:need(j.node()==t.beforeNode,'changed clay stock before expiry');j.db.execute('UPDATE meta SET node=?',(canonical(asdict(Node(t.beforeNode.due))),))
   j.db.execute("DELETE FROM orders WHERE nonce=? AND phase='PREPARED'",(p.nonce,))
