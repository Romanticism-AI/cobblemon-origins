import sys,unittest,json,os
from hashlib import sha256
from pathlib import Path
from tempfile import TemporaryDirectory
from uuid import UUID
from hmac import digest
from stage33_basic_craft_bridge import BasicCraftBridge
from stage33_owner_fence import *
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'equipment'))
from stage33_basic_craft_journal import BasicCraftJournal,Book,SCHEMA as CS,DOMAIN as CD,STAGE as GSTAGE,GEOMETRY,RECIPE_INDEX
from private_slots import Refused as CraftRefused

def u(i):return UUID(int=i)
KEYS={k:bytes([i+1])*32 for i,k in enumerate(sorted(LANES))};NATIVE=b'x'*32
class H:
    bridge=None;durable=True
    def current_basic_craft(self,m):return True
    def current_authenticated(self,*a):return True
    def exclusive_native_freeze(self,*a):return True
    def no_native_dispatch(self,*a):return True
    def independently_durable_lane_commit(self,s):return self.durable and self.bridge.durable_matches(s)
class Authority:
    def owned_item(self,*a):return None
    def signature_eligibility(self,*a):return None
class Test(unittest.TestCase):
    def setUp(self):
        self.temp=TemporaryDirectory();root=Path(self.temp.name);self.h=H();eq=Path(__file__).resolve().parents[1]/'equipment'
        book=Book((eq/'stage33_basic_craft_native_index.json').read_bytes(),(eq/'stage33_basic_native_index.json').read_bytes())
        self.j=BasicCraftJournal(root/'gear.db',Authority(),self.h,u(1),u(2),NATIVE,book)
        self.s=OwnerFenceJournal(root/'owner.db',str(u(1)),str(u(2)),KEYS,b'z'*32,self.h)
        self.b=BasicCraftBridge(self.s,self.j,KEYS['GEAR_CRAFT']);self.h.bridge=self.b
    def tearDown(self):self.s.close();self.j.close();self.temp.cleanup()
    def plan(self,nonce=5,serial=6,revision=1,tick=2**33+3,file='e',fingerprint='f',delay=0):
        m=dict(schema=CS,owner=str(u(3)),session=str(u(4)),world=str(u(1)),deployment=str(u(2)),nonce=str(u(nonce)),stage=GSTAGE,geometry=GEOMETRY,
            item='origins_equipment:articuno/frostpine_fur_hood',realm='Articuno',profession='Artisan',rank=2,requestedGrade=2,actualGrade=2,outputSlot=0,
            serial=str(u(serial)),tick=tick,revision=revision,before='a'*64,after='b'*64,recipeIndex=RECIPE_INDEX,outputFingerprint=fingerprint*64)
        p=Plan(str(u(1)),str(u(2)),str(u(3)),str(u(4)),str(u(nonce)),'GEAR_CRAFT',revision,tick,tick+80,self.b.intent(m))
        raw=canonical(dict(m,nativeFileSha=file*64,committedTick=m["tick"]+delay));return p,m,raw,digest(NATIVE,CD+raw,'sha256')
    def test_actual_java_golden_if_supplied(self):
        rawpath=os.getenv('ORIGINS_BASIC_CRAFT_JAVA_GOLDEN')
        if not rawpath:self.skipTest('actual detached Java receipt not supplied')
        line=next(r.split('Basic craft golden body=',1)[1] for r in Path(rawpath).read_text().splitlines() if 'Basic craft golden body=' in r)
        raw=line.encode('ascii');self.assertEqual(sha256(raw).hexdigest(),'9ed7049db905f562fab23c6f1dccdbf17057f9a014b91149f24fb40c7bd2811a')
        m=json.loads(raw);m.pop('nativeFileSha')
        self.assertEqual(sha256(canonical(m)).hexdigest(),'68a073eee3a627d590dc7b2c1ab4030da6b4ee2f999f677bd4afbe0ca29a931f')
        item=self.j.book.check(m,u(3),u(4));self.assertEqual(item.identity_evidence,'0327b8704151714909f0c8300080281033411990d98abc5e270af6b83ff85d58')
        committed=next(r.split('Basic craft committed body=',1)[1] for r in Path(rawpath).read_text().splitlines() if 'Basic craft committed body=' in r).encode('ascii')
        self.assertEqual(committed,canonical(dict(m,nativeFileSha='e'*64,committedTick=m['tick']+7)))
    def test_exact_title_xp_once_and_recovery(self):
        p,m,raw,tag=self.plan();self.b.prepare(p,m,p.observed);self.b.dispatch(p,m,p.observed)
        self.h.durable=False
        with self.assertRaises(Refused):self.b.accept(p,raw,tag)
        title,epoch,pending=self.j.title(u(6));self.assertEqual((title.item_key,title.grade,epoch,pending),(m['item'],2,1,None))
        self.assertEqual(self.j.held_xp(u(3))[0][3:],(6,1,'HELD'))
        self.assertIsNotNone(self.s.outstanding(p.owner));self.h.durable=True
        self.assertEqual(self.b.accept(p,raw,tag)[:2],('replay','settled'))
        self.assertEqual(self.b.accept(p,raw,tag)[:2],('replay','replay'));self.assertEqual(len(self.j.held_xp(u(3))),1)
        q,v,raw2,tag2=self.plan(7,8,2,p.observed+1,'d','c');self.b.prepare(q,v,q.observed);self.b.dispatch(q,v,q.observed);self.b.accept(q,raw2,tag2)
        self.assertEqual(self.j.held_xp(u(3))[1][3:],(3,0,'HELD'))
    def test_native_profession_xp_read_projection(self):
        from stage33_basic_profession_progress import project
        p,m,raw,tag=self.plan();self.b.prepare(p,m,p.observed);self.b.dispatch(p,m,p.observed)
        self.h.durable=False
        with self.assertRaises(Refused):self.b.accept(p,raw,tag)
        waiting=project(self.b,p.owner);self.assertEqual((waiting.xp,waiting.waiting_release),((0,0,0),1))
        self.h.durable=True;self.b.accept(p,raw,tag)
        one=project(self.b,p.owner);self.assertEqual((one.xp,one.released_paid,one.waiting_release),((6,0,0),1,0))
        self.assertEqual(one,project(self.b,p.owner))
        q,v,raw2,tag2=self.plan(7,8,2,p.observed+1,'d','c');self.b.prepare(q,v,q.observed);self.b.dispatch(q,v,q.observed);self.b.accept(q,raw2,tag2)
        two=project(self.b,p.owner);self.assertEqual((two.xp,two.levels_from_basic_only,two.released_paid),((9,0,0),(1,1,1),2))
        self.assertNotEqual(one.evidence_sha,two.evidence_sha)
        self.assertEqual(project(self.b,str(u(9))).xp,(0,0,0))
        self.j._db.execute("UPDATE basic_craft_paid_xp SET amount=99 WHERE nonce=?",(u(7).hex,))
        with self.assertRaises(Refused):project(self.b,p.owner)
        self.j._db.execute("UPDATE basic_craft_paid_xp SET amount=3 WHERE nonce=?",(u(7).hex,))
        self.s.db.execute("UPDATE owner_operation SET tag=? WHERE nonce=?",(b'a'*32,str(u(7))))
        with self.assertRaises(Refused):project(self.b,p.owner)
    def test_delayed_craft_actual_native_commit(self):
        p,m,raw,tag=self.plan(delay=8);self.b.prepare(p,m,p.observed);self.b.dispatch(p,m,p.observed+4)
        old=canonical(dict(m,nativeFileSha="e"*64));oldtag=digest(NATIVE,CD+old,"sha256")
        with self.assertRaises(Refused):self.b.accept(p,old,oldtag)
        self.assertEqual(self.b.accept(p,raw,tag)[:2],("settled","settled"))
        from stage33_basic_profession_progress import project
        self.assertEqual(project(self.b,p.owner).xp,(6,0,0))
        self.assertEqual(self.j._db.execute("SELECT tick FROM basic_craft_revision").fetchone()[0],p.observed+8)
    def test_refuses_wrong_owner_and_file_reuse(self):
        p,m,raw,tag=self.plan();self.b.prepare(p,m,p.observed);self.b.dispatch(p,m,p.observed)
        with self.assertRaises(Refused):self.b.accept(p,raw,b'k'*32)
        with self.assertRaises(CraftRefused):self.j.title(u(6))
        self.b.accept(p,raw,tag)
        q,v,raw2,tag2=self.plan(7,8,2,p.observed+1,'e','c');self.b.prepare(q,v,q.observed);self.b.dispatch(q,v,q.observed)
        with self.assertRaises(CraftRefused):self.b.accept(q,raw2,tag2)
        self.assertIsNotNone(self.s.outstanding(q.owner))
if __name__=='__main__':unittest.main()
