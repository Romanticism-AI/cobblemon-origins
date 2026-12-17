from dataclasses import replace
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch
from uuid import UUID

from canonical_drop_outbox import Conflict, Plan, Receipt, _Outbox
from canonical_drop_delivery import Result, _step, open_coordinator


class LedgerFixture:
    """Synthetic sink only for control-flow tests; never counts as Minecraft delivery."""
    def __init__(self):
        self.receipts = {}
        self.inserts = 0
        self.available = True
        self.fail_after_insert = False

    def lookup(self, claim):
        return self.receipts.get(claim)

    def insert_once(self, plan, digest):
        if not self.available:
            return None
        self.inserts += 1
        receipt = self.receipts.setdefault(plan.claim, Receipt(plan.claim, digest, plan.recipient))
        if self.fail_after_insert:
            raise OSError('receipt reply lost after durable insertion')
        return receipt


class DeliveryTest(unittest.TestCase):
    plan = Plan('a'*64, UUID(int=1), 'b'*64, (('origins:test_resource',1),))

    def setUp(self):
        self.tmp = TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.path = Path(self.tmp.name)/'outbox.sqlite'
        self.q = self.reopen()
        self.sink = LedgerFixture()

    def reopen(self):
        q = _Outbox(self.path)
        self.addCleanup(q.close)
        return q

    def test_no_runtime_factory(self):
        with self.assertRaises(PermissionError):
            open_coordinator()
        self.assertIs(_step(self.q,self.sink,0), Result.IDLE)

    def test_network_failure_after_atomic_insert_reconciles_without_repay(self):
        self.q.stage(self.plan)
        self.sink.fail_after_insert = True
        with self.assertRaises(OSError):
            _step(self.q,self.sink,0,ttl=2)
        self.assertEqual(self.sink.inserts,1)
        after = self.reopen()
        self.assertIs(_step(after,self.sink,1), Result.IDLE)
        self.assertIs(_step(after,self.sink,2), Result.RECOVERED)
        self.assertEqual(self.sink.inserts,1)
        self.assertEqual(after.stage(self.plan),'done')

    def test_receipt_is_reused_on_database_acknowledgement_failure(self):
        self.q.stage(self.plan)
        with patch.object(self.q, 'acknowledge',side_effect=OSError):
            with self.assertRaises(OSError):
                _step(self.q,self.sink,1,ttl=2)
        self.assertIs(_step(self.reopen(),self.sink,3), Result.RECOVERED)
        self.assertEqual(self.sink.inserts,1)

    def test_no_auto_ack_for_deferred_or_mismatched_receipt(self):
        self.q.stage(self.plan)
        self.sink.available = False
        self.assertIs(_step(self.q,self.sink,0,ttl=2), Result.DEFERRED)
        self.assertEqual(self.q.stage(self.plan),'pending')
        self.sink.receipts[self.plan.claim] = Receipt(self.plan.claim,'e'*64,UUID(int=2))
        with self.assertRaises(Conflict):
            _step(self.reopen(),self.sink,2)
        self.assertEqual(self.sink.inserts,0)
        self.assertEqual(self.q.stage(self.plan),'pending')

    def test_lookup_failure_never_guesses_not_delivered(self):
        self.q.stage(self.plan)
        with patch.object(self.sink,'lookup',side_effect=OSError):
            with self.assertRaises(OSError):
                _step(self.q,self.sink,0)
        self.assertEqual(self.sink.inserts,0)

    def test_bad_staged_bytes_never_reach_sink(self):
        self.q.stage(self.plan)
        lease = self.q.lease(0)
        with patch.object(self.q,'lease', return_value=replace(lease,payload=lease.payload+b' ')):
            with patch.object(self.sink,'lookup') as spy:
                with self.assertRaises(Conflict):
                    _step(self.q,self.sink,1)
                spy.assert_not_called()

    def test_first_success_and_repeat_do_not_redeliver(self):
        self.q.stage(self.plan)
        self.assertIs(_step(self.q,self.sink,0), Result.INSERTED_OR_ALREADY_PRESENT)
        self.assertIs(_step(self.reopen(),self.sink,30), Result.IDLE)
        self.assertEqual(self.sink.inserts,1)


if __name__=='__main__':
    unittest.main()
