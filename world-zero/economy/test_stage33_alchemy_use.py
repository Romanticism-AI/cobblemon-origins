"""Actual source checks and real SQLite field application restart fixture."""
from stage33_alchemy_use import *
from stage33_owner_fence import LANES,DOMAIN as FENCE
from uuid import UUID
from tempfile import TemporaryDirectory
import unittest
U=lambda i:str(UUID(int=i))
class FH:
 ledger=None
 def current_authenticated(self,*a):return True
 def exclusive_native_freeze(self,*a):return True
 def no_native_dispatch(self,*a):return True
 def independently_durable_lane_commit(self,s):return self.ledger.durable(s.plan)==s
class Host:
 frozen=True
 def snapshot(self,*a):return self.b
 def fresh_enrollment_authorized(self,*a):return True
 def exact_current_alchemy_use_gate(self,*a):return True
 def exact_alchemy_use_frozen(self,*a):return self.frozen
 def native_alchemy_use_tick(self,*a):return self.tick
 def native_alchemy_use_wire(self,*a):return self.wire
 def exact_alchemy_use_same_file_frozen(self,*a):return self.frozen
def source_book():
 path=os.getenv('ORIGINS_STAGE33_REGIONAL_OFF_MEMBERS')
 if path:
  with ZipFile(path) as z:return Book({n:z.read('REVIEW_ONLY/'+n) for n in ('ORIGINS-Meltwater-Lantern-Salve-Q2-OFF.zip','ORIGINS-Blackglass-Survey-Chalk-OFF.zip')})
 b=object.__new__(Book);b.recipes=recipes();return b
class Test(unittest.TestCase):
 def test_active_player_cooldown_native_effect_and_saved_world_survey(self):
  book=source_book();o,w,s,d=map(U,(1,2,3,4));host=Host();fh=FH();keys={v:bytes([i+1])*32 for i,v in enumerate(sorted(LANES))};key=b'n'*32
  speed=Effect('minecraft:speed','{duration:80,id:"minecraft:speed",show_icon:1b}')
  host.b=Snapshot(o,w,s,0,None,0,(None,)*41,Progress(),(speed,))
  with TemporaryDirectory() as tmp:
   f=OwnerFenceJournal(Path(tmp)/'f',w,d,keys,b'v'*32,fh);p=Path(tmp)/'alchemy-use';j=Journal(p,book,f,key,create=True);fh.ledger=j
   try:
    j.enroll(host,o)
    def request(i,realm,q,tick,active):
     site='pith_west' if realm==1 else 'basalt_shoulder';serial=None if realm==1 else U(90);r=Request(o,w,s,U(10+i),tick,realm,q,site,active,0,serial);g=Gate(r,'a'*64,'b'*64,'c'*64,True,True,True);cells=list(host.b.cells);cells[40]=Cell(book.recipes[realm,q].output,1,None,None)
     if realm==3:cells[0]=Cell(tool_digest('owrh_uses3'),1,None,None)
     host.b=replace(host.b,cells=tuple(cells));return r,g
    def transact(i,r,g):
     t=project(book,r,host.b,g);self.assertEqual(t.after.cells[40],None);self.assertEqual(t.before.cells[:40],t.after.cells[:40]);scope=SharedPlan(w,d,o,s,r.nonce,'ALCHEMY_USE',i,r.tick,r.tick+60,h(payload(t)));j.prepare(host,r,scope,g);tag=digest(keys['ALCHEMY_USE'],FENCE+b'PLAN\0'+canonical(scope.body()),'sha256');f.reserve(scope,tag,r.tick);f.start(scope,tag,r.tick);j.start(host,scope);old=j.released(o);host.b=t.after;host.tick=r.tick;m=fields(t,scope,r.tick);m['nativeFileSha']=h(payload(t)+b'detached fixture');raw=canonical(m);host.wire=Wire(raw,digest(key,DOMAIN+raw,'sha256'));v=j.recover(host,scope);self.assertEqual(j.released(o),old);j.close();new=Journal(p,book,f,key);fh.ledger=new;self.assertEqual(new.recover(host,scope),v);tag=digest(keys['ALCHEMY_USE'],FENCE+b'SETTLE\0'+canonical(v.body()),'sha256');self.assertEqual(f.settle(v,tag),'settled');return new
    r,g=request(1,1,1,100,10);j=transact(1,r,g);self.assertIn(night(360),host.b.effects);self.assertIn(speed,host.b.effects);self.assertEqual(j.released(o).salve_due_active,1210)
    host.b=replace(host.b,effects=(speed,));r,g=request(2,1,2,10000,11)
    with self.assertRaises(ValueError):project(book,r,host.b,g) # offline saved-world ticks do not advance active cooldown
    r,g=request(2,1,2,10000,1210);host.b=replace(host.b,effects=(speed,night(360)))
    with self.assertRaises(ValueError):project(book,r,host.b,g)
    host.b=replace(host.b,effects=(speed,));j=transact(2,r,g);self.assertIn(night(560),host.b.effects);self.assertEqual(j.released(o).salve_due_active,2410)
    r,g=request(3,3,2,11000,1211);prior=host.b.effects;j=transact(3,r,g);self.assertEqual(host.b.effects,prior);self.assertEqual(j.released(o).chalk_due_world,12200)
    r,g=request(4,3,2,12199,1300)
    with self.assertRaises(ValueError):project(book,r,host.b,g)
    r,g=request(4,3,2,12200,1300);j=transact(4,r,g);self.assertEqual(j.released(o).chalk_due_world,13400)
    # Exact read-only node availability method over a detached actual SQLite frame.
    from stage33_gather_node_bridge import Nodes
    from types import SimpleNamespace
    nodes=object.__new__(Nodes);nodes.wear=SimpleNamespace(shared=f);nodes.world=w;nodes.db=sqlite3.connect(':memory:',isolation_level=None)
    try:
     nodes.db.execute('CREATE TABLE meta(last_tick INTEGER)');nodes.db.execute('INSERT INTO meta VALUES(12200)');nodes.db.execute('CREATE TABLE nodes(pool TEXT PRIMARY KEY,due INTEGER,holder TEXT,hits INTEGER,last_tick INTEGER)');nodes.db.execute('CREATE TABLE orders(pool TEXT,phase TEXT)')
     nodes.db.executemany('INSERT INTO nodes VALUES(?,?,?,?,?)',[('basalt_shoulder',0,None,0,0),('calcite_rib',0,U(90),1,12200),('dry_fan',13200,None,0,0)]+[(f'node{i}',0,None,0,0) for i in range(6)])
     host.exact_private_chalk_view=lambda *args:True;host.exact_private_chalk_shape=lambda *args:True
     q=private_survey(j,nodes,host,o,s,12201,0);self.assertEqual(q['states'],{'basalt_shoulder':1,'calcite_rib':3,'dry_fan':2});self.assertNotIn(U(90),json.dumps(q))
     self.assertIsNone(private_survey(j,nodes,host,o,U(99),12201,0));self.assertIsNone(private_survey(j,nodes,host,o,s,13400,0))
    finally:nodes.db.close()

   finally:j.close();f.close()
if __name__=='__main__':unittest.main()
