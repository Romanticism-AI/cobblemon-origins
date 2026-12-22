from pathlib import Path
from tempfile import TemporaryDirectory
import json, sqlite3, unittest
from uuid import UUID
from hmac import digest as mac
from hashlib import sha256
from private_slots import OwnedItem,Refused
from native_title_handover import Genesis
from stage33_gear_operation_journal import Stage33GearOperationJournal,Authority,SCHEMA,DOMAIN,STAGE,GEOMETRY,canonical,open_stage33_gear_operation

def u(i):return UUID(int=i)
KEY=b"x"*32
class Host:
    def __init__(self):
        self.plan={};self.items={};self.unstarted=True
    def original(self,world,serial):return Genesis(world,"9"*64,self.items[serial],1,True)
    def stage33_gear_plan(self,nonce):return self.plan.get(nonce)
    def stage33_gear_authority(self,m):
        item=self.items[UUID(m["instance"])]
        return Authority(item.owner,UUID(m["session"]),item.instance,m["epoch"],item.item_key,item.identity_evidence,"8"*64,m["before"])
    def stage33_gear_unstarted(self,m):return self.unstarted
class ItemAuthority:
    def owned_item(self,owner,serial):return None
    def signature_eligibility(self,item):return None
class Gear(unittest.TestCase):
    def setUp(self):
        self.tmp=TemporaryDirectory();self.path=Path(self.tmp.name)/"gear.sqlite";self.host=Host();self.auth=ItemAuthority()
        self.owner,self.session,self.world,self.deployment,self.serial=(u(i) for i in range(1,6))
        self.host.items[self.serial]=OwnedItem(self.owner,self.serial,"origins_signature:f007/rift_ring","ring","2"*64,"F007","cobblemon:abra",2)
        self.j=self.open()
        self.j.register_issued(self.serial)
    def tearDown(self):self.j.close();self.tmp.cleanup()
    def open(self):return Stage33GearOperationJournal(self.path,self.auth,self.host,self.world,self.deployment,KEY)
    def plan(self,nonce=6,revision=1,slot="RING_1",equip=True,before="a",after="b",tick=2**33+5):
        m=dict(schema=SCHEMA,owner=str(self.owner),session=str(self.session),world=str(self.world),deployment=str(self.deployment),nonce=str(u(nonce)),stage=STAGE,geometry=GEOMETRY,
               slot=slot,bag=10,selected=0,equip=equip,instance=str(self.serial),epoch=1,revision=revision,tick=tick,before=before*64,after=after*64)
        self.host.plan[u(nonce)]=m;return m
    def receipt(self,m,file="c"):
        payload=canonical(dict(m,nativeFileSha=file*64,committedTick=m["tick"]));return payload,mac(KEY,DOMAIN+payload,"sha256")
    def test_java_wire_golden(self):
        a=self.plan()
        self.assertEqual(sha256(self.receipt(a)[0]).hexdigest(),"fb2a85af79510299098b59a2ce566481916f0f9672a4a23df9ffba0cefeb0772")
    def test_native_roundtrip_restart_exact_replay(self):
        a=self.plan();self.assertEqual(self.j.reserve_move(u(6)),a);self.assertEqual(self.j.dispatch_move_once(a),a)
        self.assertEqual(self.j.settle_move(*self.receipt(a)),"settled")
        self.assertEqual(self.j.native_bindings(self.owner),(("RING_1",self.serial.hex,1,u(6).hex),))
        self.j.close();self.j=self.open()
        self.assertEqual(self.j.settle_move(*self.receipt(a)),"replay")
        with self.assertRaises(Refused):self.j.settle_move(*self.receipt(a,"d"))
        b=self.plan(7,2,equip=False,before="b",after="a",tick=a["tick"]+1)
        self.j.reserve_move(u(7));self.j.dispatch_move_once(b)
        with self.assertRaises(Refused):self.j.settle_move(*self.receipt(b))
        self.assertEqual(self.j.settle_move(*self.receipt(b,"d")),"settled");self.assertEqual(self.j.native_bindings(self.owner),())
        self.assertEqual(self.j.settle_move(*self.receipt(a)),"replay")
        self.assertEqual(self.j.native_bindings(self.owner),())
    def test_pending_fences_and_cancel(self):
        a=self.plan();self.j.reserve_move(u(6))
        b=self.plan(7)
        with self.assertRaises(Refused):self.j.reserve_move(u(7))
        other=sqlite3.connect(self.path)
        with self.assertRaises(sqlite3.IntegrityError):other.execute("UPDATE gear_title SET pending='bad' WHERE serial=?",(self.serial.hex,))
        other.rollback()
        with self.assertRaises(sqlite3.IntegrityError):other.execute("INSERT INTO gear_handover_seats VALUES(?,?)",(self.owner.hex,"bad"))
        other.rollback();other.close()
        self.assertFalse(self.j.recover_move(u(6))[1]=="settled")
        self.host.unstarted=False
        with self.assertRaises(Refused):self.j.cancel_reserved_move(a)
        self.host.unstarted=True;self.assertTrue(self.j.cancel_reserved_move(a))
        self.j.reserve_move(u(7));self.j.dispatch_move_once(b)
        self.assertFalse(self.j.cancel_reserved_move(b))
        with self.assertRaises(Refused):self.j.dispatch_move_once(b)
    def test_scope_and_proof_refusals(self):
        a=self.plan();a["geometry"]="3"*64
        with self.assertRaises(Refused):self.j.reserve_move(u(6))
        a=self.plan();self.j.reserve_move(u(6));self.j.dispatch_move_once(a)
        raw,tag=self.receipt(a)
        with self.assertRaises(Refused):self.j.settle_move(raw,b"z"*32)
        wrong=dict(a,after="e"*64)
        with self.assertRaises(Refused):self.j.settle_move(*self.receipt(wrong))
        with self.assertRaises(Refused):self.j.settle_move(raw+b" ",mac(KEY,DOMAIN+raw+b" ","sha256"))
        self.assertEqual(self.j.settle_move(raw,tag),"settled")
        self.assertRaises(PermissionError,open_stage33_gear_operation,self.path)
    def test_native_equipped_blocks_legacy_title_transfer(self):
        a=self.plan();self.j.reserve_move(u(6));self.j.dispatch_move_once(a);self.j.settle_move(*self.receipt(a))
        other=sqlite3.connect(self.path)
        with self.assertRaises(sqlite3.IntegrityError):other.execute("UPDATE gear_title SET pending='transfer' WHERE serial=?",(self.serial.hex,))
        other.rollback()
        with self.assertRaises(sqlite3.IntegrityError):other.execute("INSERT INTO equipment_slots_v1 VALUES(?,?,?,?,?,?,?,?)",(self.owner.hex,"ring_1",self.serial.hex,"origins_signature:f007/rift_ring","F007","cobblemon:abra","2"*64,"8"*64))
        other.rollback();other.close()
if __name__=="__main__":unittest.main()
