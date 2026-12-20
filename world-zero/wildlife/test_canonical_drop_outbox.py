from dataclasses import replace
from hashlib import sha256
import sqlite3
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from uuid import UUID

from canonical_drop_outbox import Conflict, Lease, Plan, Receipt, _Outbox, open_delivery


class DropOutboxTest(unittest.TestCase):
    fixture = Plan('a'*64, UUID(int=1), 'b'*64, (('origins:test_resource',1),))

    def setUp(self):
        self.tmp = TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.path = Path(self.tmp.name)/'outbox.sqlite'

    def store(self):
        q = _Outbox(self.path)
        self.addCleanup(q.close)
        return q

    def test_production_entry_off_does_not_create_file(self):
        with self.assertRaises(PermissionError):
            open_delivery(self.path)
        self.assertFalse(self.path.exists())

    def test_same_claim_once_even_after_empty_roll(self):
        q = self.store()
        empty = replace(self.fixture,items=())
        self.assertEqual(q.stage(empty),'empty')
        self.assertEqual(self.store().stage(empty),'empty')
        self.assertIsNone(q.lease(0))
        with self.assertRaises(Conflict):
            q.stage(self.fixture)

    def test_crash_requeues_without_recipient_or_payload_changes(self):
        q = self.store()
        self.assertEqual(q.stage(self.fixture),'pending')
        a = q.lease(4,ttl=3)
        restarted = self.store()
        self.assertIsNone(restarted.lease(6))
        b = restarted.lease(7)
        self.assertNotEqual(a.token,b.token)
        self.assertEqual((a.claim,a.payload,a.digest),(b.claim,b.payload,b.digest))
        receipt = Receipt(b.claim,b.digest,self.fixture.recipient)
        with self.assertRaises(Conflict):
            q.acknowledge(a,receipt)
        self.assertTrue(restarted.acknowledge(b,receipt))
        self.assertFalse(restarted.acknowledge(b,receipt))
        self.assertEqual(self.store().stage(self.fixture),'done')
        self.assertIsNone(self.store().lease(1000))

    def test_legacy_migration_preserves_old_claims_and_live_lease(self):
        plans = [replace(self.fixture, claim=c * 64) for c in 'abc']
        empty = replace(self.fixture,claim='d'*64,items=())
        token = 'e'*32
        with sqlite3.connect(self.path) as old:
            old.execute("""CREATE TABLE claims(
                claim TEXT PRIMARY KEY, payload BLOB NOT NULL, digest TEXT NOT NULL,
                recipient TEXT NOT NULL, state TEXT NOT NULL CHECK(state IN ('pending','empty','done')),
                lease_token TEXT, lease_until INTEGER,
                CHECK ((lease_token IS NULL)=(lease_until IS NULL)),
                CHECK (state='pending' OR lease_token IS NULL))""")
            for plan,state,lease,until in ((plans[0],'pending',token,10),
                                           (plans[1],'pending',None,None),
                                           (plans[2],'done',None,None),(empty,'empty',None,None)):
                payload = plan.payload()
                old.execute('INSERT INTO claims VALUES(?,?,?,?,?,?,?)',
                            (plan.claim,payload,sha256(payload).hexdigest(),plan.recipient.hex,
                             state,lease,until))
        old.close()
        q = self.store()
        self.assertEqual(q.stage(plans[2]),'done')
        self.assertEqual(q.stage(empty),'empty')
        self.assertEqual(q.lease(9).claim,plans[1].claim)
        body = plans[0].payload()
        digest = sha256(body).hexdigest()
        self.assertTrue(q.acknowledge(Lease(plans[0].claim,token,10,body,digest),
                                      Receipt(plans[0].claim,digest,plans[0].recipient)))
        restarted = self.store()
        self.assertEqual(restarted.stage(plans[0]),'done')
        self.assertEqual(restarted.lease(100).claim,plans[1].claim)

    def test_rotation_neither_starves_deferred_claim_nor_later_arrivals(self):
        a,b,c = [replace(self.fixture,claim=k*64) for k in 'abc']
        q = self.store()
        q.stage(a)
        q.stage(b)
        self.assertEqual(q.lease(0,ttl=1).claim,a.claim)
        q.stage(c)  # A belongs ahead of C, but behind B.
        for t, plan in ((10,b),(20,a),(30,c),(40,b),(50,a)):
            self.assertEqual(self.store().lease(t,ttl=1).claim,plan.claim)

    def test_identity_rebinding_prevented(self):
        q = self.store()
        q.stage(self.fixture)
        for new in (replace(self.fixture,recipient=UUID(int=2)),replace(self.fixture,policy_digest='d'*64),
                    replace(self.fixture,items=(('origins:other',1),))):
            with self.subTest(new=new), self.assertRaises(Conflict):
                q.stage(new)

    def test_wrong_receipt_does_not_release_or_acknowledge(self):
        q = self.store()
        q.stage(self.fixture)
        a = q.lease(0)
        for receipt in (Receipt(a.claim,'c'*64,self.fixture.recipient),Receipt(a.claim,a.digest,UUID(int=2))):
            with self.assertRaises(Conflict):
                q.acknowledge(a,receipt)
        self.assertIsNone(self.store().lease(5))
        self.assertTrue(q.acknowledge(a,Receipt(a.claim,a.digest,self.fixture.recipient)))

    def test_lease_time_and_item_identity_are_strict(self):
        q = self.store()
        for p in (replace(self.fixture,items=(('minecraft:diamond',1),)),
                  replace(self.fixture,items=(('origins:test',True),)),
                  replace(self.fixture,items=(('origins:test',1),('origins:test',1)))):
            with self.assertRaises(ValueError):
                q.stage(p)
        with self.assertRaises(ValueError):
            q.lease(-1)
        with self.assertRaises(ValueError):
            q.lease(0,ttl=301)

if __name__ == '__main__':
    unittest.main()
