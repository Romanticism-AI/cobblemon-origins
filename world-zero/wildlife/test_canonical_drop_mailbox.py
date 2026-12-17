from concurrent.futures import ThreadPoolExecutor
from dataclasses import replace
from hashlib import sha256
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch
from uuid import UUID

from canonical_drop_delivery import _step, Result
from canonical_drop_mailbox import _Mailbox, open_mailbox
from canonical_drop_outbox import _Outbox, Conflict, Plan


class MailboxTest(unittest.TestCase):
    # Fixed test identifiers; no Cobblemon proof or account is simulated as genuine.
    plan = Plan('a'*64, UUID(int=1), 'b'*64,
                (('origins:test_common',1),('origins:test_rare',1)))

    def setUp(self):
        tmp = TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.path = Path(tmp.name)/'mailbox.sqlite'
        self.queue_path = Path(tmp.name)/'outbox.sqlite'
        self.digest = sha256(self.plan.payload()).hexdigest()

    def mailbox(self):
        m = _Mailbox(self.path)
        self.addCleanup(m.close)
        return m

    def outbox(self):
        q = _Outbox(self.queue_path)
        self.addCleanup(q.close)
        return q

    def test_default_off_never_creates_file(self):
        with self.assertRaises(PermissionError):
            open_mailbox(self.path)
        self.assertFalse(self.path.exists())

    def test_same_durable_entitlement_survives_ack_failure(self):
        q, m = self.outbox(), self.mailbox()
        q.stage(self.plan)
        with patch.object(q,'acknowledge',side_effect=OSError('receipt was not acknowledged')):
            with self.assertRaises(OSError):
                _step(q,m,0,ttl=3)
        fresh_q, fresh_m = self.outbox(), self.mailbox()
        self.assertIs(_step(fresh_q,fresh_m,3),Result.RECOVERED)
        self.assertEqual(fresh_q.stage(self.plan),'done')
        self.assertEqual(fresh_m.db.execute('SELECT count(*) FROM drop_receipts').fetchone(),(1,))
        self.assertEqual(fresh_m.db.execute('SELECT count(*) FROM drop_entitlements').fetchone(),(2,))

    def test_second_item_write_failure_rolls_back_every_row(self):
        m = self.mailbox()
        m.db.execute("""CREATE TRIGGER fail_rare BEFORE INSERT ON drop_entitlements
                        WHEN NEW.item_id='origins:test_rare'
                        BEGIN SELECT RAISE(ABORT,'forced write failure'); END""")
        with self.assertRaisesRegex(Exception,'forced write failure'):
            m.insert_once(self.plan,self.digest)
        self.assertIsNone(self.mailbox().lookup(self.plan.claim))
        self.assertEqual(m.db.execute('SELECT count(*) FROM drop_entitlements').fetchone(),(0,))
        m.db.execute('DROP TRIGGER fail_rare')
        self.assertIsNotNone(m.insert_once(self.plan,self.digest))

    def test_two_connections_converge_to_same_receipt(self):
        self.mailbox()  # establish schema before racing independent real writers
        def operation(_):
            m = _Mailbox(self.path)
            try:
                return m.insert_once(self.plan,self.digest)
            finally:
                m.close()
        with ThreadPoolExecutor(max_workers=2) as workers:
            receipts = list(workers.map(operation,range(2)))
        self.assertEqual(receipts[0],receipts[1])
        self.assertEqual(self.mailbox().db.execute('SELECT count(*) FROM drop_entitlements').fetchone(),(2,))

    def test_rebinding_or_changed_digest_cannot_issue_another_item(self):
        m = self.mailbox()
        m.insert_once(self.plan,self.digest)
        for changed in (replace(self.plan,recipient=UUID(int=3)),
                        replace(self.plan,items=(('origins:other',1),)),
                        replace(self.plan,policy_digest='d'*64)):
            with self.assertRaises(Conflict):
                m.insert_once(changed,sha256(changed.payload()).hexdigest())
        with self.assertRaises(Conflict):
            m.insert_once(self.plan,'d'*64)
        self.assertEqual(m.db.execute('SELECT count(*) FROM drop_entitlements').fetchone(),(2,))

    def test_missing_entitlement_fails_closed_instead_of_reissuing(self):
        m = self.mailbox()
        m.insert_once(self.plan,self.digest)
        m.db.execute("DELETE FROM drop_entitlements WHERE item_id='origins:test_rare'")
        with self.assertRaises(Conflict):
            self.mailbox().lookup(self.plan.claim)
        with self.assertRaises(Conflict):
            m.insert_once(self.plan,self.digest)

if __name__ == '__main__':
    unittest.main()
