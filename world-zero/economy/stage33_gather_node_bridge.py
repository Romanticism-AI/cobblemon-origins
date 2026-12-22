"""Separate Stage33 nine-pool node source joined to shared HARVEST and the
authoritative current wear+XP journal. No duplicate owner mirror mutation.
"""
from dataclasses import asdict,replace
import final_gather_node_coordinator as n
from final_gather_profession_progress import plan,need,canon,h
from final_gather_xp_journal import mark_doc,stable
from stage33_gather_continuity import Journal,Transition,SharedPlan,Settlement,canonical,gather_plan
SCHEMA='origins/stage33-shared-gather-node-wear-join/1'
class Nodes(n.Coordinator):
 _schema=SCHEMA
 def __init__(self,path,book,wear,*,create=False):
  need(type(book) is n.Book and type(wear) is Journal and wear.book is book.xp,'exact common final source and authoritative wear/XP ledger')
  self.wear=wear;super().__init__(path,wear.shared.world,book,create=create)
  need(self.db.execute("SELECT 1 FROM sqlite_master WHERE type='table' AND name='shared_receipts'").fetchone() is not None and self.db.execute('SELECT count(*) FROM owners').fetchone()==(0,),'invalid node source journal or obsolete owner mirror')
 def _extra_init(self):self.db.execute('CREATE TABLE shared_receipts(event TEXT PRIMARY KEY,scope BLOB NOT NULL,receipt TEXT NOT NULL UNIQUE,file TEXT NOT NULL UNIQUE,saved INTEGER NOT NULL)')
 def owner(self,who):
  head=self.wear.current(who);return (head.xp,head.wear) if head is not None else None
 def enroll(self,*args):raise PermissionError('only the single current wear/XP ledger may enroll an owner')
 def submit(self,host,owner,event):
  need(self.wear.shared.outstanding(owner) is None and self.wear.db.execute("SELECT 1 FROM orders WHERE owner=? AND phase!='COMMITTED'",(owner,)).fetchone() is None,'another shared owner mutation already holds')
  return super().submit(host,owner,event)
 def start(self,*args):raise PermissionError('shared HARVEST and exact current wear plan required')
 def recover(self,*args):raise PermissionError('independent native wear receipt plus shared HARVEST required')
 def _node(self,event):
  r=self.db.execute('SELECT phase,intent,mark,file_sha FROM orders WHERE event=?',(event,)).fetchone()
  need(r is not None,'no exact independently prepared final native node')
  i=n.intent(r[1]);need(i.hit.event==event and canon(asdict(i))==r[1],'immutable exact node source differs')
  paid=replace(i.paid,shared_stock_started=True,exclusive_player_freeze=True)
  m=plan(self.book.xp,paid,i.before.progress)
  if r[0]!='PREPARED':need(r[2] is not None and mark_doc(r[2])==m,'changed exact dispatched node receipt')
  return r,i,m
 def projected_paid(self,owner,event):
  r,i,m=self._node(event);need(r[0]=='PREPARED' and i.hit.owner==owner,'final native node is not exact pre-dispatch intent')
  return m.paid
 def exact_source(self,t,*,started=False):
  try:
   if type(t) is not Transition or t.gather is None:return False
   r,i,m=self._node(t.nonce());return r[0]==('STARTED' if started else 'PREPARED') and t.gather==m and t.before.xp==i.before.progress and t.before.wear==i.before.wear
  except (ValueError,TypeError,KeyError):return False
 def start_joint(self,host,scope):
  need(type(scope) is SharedPlan and scope.valid() and scope.lane=='HARVEST','exact shared harvest only')
  r,i,m=self._node(scope.nonce);wr,t=self.wear._row(scope)
  held=self.wear.shared.outstanding(scope.owner)
  need(wr[0]=='PREPARED' and r[0]=='PREPARED' and t.gather==m and t.before==self.wear.current(scope.owner) and held is not None and held[0]==scope and held[1]=='started','shared HARVEST, node and authoritative wear orders must agree')
  return super().start(host,scope.nonce)
 def durable_join(self,scope):
  r,i,m=self._node(scope.nonce);s=self.wear.durable(scope)
  need(r[0]=='COMMITTED' and r[3]==s.native_file,'native wear settled but node stock not durably joined')
  row=self.db.execute('SELECT scope,receipt,file,saved FROM shared_receipts WHERE event=?',(scope.nonce,)).fetchone()
  need(row==(canonical(scope.body()),s.receipt,s.native_file,s.settled_tick),'exact durable shared node receipt absent')
  return s
 def recover_joint(self,scope):
  r,i,m=self._node(scope.nonce)
  if r[0]=='COMMITTED':return self.durable_join(scope)
  wr,t=self.wear._row(scope);held=self.wear.shared.outstanding(scope.owner)
  need(r[0]=='STARTED' and wr[0]=='COMMITTED' and t.gather==m and self.wear.current(scope.owner)==t.after and held is not None and held[0]==scope and held[1] in ('started','quarantined'),'no exact local native paid wear/XP proof and still held node')
  s=self.wear.durable(scope)
  with self.tx():
   need(self._node(scope.nonce)==(r,i,m) and self.wear.current(scope.owner)==t.after and self.wear.shared.outstanding(scope.owner)==held and self.wear.durable(scope)==s,'node native receipt or shared owner changed')
   due=self.db.execute('SELECT due FROM nodes WHERE pool=?',(i.hit.pool,)).fetchone()
   need(due==(m.paid.before_due,),'node stock due changed before native settlement')
   self.db.execute('UPDATE nodes SET due=?,holder=NULL,session=NULL,serial=NULL,marker=NULL,origin=0,leaves=0,hits=0,last_tick=0,quality=1 WHERE pool=?',(m.paid.after_due,i.hit.pool))
   self.db.execute('UPDATE orders SET phase="COMMITTED",file_sha=? WHERE event=?',(s.native_file,scope.nonce))
   self.db.execute('INSERT INTO shared_receipts VALUES(?,?,?,?,?)',(scope.nonce,canonical(scope.body()),s.receipt,s.native_file,s.settled_tick))
  return s
class HostAdapter:
 """Delegates all independent actual native evidence; substitutes only the
 already-validated node's exact projected paid hit and start relationship."""
 def __init__(self,nodes,native):
  need(type(nodes) is Nodes,'exact node/wear authority')
  self.nodes=nodes;self.native=native
 def __getattr__(self,k):return getattr(self.native,k)
 def paid_final_hit(self,owner,event):return self.nodes.projected_paid(owner,event)
 def exact_native_gather_source(self,t):return self.nodes.exact_source(t) and stable(self.native.exact_native_gather_source,t) is True
 def exact_wear_started(self,t,scope):
  return (not t.gather or self.nodes.exact_source(t,started=True)) and stable(self.native.exact_wear_started,t,scope) is True
