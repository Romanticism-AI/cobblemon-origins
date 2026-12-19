from concurrent.futures import ThreadPoolExecutor
from dataclasses import replace
from pathlib import Path
from tempfile import TemporaryDirectory
import sqlite3
import unittest
from uuid import UUID

from canonical_drop_evidence_gate import End, RetainedWildEnd, Start
from canonical_drop_outbox import Conflict, Plan, Receipt, _Outbox
from canonical_drop_spawn_ledger import _SpawnLedger, open_spawn_ledger
from canonical_drop_tables import Species, claim_identity


class TestLedger(unittest.TestCase):
    # Test identifiers and observations exercise the storage contract only.
    native = Species('F028','cobblemon:swinub',('Articuno',),'agent_reviewed',())

    def setUp(self):
        tmp = TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.path = Path(tmp.name)/'ledger.sqlite'

    def open(self):
        ledger = _SpawnLedger(self.path)
        self.addCleanup(ledger.close)
        return ledger

    def setup_encounter(self):
        q = self.open()
        binding = q.assign(UUID(int=1),'test-world','Articuno',self.native,base_wild_original=True)
        start = Start(UUID(int=2),UUID(int=3),binding,True)
        end = End(start.battle,start.participant,binding.specimen,1,1,'VICTORY',True,True,True,True)
        plan = Plan(claim_identity(start.battle,binding.specimen),start.participant,'c'*64,(('origins:test_resource',1),))
        return q,binding,start,end,plan

    def consume(self,q,start,end,plan):
        return q.consume(start,end,self.native,plan,won_in_current_instance=True)

    def test_runtime_entry_disabled_without_writes(self):
        with self.assertRaises(PermissionError):
            open_spawn_ledger(self.path)
        self.assertFalse(self.path.exists())

    def test_reopened_reservation_and_consume_are_idempotent(self):
        q,binding,start,end,plan = self.setup_encounter()
        self.assertTrue(q.reserve(start))
        fresh = self.open()
        self.assertEqual(fresh.assign(binding.specimen,binding.world,binding.realm,self.native,base_wild_original=True),binding)
        self.assertFalse(fresh.reserve(start))
        self.assertEqual(self.consume(fresh,start,end,plan),'pending')
        self.assertEqual(self.consume(self.open(),start,end,plan),'pending')
        self.assertEqual(fresh.db.execute('SELECT count(*) FROM claims').fetchone(),(1,))
        with self.assertRaises(Conflict):
            self.consume(fresh,start,end,replace(plan,policy_digest='d'*64))

    def test_empty_claim_is_consumed_without_delivery(self):
        q,_,start,end,plan = self.setup_encounter()
        q.reserve(start)
        self.assertEqual(self.consume(q,start,end,replace(plan,items=())),'empty')
        self.assertIsNone(self.open().lease(0))
        with self.assertRaises(Conflict):
            self.consume(self.open(),start,end,plan)

    def test_mismatched_binding_result_and_player_fail_closed(self):
        q,binding,start,end,plan = self.setup_encounter()
        with self.assertRaises(Conflict):
            self.consume(q,start,end,plan)
        q.reserve(start)
        with self.assertRaises(Conflict):
            q.assign(binding.specimen,'different',binding.realm,self.native,base_wild_original=True)
        with self.assertRaises(Conflict):
            q.reserve(replace(start,participant=UUID(int=99)))
        with self.assertRaises(Conflict):
            q.reserve(replace(start,battle=UUID(int=99)))
        with self.assertRaises(ValueError):
            self.consume(q,start,replace(end,result='CAPTURE'),plan)
        with self.assertRaises(Conflict):
            self.consume(q,start,end,replace(plan,recipient=UUID(int=99)))
        self.assertIsNone(q.lease(0))

    def test_consumption_write_failure_rolls_back_outbox_staging(self):
        q,_,start,end,plan = self.setup_encounter()
        q.reserve(start)
        q.db.execute("""CREATE TRIGGER fail_consume BEFORE UPDATE OF staged_claim ON drop_spawns
                        BEGIN SELECT RAISE(ABORT,'forced consume failure'); END""")
        with self.assertRaisesRegex(sqlite3.IntegrityError,'forced consume failure'):
            self.consume(q,start,end,plan)
        self.assertIsNone(self.open().lease(0))
        q.db.execute('DROP TRIGGER fail_consume')
        self.assertEqual(self.consume(self.open(),start,end,plan),'pending')

    def test_simultaneous_first_reservation_has_one_owner(self):
        q,_,start,_,_ = self.setup_encounter()
        def operation(n):
            local = _SpawnLedger(self.path)
            try:
                return local.reserve(replace(start,participant=UUID(int=n)))
            except Conflict:
                return False
            finally:
                local.close()
        with ThreadPoolExecutor(max_workers=2) as pool:
            results = list(pool.map(operation,(40,50)))
        self.assertEqual(sorted(results),[False,True])
        self.assertEqual(q.db.execute('SELECT count(*) FROM drop_spawns WHERE battle IS NOT NULL').fetchone(),(1,))

    def test_generic_claim_cannot_enter_managed_drain_or_ack(self):
        ledger,_,start,end,plan = self.setup_encounter()
        ledger.reserve(start)
        with self.assertRaisesRegex(Conflict,'managed staging'):
            ledger.stage(plan)
        generic = _Outbox(self.path)
        self.addCleanup(generic.close)
        self.assertEqual(generic.stage(plan),'pending')
        self.assertIsNone(ledger.lease(0))
        lease = generic.lease(0)
        with self.assertRaisesRegex(Conflict,'no consumed reservation'):
            ledger.acknowledge(lease,Receipt(lease.claim,lease.digest,plan.recipient))
        with self.assertRaisesRegex(Conflict,'orphaned'):
            self.consume(ledger,start,end,plan)
        self.assertIsNone(self.open().lease(1000))

    def test_older_unbound_claim_does_not_starve_reviewed_claim(self):
        ledger,_,start,end,plan = self.setup_encounter()
        ledger.reserve(start)
        generic = _Outbox(self.path)
        self.addCleanup(generic.close)
        generic.stage(replace(plan,claim='f'*64))
        self.assertEqual(self.consume(ledger,start,end,plan),'pending')
        self.assertEqual(self.open().lease(0).claim,plan.claim)

    def withdrawn(self, start, outcome='PLAYER_WITHDREW'):
        return RetainedWildEnd(start.battle,start.participant,start.binding.specimen,
                               start.binding.world,outcome,True,True,True,True)

    def test_surviving_wild_can_be_fought_again_but_original_battle_never_grants(self):
        q,binding,start,end,plan=self.setup_encounter()
        self.assertTrue(q.reserve(start))
        unpaid=self.withdrawn(start)
        self.assertTrue(q.release_unpaid(start,unpaid))
        fresh=self.open()
        self.assertIsNone(fresh.managed_target_snapshot(binding.specimen).battle)
        self.assertIsNone(fresh.lease(10))
        with self.assertRaises(Conflict):
            fresh.reserve(start)
        with self.assertRaises(Conflict):
            self.consume(fresh,start,end,plan)
        again=replace(start,battle=UUID(int=8),participant=UUID(int=9))
        self.assertTrue(fresh.reserve(again))
        self.assertFalse(q.release_unpaid(start,unpaid))
        self.assertEqual(q.managed_target_snapshot(binding.specimen).battle,again.battle)
        victory=replace(end,battle=again.battle,participant=again.participant)
        next_plan=replace(plan,claim=claim_identity(again.battle,binding.specimen),recipient=again.participant)
        self.assertEqual(self.consume(fresh,again,victory,next_plan),'pending')
        self.assertEqual(q.lease(10).claim,next_plan.claim)
        self.assertEqual(q.db.execute('SELECT count(*) FROM claims').fetchone(),(1,))

    def test_unpaid_exit_requires_exact_original_authoritative_terminal_state(self):
        q,binding,start,_,_=self.setup_encounter()
        q.reserve(start)
        unpaid=self.withdrawn(start,'PLAYER_DEFEATED')
        for invalid in (None,replace(unpaid,outcome='CAPTURE'),replace(unpaid,outcome='TIMEOUT'),
                        replace(unpaid,pvw=False),replace(unpaid,native_battle_ended=False),
                        replace(unpaid,original_alive_unowned_base=False),
                        replace(unpaid,original_not_in_battle=False),
                        replace(unpaid,world='other-world'),
                        replace(unpaid,participant=UUID(int=99)),replace(unpaid,original_specimen=UUID(int=99))):
            with self.assertRaises(ValueError):
                q.release_unpaid(start,invalid)
            self.assertEqual(q.managed_target_snapshot(binding.specimen).battle,start.battle)
            self.assertIsNone(q.lease(0))
        self.assertTrue(q.release_unpaid(start,unpaid))

    def test_retired_battle_cannot_reserve_another_specimen_or_clear_a_new_battle(self):
        q,binding,start,_,_=self.setup_encounter()
        q.reserve(start)
        q.release_unpaid(start,self.withdrawn(start))
        other=q.assign(UUID(int=30),binding.world,binding.realm,self.native,base_wild_original=True)
        with self.assertRaises(Conflict):
            q.reserve(replace(start,binding=other))
        with self.assertRaises(Conflict):
            q.release_unpaid(start,self.withdrawn(start,'PLAYER_DEFEATED'))
        self.assertIsNone(q.managed_target_snapshot(other.specimen).battle)

    def test_failure_between_retirement_and_release_rolls_back_both(self):
        q,binding,start,end,plan=self.setup_encounter()
        q.reserve(start)
        q.db.execute("""CREATE TRIGGER fail_release BEFORE UPDATE OF battle ON drop_spawns
                        WHEN NEW.battle IS NULL BEGIN SELECT RAISE(ABORT,'forced unpaid release'); END""")
        with self.assertRaisesRegex(sqlite3.IntegrityError,'forced unpaid release'):
            q.release_unpaid(start,self.withdrawn(start))
        fresh=self.open()
        self.assertEqual(fresh.managed_target_snapshot(binding.specimen).battle,start.battle)
        self.assertEqual(fresh.db.execute('SELECT count(*) FROM retired_unpaid_drop_battles').fetchone(),(0,))
        self.assertEqual(self.consume(fresh,start,end,plan),'pending')
        with self.assertRaises(Conflict):
            q.release_unpaid(start,self.withdrawn(start))

    def test_even_empty_staged_roll_prevents_unpaid_release(self):
        q,binding,start,end,plan=self.setup_encounter()
        q.reserve(start)
        self.assertEqual(self.consume(q,start,end,replace(plan,items=())),'empty')
        with self.assertRaises(Conflict):
            self.open().release_unpaid(start,self.withdrawn(start))
        self.assertTrue(q.managed_target_snapshot(binding.specimen).has_staged_claim)

    def test_concurrent_unpaid_calls_retire_only_once(self):
        q,binding,start,_,_=self.setup_encounter()
        q.reserve(start)
        def operation(_):
            local=_SpawnLedger(self.path)
            try:
                return local.release_unpaid(start,self.withdrawn(start))
            finally:
                local.close()
        with ThreadPoolExecutor(max_workers=2) as pool:
            self.assertEqual(sorted(pool.map(operation,(1,2))),[False,True])
        self.assertIsNone(q.managed_target_snapshot(binding.specimen).battle)
        self.assertIsNone(q.lease(999))

if __name__=='__main__':
    unittest.main()
