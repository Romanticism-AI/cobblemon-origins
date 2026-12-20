from concurrent.futures import ThreadPoolExecutor
from dataclasses import replace
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch
from uuid import UUID

from canonical_drop_delivery import Result
from canonical_drop_evidence_gate import End, Start
from canonical_drop_mailbox import _Mailbox
from canonical_drop_outbox import Conflict, Plan, _Outbox
from canonical_drop_redemption import NativeCommit, _Redemptions
from canonical_drop_pipeline import _drain_one, _Policy, _stage_bound_result, open_pipeline
from canonical_drop_spawn_ledger import _SpawnLedger
from canonical_drop_tables import Drop, Species, _roll, _claim_input


class PipelineTest(unittest.TestCase):
    # End-to-end local storage, using synthetic battle inputs and non-production item IDs.
    table = Species('F028','cobblemon:swinub',('Articuno',),'agent_reviewed',
                    (Drop('Test Common','common_shared',75,1),Drop('Test Rare','rare_signature',5,1)))
    policy = _Policy(table,'a'*64,(('Test Common','origins:test_common'),('Test Rare','origins:test_rare')))

    def setUp(self):
        tmp = TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.ledger_path = Path(tmp.name)/'ledger.sqlite'
        self.mailbox_path = Path(tmp.name)/'mailbox.sqlite'

    def store(self):
        q,m = _SpawnLedger(self.ledger_path),_Mailbox(self.mailbox_path)
        self.addCleanup(q.close)
        self.addCleanup(m.close)
        return q,m

    def context(self):
        q,m = self.store()
        bind = q.assign(UUID(int=101),'test-world','Articuno',self.table,base_wild_original=True)
        s = Start(UUID(int=102),UUID(int=103),bind,True)
        e = End(s.battle,s.participant,bind.specimen,1,1,'VICTORY',True,True,True,True)
        q.reserve(s)
        return q,m,s,e

    def salt(self,s,*,empty=False):
        ident = _claim_input(s.battle,s.binding.specimen)
        for n in range(1024):
            key = n.to_bytes(32,'big')
            hits = [_roll(key,ident,d.category) < d.chance_percent for d in self.table.drops]
            if (not any(hits) if empty else all(hits)):
                return key
        self.fail('test could not find deterministic outcome')

    def test_public_factory_does_not_write(self):
        with self.assertRaises(PermissionError):
            open_pipeline(self.ledger_path,self.mailbox_path)
        self.assertFalse(self.ledger_path.exists())
        self.assertFalse(self.mailbox_path.exists())

    def test_full_result_resume_after_lost_ack_never_duplicates_mail(self):
        ledger,mail,start,end = self.context()
        salt = self.salt(start)
        args = (start,end,self.policy,salt)
        self.assertEqual(_stage_bound_result(ledger,*args,won_in_current_instance=True),'pending')
        with patch.object(ledger,'acknowledge',side_effect=OSError('durable receipt lost en route')):
            with self.assertRaises(OSError):
                _drain_one(ledger,mail,0,ttl=2)
        resumed,mail_reopened = self.store()
        self.assertIs(_drain_one(resumed,mail_reopened,2),Result.RECOVERED)
        self.assertEqual(_stage_bound_result(resumed,*args,won_in_current_instance=True),'done')
        self.assertIs(_drain_one(resumed,mail_reopened,4),Result.IDLE)
        self.assertEqual(mail_reopened.db.execute('SELECT count(*) FROM drop_receipts').fetchone(),(1,))
        self.assertEqual(mail_reopened.db.execute('SELECT count(*) FROM drop_entitlements').fetchone(),(2,))

    def test_managed_reward_to_exact_preparation_after_mailbox_restart(self):
        ledger,mail,start,end = self.context()
        self.assertEqual(_stage_bound_result(ledger,start,end,self.policy,self.salt(start),
                                             won_in_current_instance=True),'pending')
        self.assertIs(_drain_one(ledger,mail,0),Result.INSERTED_OR_ALREADY_PRESENT)
        world=UUID(int=9991)
        first=_Redemptions(self.mailbox_path,world)
        try:
            claim=first.pending(start.participant)[0].claim
            delivery=first.prepare(claim,start.participant)
            self.assertEqual(delivery.items,(('origins:test_common',1),('origins:test_rare',1)))
            self.assertEqual(first.lookup(claim).digest,delivery.intent.entitlement_digest)
        finally:
            first.close()
        second=_Redemptions(self.mailbox_path,world)
        try:
            self.assertEqual(second.prepare(claim,start.participant),delivery)
            self.assertEqual(second.pending(UUID(int=9992)),())
            class SyntheticReadback:
                def lookup_committed(self,intent):
                    return NativeCommit(intent,'7'*64)
            second.reconcile(claim,start.participant,SyntheticReadback())
            self.assertIsNone(second.prepare(claim,start.participant))
            self.assertEqual(second.pending(start.participant),())
            self.assertEqual(second.db.execute('SELECT count(*) FROM drop_entitlements').fetchone(),(2,))
        finally:
            second.close()

    def test_deferred_encounter_cannot_block_other_earners_across_restart(self):
        ledger,mail,first,end = self.context()
        binding = ledger.assign(UUID(int=201),'test-world','Articuno',self.table,base_wild_original=True)
        second = Start(UUID(int=202),UUID(int=203),binding,True)
        second_end = replace(end,battle=second.battle,participant=second.participant,original_specimen=binding.specimen)
        ledger.reserve(second)
        first_args, second_args = [(start,finish,self.policy,self.salt(start)) for start,finish in
                                   ((first,end),(second,second_end))]
        for args in (first_args,second_args):
            self.assertEqual(_stage_bound_result(ledger,*args,won_in_current_instance=True),'pending')
        with patch.object(mail,'insert_once',return_value=None):
            self.assertIs(_drain_one(ledger,mail,0,ttl=2),Result.DEFERRED)
        # Use intervals longer than the lease; the old FIFO would retry first forever.
        restarted, fresh_mail = self.store()
        self.assertIs(_drain_one(restarted,fresh_mail,10,ttl=2),Result.INSERTED_OR_ALREADY_PRESENT)
        self.assertEqual(fresh_mail.db.execute('SELECT recipient FROM drop_receipts').fetchall(),
                         [(second.participant.hex,)])
        self.assertEqual(_stage_bound_result(restarted,*first_args,won_in_current_instance=True),'pending')
        self.assertEqual(_stage_bound_result(restarted,*second_args,won_in_current_instance=True),'done')
        self.assertIs(_drain_one(restarted,fresh_mail,20,ttl=2),Result.INSERTED_OR_ALREADY_PRESENT)
        self.assertIs(_drain_one(restarted,fresh_mail,30,ttl=2),Result.IDLE)
        self.assertEqual(fresh_mail.db.execute('SELECT count(*) FROM drop_entitlements').fetchone(),(4,))

    def test_empty_roll_is_consumed_cannot_restart_into_reward(self):
        ledger,mail,start,end = self.context()
        empty = self.salt(start,empty=True)
        self.assertEqual(_stage_bound_result(ledger,start,end,self.policy,empty,won_in_current_instance=True),'empty')
        fresh,fresh_mail = self.store()
        self.assertIs(_drain_one(fresh,fresh_mail,5),Result.IDLE)
        with self.assertRaises(Conflict):
            _stage_bound_result(fresh,start,end,self.policy,self.salt(start),won_in_current_instance=True)
        self.assertEqual(fresh_mail.db.execute('SELECT count(*) FROM drop_receipts').fetchone(),(0,))

    def test_two_matching_durable_consumers_stage_once(self):
        ledger,mail,start,end = self.context()
        salt = self.salt(start)
        def operation(_):
            fresh = _SpawnLedger(self.ledger_path)
            try:
                return _stage_bound_result(fresh,start,end,self.policy,salt,won_in_current_instance=True)
            finally:
                fresh.close()
        with ThreadPoolExecutor(max_workers=2) as pool:
            self.assertEqual(list(pool.map(operation,range(2))),['pending','pending'])
        self.assertEqual(ledger.db.execute('SELECT count(*) FROM claims').fetchone(),(1,))
        self.assertIs(_drain_one(ledger,mail,0),Result.INSERTED_OR_ALREADY_PRESENT)

    def test_bad_native_shape_or_mapping_never_stages(self):
        ledger,mail,start,end = self.context()
        salt = self.salt(start)
        wrong = replace(self.policy,items=(('Test Common','origins:test_common'),))
        for e,policy in ((replace(end,result='CAPTURE'),self.policy),(end,wrong)):
            with self.assertRaises(ValueError):
                _stage_bound_result(ledger,start,e,policy,salt,won_in_current_instance=True)
        self.assertIs(_drain_one(ledger,mail,10),Result.IDLE)
        self.assertEqual(ledger.db.execute('SELECT count(*) FROM claims').fetchone(),(0,))


    def test_runtime_drain_refuses_generic_outbox_and_filters_unbound_rows(self):
        ledger,mail,start,_ = self.context()
        generic = _Outbox(self.ledger_path)
        self.addCleanup(generic.close)
        generic.stage(Plan('a'*64,start.participant,'b'*64,(('origins:test_resource',1),)))
        with self.assertRaisesRegex(TypeError,'encounter ledger'):
            _drain_one(generic,mail,0)
        self.assertIs(_drain_one(ledger,mail,0),Result.IDLE)
        self.assertEqual(mail.db.execute('SELECT count(*) FROM drop_receipts').fetchone(),(0,))


if __name__=='__main__':
    unittest.main()
