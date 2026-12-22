from pathlib import Path
from tempfile import TemporaryDirectory
import sys,unittest
from uuid import UUID
from hmac import digest as mac
from stage33_owner_fence import *
from stage33_gear_lane_bridge import GearBridge
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"equipment"))
from stage33_gear_operation_journal import Stage33GearOperationJournal,Authority,SCHEMA as GSCHEMA,DOMAIN as GDOMAIN,STAGE as GSTAGE,GEOMETRY
from native_title_handover import Genesis
from private_slots import OwnedItem

def u(i):return UUID(int=i)
KEYS={k:bytes([i+1])*32 for i,k in enumerate(sorted(LANES))};GEAR=b'x'*32;COORD=b'z'*32
class Host:
    bridge=None;durable=True
    def __init__(self):self.plans={};self.item=OwnedItem(u(3),u(5),"origins_signature:f007/rift_ring","ring","2"*64,"F007","cobblemon:abra",2)
    def original(self,w,s):return Genesis(w,"9"*64,self.item,1,True)
    def stage33_gear_plan(self,n):return self.plans.get(n)
    def stage33_gear_authority(self,m):return Authority(self.item.owner,UUID(m["session"]),self.item.instance,1,self.item.item_key,self.item.identity_evidence,"8"*64,m["before"])
    def current_authenticated(self,*a):return True
    def exclusive_native_freeze(self,*a):return True
    def no_native_dispatch(self,*a):return True
    def independently_durable_lane_commit(self,s):return self.durable and self.bridge.durable_matches(s)
class Items:
    def owned_item(self,*a):return None
    def signature_eligibility(self,*a):return None
class BridgeTest(unittest.TestCase):
    def setUp(self):
        self.temp=TemporaryDirectory();self.root=Path(self.temp.name);self.h=Host()
        self.g=Stage33GearOperationJournal(self.root/'gear.db',Items(),self.h,u(1),u(2),GEAR);self.g.register_issued(u(5))
        self.s=OwnerFenceJournal(self.root/'owner.db',str(u(1)),str(u(2)),KEYS,COORD,self.h)
        self.b=GearBridge(self.s,self.g,KEYS["GEAR"]);self.h.bridge=self.b
    def tearDown(self):self.s.close();self.g.close();self.temp.cleanup()
    def plan(self,delay=0):
        now=2**33+5
        m=dict(schema=GSCHEMA,owner=str(u(3)),session=str(u(4)),world=str(u(1)),deployment=str(u(2)),nonce=str(u(6)),stage=GSTAGE,geometry=GEOMETRY,
            slot="RING_1",bag=10,selected=0,equip=True,instance=str(u(5)),epoch=1,revision=1,tick=now,before="a"*64,after="b"*64)
        self.h.plans[u(6)]=m
        p=Plan(str(u(1)),str(u(2)),str(u(3)),str(u(4)),str(u(6)),"GEAR",1,now,now+80,self.b.intent(m))
        raw=canonical(dict(m,nativeFileSha="c"*64,committedTick=m["tick"]+delay));tag=mac(GEAR,GDOMAIN+raw,"sha256")
        return p,m,raw,tag
    def test_bound_receipt_not_carried_title(self):
        from stage33_equipped_combat_binding import exact_binding
        p,m,raw,tag=self.plan()
        with self.assertRaises(Refused):exact_binding(self.b,p.owner,"RING_1",m["instance"],1)
        self.b.prepare(p,m,p.observed);self.b.dispatch(p,m,p.observed);self.h.durable=False
        with self.assertRaises(Refused):self.b.accept(p,raw,tag)
        with self.assertRaises(Refused):exact_binding(self.b,p.owner,"RING_1",m["instance"],1)
        self.h.durable=True;self.b.accept(p,raw,tag)
        body,proof=exact_binding(self.b,p.owner,"RING_1",m["instance"],1)
        self.assertEqual(body['item'],'origins_signature:f007/rift_ring')
        self.assertEqual((body,proof),exact_binding(self.b,p.owner,"RING_1",m["instance"],1))
        with self.assertRaises(Refused):exact_binding(self.b,p.owner,"RING_2",m["instance"],1)
        self.s.db.execute("UPDATE owner_operation SET tag=? WHERE nonce=?",(b'e'*32,p.nonce))
        with self.assertRaises(Refused):exact_binding(self.b,p.owner,"RING_1",m["instance"],1)
    def test_joint_order_and_lost_ack(self):
        p,m,raw,tag=self.plan();self.b.prepare(p,m,p.observed);self.b.dispatch(p,m,p.observed)
        self.h.durable=False
        with self.assertRaises(Refused):self.b.accept(p,raw,tag)
        self.assertEqual(self.g.recover_move(u(6))[1],"settled")
        self.assertIsNotNone(self.s.outstanding(p.owner));self.assertIsNone(self.s.release_permit(p))
        self.h.durable=True;a,b,permit=self.b.accept(p,raw,tag)
        self.assertEqual((a,b),("replay","settled"));self.assertIsNotNone(permit)
        self.assertEqual(self.b.accept(p,raw,tag)[:2],("replay","replay"))
    def test_delayed_dispatch_uses_actual_signed_tick(self):
        p,m,raw,tag=self.plan(7);self.b.prepare(p,m,p.observed);self.b.dispatch(p,m,p.observed+4)
        old=canonical(dict(m,nativeFileSha="c"*64));oldtag=mac(GEAR,GDOMAIN+old,"sha256")
        with self.assertRaises(Refused):self.b.accept(p,old,oldtag)
        self.assertEqual(self.b.accept(p,raw,tag)[:2],("settled","settled"))
        self.assertEqual(self.g._db.execute("SELECT tick FROM stage33_gear_owners").fetchone()[0],p.observed+7)
    def test_unstarted_and_bad_intent(self):
        p,m,raw,tag=self.plan()
        with self.assertRaises(Refused):self.b.accept(p,raw,tag)
        bad=Plan(p.world,p.deployment,p.owner,p.session,p.nonce,p.lane,p.revision,p.observed,p.expires,"8"*64)
        with self.assertRaises(Refused):self.b.prepare(bad,m,p.observed)
        self.b.prepare(p,m,p.observed);self.b.dispatch(p,m,p.observed)
        with self.assertRaises(Exception):self.b.accept(p,raw,b'z'*32)
        self.assertEqual(self.g.recover_move(u(6))[1],"dispatched")
        self.assertEqual(self.b.accept(p,raw,tag)[:2],("settled","settled"))
if __name__=="__main__":unittest.main()
