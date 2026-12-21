"""Exact current field-use cost and wear/effect state fixtures."""
from dataclasses import replace
from pathlib import Path
import os,unittest
import field_use_native_cas as x
import workshop_native_cas as w
import test_workshop_native_cas as f
from iceglass_commercial_miner import Refused
class FieldUse(unittest.TestCase):
 @classmethod
 def setUpClass(cls):
    f.Workshop.setUpClass();p=os.getenv('ORIGINS_ICEGLASS_PHYSICAL_SHELF')
    if not p:raise unittest.SkipTest('exact physical shelf required')
    cls.book=x.Book(w.Book(Path(os.environ['ORIGINS_WORKSHOP_GRAPH']).read_bytes(),f.Workshop.workshop,physical_geometry=Path(p).read_bytes()),f.Workshop.workshop)
 def fixture(self,key,q,uses=0,count=2):
    r=self.book.uses[key,q];cells=[None]*41;cells[40]=f.cell(self.book.book,key,q,count);t=None
    if r.wear_key:
        t=x.Wear(r.wear_key,f.OWNER,f.WORLD,f.U(8),'a'*64,'b'*64,uses);cells[0]=w.Cell(t.native_unit_sha,None,None,None,1)
    s=x.Snapshot(f.snapshot(cells),w.SHELF_GEOMETRY,0,None,() if t is None else (t,),0);request=x.Request(f.U(50),f.OWNER,f.WORLD,f.SESSION,100,key,q)
    e=x.Eligibility(request,x.digest(s),r.source_sha,w.SHELF_GEOMETRY,r.realm,True,True,True,True,True,True,True,True,True,t,False,False,None)
    return request,s,e
 def test_all_repair_wear_states_exact(self):
    for key in ('frostiron_brace','cistern_fitting'):
      for q in (1,2,3):
       r=self.book.uses[key,q]
       for u in range(13):
        req,s,e=self.fixture(key,q,u)
        if key=='cistern_fitting' and q>=2 and u in (1,2):
          with self.assertRaises(Refused):x.plan(self.book,req,s,e)
          p=x.plan(self.book,req,s,replace(e,residual_bench=True,residual_sha=self.book.residual_sha));self.assertEqual(p.after.wear[0].uses,12)
        elif u<=r.max_before:
          p=x.plan(self.book,req,s,e);self.assertEqual(p.after.wear[0].uses,u+r.restore)
        else:
          with self.assertRaises(Refused):x.plan(self.book,req,s,e)
          continue
        self.assertEqual(p.after.inventory.cells[40].count,1);self.assertEqual(p.after.inventory.progress,s.inventory.progress)
 def test_exact_speed_and_full_offhand_debit(self):
    for q in (1,2,3):
      req,s,e=self.fixture('reedlock_poultice',q,count=1)
      p=x.plan(self.book,req,s,e);self.assertEqual(p.after.speed_until,100+20*(2+q));self.assertIsNone(p.after.inventory.cells[40]);self.assertEqual(p.after.inventory.progress,s.inventory.progress)
      with self.assertRaises(Refused):x.plan(self.book,req,s,replace(e,active_speed=True))
      active=replace(s,speed_until=101)
      with self.assertRaises(Refused):x.plan(self.book,req,active,replace(e,before_sha=x.digest(active)))
 def test_wrong_scope_tool_and_other_writer_refusal(self):
    req,s,e=self.fixture('frostiron_brace',3,0)
    for bad in (replace(e,issued_tool=None),replace(e,issued_tool=replace(e.issued_tool,owner=f.U(90))),replace(e,native_wear_authority=False),replace(e,other_writers_off=False),replace(e,stage=w.LEGACY_STAGE),replace(e,realm='zapdos')):
      with self.assertRaises(Refused):x.plan(self.book,req,s,bad)
    fake=replace(s,inventory=replace(s.inventory,cells=(*s.inventory.cells[:40],w.Cell('f'*64,'frostiron_brace',3,self.book.book.catalog['frostiron_brace',3],1))))
    with self.assertRaises(Refused):x.plan(self.book,req,fake,replace(e,before_sha=x.digest(fake)))

class SyntheticField:
    def __init__(self,path,state,elig):
        self.path=Path(path);self.e=elig;self.calls=0;self.mode=None;self.write({'snapshot':__import__('dataclasses').asdict(state),'proof':None})
    def write(self,d):
        import os,json
        p=self.path.with_suffix('.tmp')
        with p.open('xb') as f:f.write(json.dumps(d,sort_keys=True).encode());f.flush();os.fsync(f.fileno())
        os.replace(p,self.path);fd=os.open(self.path.parent,os.O_RDONLY|os.O_DIRECTORY)
        try:os.fsync(fd)
        finally:os.close(fd)
    def snapshot(self,owner):
        import json,field_use_native_journal as j
        return j.snap(json.loads(self.path.read_bytes())['snapshot'])
    def fresh_enrollment_authorized(self,owner,s):return owner==s.inventory.owner
    def eligibility(self,r,s):return self.e
    def commit_once(self,p):
        from dataclasses import asdict
        import field_use_native_journal as j
        self.calls+=1
        if self.mode=='before':raise RuntimeError('before native synthetic write')
        if self.snapshot(p.request.owner)!=p.before:raise Refused('native CAS mismatch')
        self.write({'snapshot':asdict(p.after),'proof':asdict(j.Saved(p.request,p.before_sha,p.after_sha,p.after,'f'*64,True,True,True))})
        if self.mode=='after':raise RuntimeError('after synthetic same-file write')
    def saved(self,r):
        import json,field_use_native_journal as j
        d=json.loads(self.path.read_bytes())['proof'];return None if d is None else j.saved_doc(json.dumps(d))

class DurableField(unittest.TestCase):
    @classmethod
    def setUpClass(cls):FieldUse.setUpClass();cls.book=FieldUse.book
    def fixture(self):
        t=FieldUse();t.book=self.book;return t.fixture('cistern_fitting',3,0)
    def test_restart_after_exact_same_file_once(self):
        from tempfile import TemporaryDirectory
        import field_use_native_journal as j
        with TemporaryDirectory() as d:
            p=Path(d);r,s,e=self.fixture();host=SyntheticField(p/'save.json',s,e);db=p/'ledger'
            J=j.Journal(db,f.WORLD,self.book,create=True);J.enroll(host,f.OWNER);p1=J.prepare(host,r);host.mode='after'
            with self.assertRaises(RuntimeError):J.invoke(host,r)
            J.close();J=j.Journal(db,f.WORLD,self.book);proof=J.recover(host,r);self.assertEqual(proof.after,p1.after);self.assertEqual(proof.after.wear[0].uses,12);self.assertEqual(J.recover(host,r),proof)
            with self.assertRaises(Refused):J.invoke(host,r)
            self.assertEqual(host.calls,1);J.close()
    def test_ambiguous_before_write_blocks_and_no_spend(self):
        from tempfile import TemporaryDirectory
        import field_use_native_journal as j
        with TemporaryDirectory() as d:
            p=Path(d);r,s,e=self.fixture();host=SyntheticField(p/'save.json',s,e);db=p/'ledger'
            J=j.Journal(db,f.WORLD,self.book,create=True);J.enroll(host,f.OWNER);J.prepare(host,r);host.mode='before'
            with self.assertRaises(RuntimeError):J.invoke(host,r)
            J.close();J=j.Journal(db,f.WORLD,self.book)
            with self.assertRaises(Refused):J.recover(host,r)
            with self.assertRaises(Refused):J.invoke(host,r)
            self.assertEqual(host.snapshot(f.OWNER),s);self.assertEqual(host.calls,1);J.close()

class GatherBridge(unittest.TestCase):
    @classmethod
    def setUpClass(cls):FieldUse.setUpClass();cls.book=FieldUse.book
    def test_native_three_wear_then_field_repair_and_no_replay(self):
        import field_gather_wear as g,field_use_native_journal as j
        from tempfile import TemporaryDirectory
        outer=w.read(Path(os.environ['ORIGINS_WORKSHOP_CAS_REVIEW']).read_bytes(),w.REVIEW)
        book=g.Book(self.book,outer['REVIEW_ONLY/ORIGINS-Canonical-Frostpine-OFF.zip'],outer['REVIEW_ONLY/ORIGINS-Canonical-Blackglass-Copper-OFF.zip'])
        t=FieldUse();t.book=self.book;r,b,e=t.fixture('cistern_fitting',3,3)
        # Native gathering spent three working uses and delivered one exact Q3 Copper.
        tool=b.wear[0];slots=list(b.inventory.cells);slots[1]=w.Cell(g.material_digest('blackglass_copper',3),'blackglass_copper',3,self.book.book.catalog['blackglass_copper',3],1)
        a=replace(b,inventory=replace(b.inventory,cells=tuple(slots)),wear=(replace(tool,uses=0),),revision=1,last_nonce=f.U(91))
        site=book.sites['basalt_shoulder'];receipt=g.Receipt(f.U(91),f.OWNER,f.WORLD,f.SESSION,w.SHELF_GEOMETRY,site.key,3,30,0,730,1,site.source_sha,b,a,'a'*64,True,True,True,True,True)
        with TemporaryDirectory() as d:
            p=Path(d);host=SyntheticField(p/'state',b,e);J=j.Journal(p/'ledger',f.WORLD,self.book,create=True);J.enroll(host,f.OWNER)
            for bad in (replace(receipt,after_due=731),replace(receipt,shared_node_lease=False),replace(receipt,after=replace(a,wear=(replace(tool,uses=1),)))):
              with self.assertRaises(Refused):J.record_native_gather(book,bad)
            J.record_native_gather(book,receipt);J.record_native_gather(book,receipt)
            host.write({'snapshot':__import__('dataclasses').asdict(a),'proof':None});host.e=replace(e,before_sha=x.digest(a),issued_tool=a.wear[0]);plan=J.prepare(host,r);self.assertEqual(plan.after.wear[0].uses,12)
            J.invoke(host,r);self.assertEqual(host.calls,1);J.close()

    def test_blackglass_stack_priority_full_capacity(self):
        import field_gather_wear as g
        outer=w.read(Path(os.environ['ORIGINS_WORKSHOP_CAS_REVIEW']).read_bytes(),w.REVIEW)
        book=g.Book(self.book,outer['REVIEW_ONLY/ORIGINS-Canonical-Frostpine-OFF.zip'],outer['REVIEW_ONLY/ORIGINS-Canonical-Blackglass-Copper-OFF.zip'])
        t=FieldUse();t.book=self.book;r,b,e=t.fixture('cistern_fitting',3,3);tool=b.wear[0]
        cells=list(b.inventory.cells)
        for i in range(1,36):cells[i]=w.Cell('e'*64,None,None,None,64)
        copper=w.Cell(g.material_digest('blackglass_copper',3),'blackglass_copper',3,self.book.book.catalog['blackglass_copper',3],63)
        cells[4]=copper;cells[7]=copper;b=replace(b,inventory=replace(b.inventory,cells=tuple(cells)))
        def after(i):
            next=list(cells);next[i]=replace(copper,count=64)
            return replace(b,inventory=replace(b.inventory,cells=tuple(next)),wear=(replace(tool,uses=0),),revision=1,last_nonce=f.U(92))
        site=book.sites['basalt_shoulder'];receipt=g.Receipt(f.U(92),f.OWNER,f.WORLD,f.SESSION,w.SHELF_GEOMETRY,site.key,3,30,0,730,4,site.source_sha,b,after(4),'a'*64,True,True,True,True,True)
        self.assertEqual(g.validate(book,receipt),receipt)
        with self.assertRaises(Refused):g.validate(book,replace(receipt,slot=7,after=after(7)))
