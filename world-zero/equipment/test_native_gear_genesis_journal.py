"""Actual SQLite/fork controls; fake host never becomes production authority."""
from concurrent.futures import ThreadPoolExecutor
from dataclasses import replace
from multiprocessing import Process
import os
import sqlite3
from threading import Barrier
from uuid import uuid4

from native_gear_genesis_journal import IssuanceSlots, PaidIntent, PrimaryProof
from native_title_handover import Genesis, HandoverSlots
from private_slots import Refused, _EquipmentSlots
from test_native_title_handover import Host, mark
from test_private_slots import SlotFixture


class FakeHost(Host):
    def __init__(self,world):
        super().__init__(world)
        self.paid={}
        self.primary={}

    def durable_paid_genesis(self,world,serial):
        return self.paid.get(serial)

    def durable_primary_genesis(self,world,serial):
        return self.primary.get(serial)


def crash(path,authority,host,world,i):
    j=IssuanceSlots(path,authority,host,world)
    j.dispatch_once(i)
    os._exit(79)


class IssuanceTests(SlotFixture):
    def setUp(self):
        super().setUp()
        self.world=uuid4()
        self.host=FakeHost(self.world)
        self.gear=self.item()
        self.intent=PaidIntent(self.world,uuid4(),uuid4(),self.gear,7,18,mark('pre-save'))
        self.proof=PrimaryProof(self.intent,self.gear.identity_evidence,19,mark('primary'),7,1,True)
        self.host.paid[self.gear.instance]=self.intent

    def ledger(self,cls=IssuanceSlots):
        j=cls(self.path,self.auth,self.host,self.world)
        self.addCleanup(j.close)
        return j

    def test_reserve_refuses_legacy_equip_and_genesis_until_exact_adoption(self):
        j=self.ledger()
        self.assertEqual(j.reserve(self.gear.instance),self.intent)
        legacy=_EquipmentSlots(self.path,self.auth);self.addCleanup(legacy.close)
        self.host.originals[self.gear.instance]=Genesis(self.world,self.proof.primary_digest,self.gear,1,True)
        handover=self.ledger(HandoverSlots)
        with self.assertRaisesRegex(sqlite3.IntegrityError,'unsettled equipment issuance'):
            legacy.equip(self.gear.owner,'ring_1',self.gear.instance,uuid4())
        with self.assertRaisesRegex(sqlite3.IntegrityError,'unsettled equipment issuance'):
            handover.register_issued(self.gear.instance)
        with self.assertRaises(Refused):
            j.adopt(self.intent)
        j.dispatch_once(self.intent)
        self.host.primary[self.gear.instance]=self.proof
        self.assertEqual(j.adopt(self.intent),(self.gear,1,None))
        self.assertEqual(j.recovery(self.gear.instance),(self.intent,'adopted'))
        self.assertEqual(legacy.equip(self.gear.owner,'ring_1',self.gear.instance,uuid4()),'applied')
        with self.assertRaises(Refused):
            j.adopt(self.intent)

    def test_crash_after_dispatch_keeps_fence_no_native_replay(self):
        j=self.ledger()
        j.reserve(self.gear.instance)
        p=Process(target=crash,args=(self.path,self.auth,self.host,self.world,self.intent))
        p.start();p.join(5)
        self.assertEqual(p.exitcode,79)
        reopened=self.ledger()
        self.assertEqual(reopened.recovery(self.gear.instance),(self.intent,'dispatched'))
        with self.assertRaises(Refused): reopened.dispatch_once(self.intent)
        with self.assertRaises(Refused): reopened.adopt(self.intent)
        with self.assertRaises(Refused): reopened.title(self.gear.instance)
        self.host.primary[self.gear.instance]=self.proof
        self.assertEqual(reopened.adopt(self.intent)[0],self.gear)

    def test_no_bad_native_evidence_adopts(self):
        j=self.ledger();j.reserve(self.gear.instance);j.dispatch_once(self.intent)
        for p in (replace(self.proof,generation=18),replace(self.proof,slot=8),replace(self.proof,epoch=2),
                  replace(self.proof,primary_digest=self.intent.pre_record_digest),
                  replace(self.proof,receipt_fingerprint=mark('wrong')),replace(self.proof,primary_durable=False),
                  replace(self.proof,intent=replace(self.intent,session=uuid4()))):
            self.host.primary[self.gear.instance]=p
            with self.subTest(p=p),self.assertRaises(Refused):j.adopt(self.intent)
        self.assertEqual(j.recovery(self.gear.instance),(self.intent,'dispatched'))

    def test_atomic_adoption_rollback_and_one_payment_one_serial_race(self):
        other=self.item(owner=self.b)
        self.host.paid[other.instance]=replace(self.intent,item=other)
        first=self.ledger();barrier=Barrier(2)
        def reserve(serial):
            db=IssuanceSlots(self.path,self.auth,self.host,self.world)
            try:
                barrier.wait(timeout=2)
                try:return db.reserve(serial)
                except Refused:return None
            finally:db.close()
        with ThreadPoolExecutor(2) as pool:
            outcomes=list(pool.map(reserve,(self.gear.instance,other.instance)))
        (winner,)=tuple(o for o in outcomes if o is not None)
        first.dispatch_once(winner)
        self.host.primary[winner.item.instance]=replace(self.proof,intent=winner,
            receipt_fingerprint=winner.item.identity_evidence)
        with sqlite3.connect(self.path) as ext:
            ext.execute("""CREATE TRIGGER test_abort BEFORE INSERT ON gear_title_history
                         BEGIN SELECT RAISE(ABORT,'history write aborted');END""")
        with self.assertRaisesRegex(sqlite3.IntegrityError,'history write aborted'):
            first.adopt(winner)
        self.assertEqual(first.recovery(winner.item.instance)[1],'dispatched')
        with self.assertRaises(Refused):first.title(winner.item.instance)
        with sqlite3.connect(self.path) as ext:ext.execute('DROP TRIGGER test_abort')
        self.assertEqual(first.adopt(winner)[0],winner.item)

    def test_pending_owner_is_fenced_even_under_a_second_payment(self):
        next_item=self.item()
        self.host.paid[next_item.instance]=replace(self.intent,item=next_item,payment=uuid4())
        j=self.ledger()
        j.reserve(self.gear.instance)
        with self.assertRaisesRegex(Refused,'owner already has unsettled'):
            j.reserve(next_item.instance)
        j.dispatch_once(self.intent)
        with self.assertRaisesRegex(Refused,'owner already has unsettled'):
            j.reserve(next_item.instance)
