from dataclasses import replace
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from uuid import UUID

from canonical_drop_outbox import Conflict, Plan, Receipt, _Outbox, open_delivery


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
