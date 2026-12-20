import hashlib
import multiprocessing
from dataclasses import replace
from pathlib import Path
import sqlite3
from tempfile import TemporaryDirectory
import unittest
from uuid import UUID

from canonical_drop_mailbox import _Mailbox
from canonical_drop_outbox import Conflict, Plan
from canonical_drop_redemption import NativeCommit, _Redemptions, open_redemption

WORLD = UUID(int=2001)
OWNER = UUID(int=1001)
OTHER = UUID(int=1002)
CLAIM = 'b' * 64
SAVE = '5' * 64


class Witness:
    def __init__(self, response):
        self.response = response
        self.calls = 0

    def lookup_committed(self, intent):
        self.calls += 1
        if isinstance(self.response, Exception):
            raise self.response
        return self.response


def child(path, attempt, gate, queue):
    with_store = _Redemptions(Path(path), WORLD)
    try:
        intent = with_store.begin(CLAIM, OWNER)
        if attempt is None:
            gate.wait(8)
            outcome = (intent.key, None, None)
        else:
            class ConcurrentWitness:
                def lookup_committed(self, exact):
                    # Both workers already read PENDING before either returns
                    # its intentionally synthetic native witness.
                    gate.wait(8)
                    return NativeCommit(exact, attempt)
            try:
                saved = with_store.reconcile(CLAIM, OWNER, ConcurrentWitness())
                outcome = (intent.key, saved.save_commit_digest, None)
            except Conflict as exc:
                outcome = (intent.key, None, str(exc))
        queue.put(outcome)
    finally:
        with_store.close()


class RedemptionTests(unittest.TestCase):
    def setUp(self):
        self.tmp = TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.path = Path(self.tmp.name) / 'mailbox.sqlite'
        box = _Mailbox(self.path)
        try:
            plan = Plan(CLAIM, OWNER, 'c' * 64, (('origins:internal_test_token', 1),))
            box.insert_once(plan, hashlib.sha256(plan.payload()).hexdigest())
        finally:
            box.close()
        self.redemption = _Redemptions(self.path, WORLD)
        self.addCleanup(self.redemption.close)

    def test_prepare_exact_items_and_intent_survive_retry_but_not_confirmed_payment(self):
        # The UI's pending listing is deliberately not a delivery authority.
        # Future native hosts need an immutable matching item snapshot and
        # durable intent from ONE transaction, not two unrelated reads.
        self.assertEqual(self.redemption.db.execute(
            'SELECT count(*) FROM drop_redemptions').fetchone(), (0,))
        delivery = self.redemption.prepare(CLAIM, OWNER)
        self.assertEqual(delivery.intent, self.redemption.begin(CLAIM, OWNER))
        self.assertEqual(delivery.items, (('origins:internal_test_token', 1),))
        self.assertEqual(self.redemption.pending(OWNER)[0].status, 'pending')
        second = _Redemptions(self.path, WORLD)
        try:
            self.assertEqual(second.prepare(CLAIM, OWNER), delivery)
            second.reconcile(CLAIM, OWNER, Witness(NativeCommit(delivery.intent, SAVE)))
            self.assertIsNone(self.redemption.prepare(CLAIM, OWNER))
            self.assertEqual(self.redemption.pending(OWNER), ())
        finally:
            second.close()

    def test_prepare_refuses_foreign_or_corrupt_entitlement_before_intent(self):
        with self.assertRaises(PermissionError):
            self.redemption.prepare(CLAIM, OTHER)
        self.redemption.db.execute('DELETE FROM drop_entitlements WHERE claim=?', (CLAIM,))
        with self.assertRaises(Conflict):
            self.redemption.prepare(CLAIM, OWNER)
        self.assertEqual(self.redemption.db.execute(
            'SELECT count(*) FROM drop_redemptions').fetchone(), (0,))

    def test_pending_view_is_owner_scoped_nonmutating_and_restart_safe(self):
        def grant(claim, owner, item):
            plan = Plan(claim, owner, 'c' * 64, ((item, 1),))
            self.redemption.insert_once(plan, hashlib.sha256(plan.payload()).hexdigest())
        grant('a'*64, OTHER, 'origins:other_token')
        grant('c'*64, OWNER, 'origins:second_token')
        listed = self.redemption.pending(OWNER, limit=1)[0]
        self.assertEqual((listed.claim, listed.status, listed.items),
                         (CLAIM,'available',(('origins:internal_test_token',1),)))
        self.assertEqual([r.claim for r in self.redemption.pending(OWNER, after=listed.claim)], ['c'*64])
        self.assertEqual([r.claim for r in self.redemption.pending(OTHER)], ['a'*64])
        self.assertEqual(self.redemption.db.execute('SELECT count(*) FROM drop_redemptions').fetchone()[0], 0)
        intent = self.redemption.begin(CLAIM, OWNER)
        self.assertEqual(self.redemption.pending(OWNER)[0].status, 'pending')
        self.assertIsNone(self.redemption.reconcile(CLAIM, OWNER, Witness(None)))
        second = _Redemptions(self.path, WORLD)
        try:
            self.assertEqual(second.pending(OWNER)[0].status, 'pending')
            second.reconcile(CLAIM, OWNER, Witness(NativeCommit(intent, SAVE)))
            self.assertEqual([r.claim for r in second.pending(OWNER)], ['c'*64])
        finally:
            second.close()

    def test_pending_view_fails_closed_on_invalid_paging_or_inconsistent_entitlement(self):
        for kwargs in ({'limit': True},{'limit': 0},{'limit': 51},{'after':'not-a-claim'}):
            with self.assertRaises(ValueError):
                self.redemption.pending(OWNER, **kwargs)
        self.redemption.db.execute('DELETE FROM drop_entitlements WHERE claim=?',(CLAIM,))
        with self.assertRaises(Conflict):
            self.redemption.pending(OWNER)
        self.assertEqual(self.redemption.pending(OTHER),())

    def run_parallel(self, attempts):
        ctx = multiprocessing.get_context('spawn')
        gate, queue = ctx.Barrier(len(attempts)), ctx.Queue()
        processes=[ctx.Process(target=child,args=(str(self.path), value, gate, queue)) for value in attempts]
        for process in processes:
            process.start()
        try:
            rows=[queue.get(timeout=15) for _ in attempts]
        finally:
            for process in processes:
                process.join(4)
                if process.is_alive():
                    process.terminate()
                    process.join()
            queue.close()
            queue.join_thread()
        self.assertEqual([p.exitcode for p in processes],[0]*len(attempts))
        return rows

    def test_production_factory_refuses_without_creating_or_touching_file(self):
        unregistered = Path(self.tmp.name) / 'forbidden.sqlite'
        with self.assertRaises(PermissionError):
            open_redemption(unregistered, WORLD)
        self.assertFalse(unregistered.exists())

    def test_recipient_and_world_cannot_claim_or_route_foreign_entitlement(self):
        with self.assertRaises(PermissionError):
            self.redemption.begin(CLAIM, OTHER)
        with self.assertRaises(PermissionError):
            self.redemption.begin('f'*64, OWNER)
        with self.assertRaises(Conflict):
            _Redemptions(self.path, UUID(int=9999))
        self.assertEqual(self.redemption.db.execute('SELECT COUNT(*) FROM drop_redemptions').fetchone(), (0,))
        w = Witness(None)
        with self.assertRaises(Conflict):
            self.redemption.reconcile(CLAIM, OWNER, w)
        self.assertEqual(w.calls, 0)
        intent = self.redemption.begin(CLAIM, OWNER)
        self.assertEqual(intent.owner, OWNER)
        self.assertEqual(intent.world, WORLD)

    def test_capacity_absence_or_ambiguous_response_cannot_complete_or_reallocate(self):
        intent = self.redemption.begin(CLAIM, OWNER)
        with self.assertRaises(TimeoutError):
            self.redemption.reconcile(CLAIM, OWNER, Witness(TimeoutError('unknown player save')))
        self.assertIsNone(self.redemption.reconcile(CLAIM, OWNER, Witness(None)))  # no commit, e.g. full
        with self.assertRaises(Conflict):
            self.redemption.reconcile(CLAIM, OWNER, Witness(True))  # bare unproven callback success
        for altered in (replace(intent, owner=OTHER), replace(intent, world=OTHER),
                        replace(intent, key='a'*64), replace(intent, claim='d'*64),
                        replace(intent, entitlement_digest='7'*64)):
            with self.assertRaises(Conflict):
                self.redemption.reconcile(CLAIM, OWNER, Witness(NativeCommit(altered, SAVE)))
        with self.assertRaises(Conflict):
            self.redemption.reconcile(CLAIM, OWNER, Witness(NativeCommit(intent, 'not-a-save')))
        self.assertEqual(self.redemption.begin(CLAIM, OWNER), intent)
        self.assertEqual(self.redemption.db.execute('SELECT save_commit_digest FROM drop_redemptions').fetchall(), [(None,)])

    def test_lost_sqlite_ack_recovers_same_marker_after_independent_reopen(self):
        intent = self.redemption.begin(CLAIM, OWNER)
        self.redemption.db.execute('''CREATE TRIGGER fail_ack BEFORE UPDATE ON drop_redemptions
            BEGIN SELECT RAISE(FAIL,'synthetic SQLite acknowledgement failure'); END''')
        with self.assertRaises(sqlite3.IntegrityError):
            self.redemption.reconcile(CLAIM, OWNER, Witness(NativeCommit(intent, SAVE)))
        self.redemption.db.execute('DROP TRIGGER fail_ack')
        recovered = _Redemptions(self.path, WORLD)
        try:
            w = Witness(NativeCommit(intent, SAVE))
            self.assertEqual(recovered.reconcile(CLAIM, OWNER, w), NativeCommit(intent, SAVE))
            self.assertEqual(self.redemption.reconcile(CLAIM, OWNER, w), NativeCommit(intent, SAVE))
            self.assertEqual(w.calls, 1)
            self.assertEqual(self.redemption.db.execute('SELECT COUNT(*) FROM drop_entitlements').fetchone(), (1,))
        finally:
            recovered.close()

    def test_cross_process_identical_native_marks_confirm_once(self):
        rows=self.run_parallel([SAVE,SAVE])
        self.assertEqual(rows[0],rows[1])
        self.assertEqual(rows[0][1:],(SAVE,None))
        self.assertEqual(self.redemption.db.execute('SELECT save_commit_digest,blocked FROM drop_redemptions').fetchall(),
                         [(SAVE,0)])

    def test_cross_process_intent_idempotence_and_conflicting_marker_quarantine(self):
        first = self.run_parallel([None,None])
        self.assertEqual(first[0], first[1])
        votes = self.run_parallel([SAVE,'6'*64])
        self.assertEqual({v[0] for v in votes},{first[0][0]})
        self.assertEqual(sum(v[1] is not None for v in votes),1)
        self.assertEqual(sum(v[2] is not None for v in votes),1)
        agreed = next(v[1] for v in votes if v[1] is not None)
        self.assertEqual(self.redemption.db.execute('SELECT save_commit_digest,blocked FROM drop_redemptions').fetchall(),[(agreed,1)])
        self.assertEqual(self.redemption.pending(OWNER)[0].status, "quarantined")
        with self.assertRaisesRegex(Conflict,'quarantined'):
            self.redemption.reconcile(CLAIM,OWNER,Witness(None))
        with self.assertRaisesRegex(Conflict,'quarantined'):
            self.redemption.begin(CLAIM,OWNER)

    def test_tampered_entitlement_or_intent_never_queries_player_save(self):
        intent=self.redemption.begin(CLAIM, OWNER)
        w=Witness(NativeCommit(intent,SAVE))
        self.redemption.db.execute('UPDATE drop_redemptions SET owner=?',(OTHER.hex,))
        with self.assertRaises(Conflict):
            self.redemption.reconcile(CLAIM, OWNER, w)
        self.redemption.db.execute('UPDATE drop_redemptions SET owner=?',(OWNER.hex,))
        self.redemption.db.execute('DELETE FROM drop_entitlements')
        with self.assertRaises(Conflict):
            self.redemption.reconcile(CLAIM, OWNER, w)
        self.assertEqual(w.calls,0)


if __name__ == '__main__':
    unittest.main()
