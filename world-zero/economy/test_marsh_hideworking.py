from dataclasses import replace
import os
import sqlite3
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch
from uuid import UUID

import marsh_hideworking as m
from canonical_drop_evidence_gate import End, Start
from canonical_drop_pipeline import _drain_one, _stage_bound_result
from canonical_drop_redemption import NativeCommit
from canonical_drop_spawn_ledger import _SpawnLedger
from canonical_drop_tables import Victory,_plan


class Host:
    snapshot=None
    receipt=None
    def live_inventory(self,owner,claim):
        return self.snapshot
    def lookup_paid_craft(self,quote):
        return self.receipt


class TestHidework(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        paths=[os.environ.get(k) for k in ('ORIGINS_STAGE_II_CATALOG','ORIGINS_CURRENT_RUNTIME_ZIP')]
        if paths==[None,None]:
            raise unittest.SkipTest('exact Stage II and sealed current-runtime fixture required')
        cls.catalog,cls.runtime=(Path(p).read_bytes() for p in paths)
        cls.workshop=(m.WORLD/'profession_chains.json').read_bytes()
        cls.registry=m.Registry(cls.catalog,cls.runtime)
        cls.policy=cls.registry.policy(m.SPECIES)

    def setUp(self):
        tmp=TemporaryDirectory();self.addCleanup(tmp.cleanup)
        self.sp=_SpawnLedger(Path(tmp.name)/'spawn.sqlite');self.addCleanup(self.sp.close)
        self.path=Path(tmp.name)/'mailbox.sqlite'
        self.world=UUID(int=11);self.owner=UUID(int=12);self.host=Host()
        self.box=self.reopen()
        self.native_keys=bytes((7,))*32

    def reopen(self,pace=m.LEGACY):
        box=m._Hidework(self.path,self.world,self.sp,self.host,self.catalog,self.runtime,self.workshop,pace=pace)
        self.addCleanup(box.close)
        return box

    def victory(self,n,*,drop=True,redeemed=True,foreign=False,wrong_policy=False):
        owner=self.owner if not foreign else UUID(int=51)
        # Synthetic observation only. Choose stable known coverage for a common-hit
        # or miss by advancing synthetic specimen IDs; no learned or production seed.
        policy=self.policy
        species=policy.profile
        for step in range(100):
            i=n*1000+step
            battle,specimen=UUID(int=10000+i),UUID(int=20000+i)
            claim,rolled=_plan(Victory(battle,specimen,owner,m.SPECIES,m.REALM,m.FAMILY,
                'native_victory',True,1,True),species,self.native_keys)
            if bool([r for r in rolled if r.name=='Marsh Hide'])==drop and rolled:
                break
        else:
            raise AssertionError('synthetic coverage')
        b=self.sp.assign(specimen,self.world.hex,m.REALM,species,base_wild_original=True)
        s=Start(battle,owner,b,True)
        e=End(battle,owner,b.specimen,1,1,'VICTORY',True,True,True,True)
        self.sp.reserve(s)
        if wrong_policy:
            policy=replace(policy,source_digest='a'*64)
        _stage_bound_result(self.sp,s,e,policy,self.native_keys,won_in_current_instance=True)
        _drain_one(self.sp,self.box,n)
        if redeemed:
            class Readback:
                def lookup_committed(self,_intent):
                    return NativeCommit(_intent,f'{n+1:064x}')
            self.box.prepare(claim,owner)
            self.box.reconcile(claim,owner,Readback())
        return claim

    def view(self,claim,*,count=3,reserve=False):
        slots=(m.Cell(m.HIDE,0,1,claim),m.Cell(m.FIBER,1,count),
               m.Cell(m.WRAP,1,1) if reserve else None,*([None]*33))
        a=m.Snapshot(self.owner,self.world,UUID(int=13),8,True,True,True,slots)
        self.host.snapshot=a
        return a

    @staticmethod
    def settlement(q,save=900):
        return m.NativePaid(q,f'{save:064x}',q.revision+1,(q.hide_slot,1),(q.fiber_slot,1),(q.output_slot,q.output,1))

    def test_full_exact_managed_pipeline_then_paid_wrap_and_global_xp(self):
        a=self.victory(1);self.view(a)
        q=self.box.prepare_hidework(self.owner,UUID(int=141),a,0,1)
        self.assertEqual(q.fiber_after,2)
        self.assertEqual(q.output_slot,2)
        self.assertIn('custom_model_data=423241',q.output)
        self.assertEqual(self.box.progress(self.owner),(0,1,0))
        self.assertIsNone(self.box.settle(q))
        fresh=self.reopen()
        with self.assertRaisesRegex(m.Conflict,'unresolved'):
            b=self.victory(2);self.view(b)
            fresh.prepare_hidework(self.owner,UUID(int=142),b,0,1)
        self.host.receipt=self.settlement(q)
        self.assertEqual(fresh.settle(q),16)
        self.assertEqual(self.box.progress(self.owner),(16,2,1))
        self.assertIsNone(self.box.settle(q))
        with self.assertRaises(m.Conflict):
            self.view(a);self.box.prepare_hidework(self.owner,UUID(int=144),a,0,1)
        self.view(b,count=1,reserve=True)
        q2=fresh.prepare_hidework(self.owner,UUID(int=142),b,0,1)
        self.host.receipt=self.settlement(q2,901)
        self.assertEqual(self.box.settle(q2),8)
        self.assertEqual(self.box.progress(self.owner),(24,2,2))

    def test_unpaid_wrong_world_wrong_table_rare_only_or_foreign_claim_no_prepare(self):
        for n,kwargs in enumerate(({'redeemed':False},{'drop':False},{'foreign':True},{'wrong_policy':True}),3):
            claim=self.victory(n,**kwargs);self.view(claim)
            with self.subTest(kwargs=kwargs),self.assertRaises(m.Conflict if not kwargs.get('foreign') else PermissionError):
                self.box.prepare_hidework(self.owner,UUID(int=148),claim,0,1)
        valid=self.victory(9);self.view(valid)
        self.sp.db.execute('UPDATE drop_spawns SET world=? WHERE staged_claim=?',(UUID(int=19).hex,valid))
        with self.assertRaisesRegex(m.Conflict,'world/owner'):
            self.box.prepare_hidework(self.owner,UUID(int=149),valid,0,1)
        self.assertEqual(self.box.db.execute('SELECT COUNT(*) FROM marsh_hide_orders').fetchone(),(0,))

    def test_repair_reserve_slot_and_identity_failures_leave_no_intent(self):
        claim=self.victory(1)
        valid=self.view(claim)
        base=valid.slots
        checks=(replace(valid,issued_live_zapdos=False),replace(valid,at_exact_artisan_court=False),
          replace(valid,holds_issued_shears=False),replace(valid,world=UUID(int=14)),
          replace(valid,slots=(m.Cell(m.HIDE,0,1),*base[1:])),
          replace(valid,slots=(*base[:2],base[0],*base[3:])),
          replace(valid,slots=(base[0],m.Cell(m.FIBER,1,2),*base[2:])),
          replace(valid,slots=(base[0],m.Cell(m.FIBER,2,3),*base[2:])),
          replace(valid,slots=(*base[:2],*([m.Cell('opaque/barrier',0,64)]*34))))
        for bad in checks:
            self.host.snapshot=bad
            with self.subTest(bad=bad),self.assertRaises(m.Conflict):
                self.box.prepare_hidework(self.owner,UUID(int=140),claim,0,1)
        self.assertEqual(self.box.progress(self.owner),(0,1,0))
        self.assertEqual(self.box.db.execute('SELECT COUNT(*) FROM marsh_hide_orders').fetchone(),(0,))

    def test_output_partial_payment_wrong_generation_and_reused_commit_fail_closed(self):
        a=self.victory(1);self.view(a)
        q=self.box.prepare_hidework(self.owner,UUID(int=151),a,0,1)
        real=self.settlement(q)
        for bad in (replace(real,removed_hide=(0,0)),replace(real,removed_fiber=(1,0)),replace(real,removed_hide=(0,True)),
                    replace(real,placed=(q.output_slot,q.output,2)),replace(real,quote=replace(q,session='a'*32)),
                    replace(real,save_revision=q.revision+2),replace(real,craft_save_digest=q.delivery_generation)):
            self.host.receipt=bad
            with self.assertRaisesRegex(m.Conflict,'durable exact'):
                self.box.settle(q)
        self.assertEqual(self.box.progress(self.owner),(0,1,0))
        self.host.receipt=real;self.assertEqual(self.box.settle(q),16)
        b=self.victory(2);self.view(b)
        two=self.box.prepare_hidework(self.owner,UUID(int=152),b,0,1)
        self.host.receipt=self.settlement(two)
        with self.assertRaisesRegex(m.Conflict,'commit replay'):
            self.box.settle(two)
        self.assertEqual(self.box.progress(self.owner),(16,2,1))

    def test_native_cursor_change_and_failed_commit_never_grant_xp(self):
        a=self.victory(1)
        first=self.view(a)
        with patch.object(self.host,'live_inventory',side_effect=[first,replace(first,inventory_revision=9)]):
            with self.assertRaisesRegex(m.Conflict,'changed during'):
                self.box.prepare_hidework(self.owner,UUID(int=159),a,0,1)
        q=self.box.prepare_hidework(self.owner,UUID(int=159),a,0,1)
        self.host.receipt=self.settlement(q)
        self.box.db.execute("""CREATE TRIGGER fail_marsh_settle BEFORE UPDATE ON marsh_hide_orders
                                BEGIN SELECT RAISE(ABORT,'synthetic store failure'); END""")
        with self.assertRaises(sqlite3.IntegrityError):
            self.box.settle(q)
        self.assertEqual(self.box.progress(self.owner),(0,1,0))
        self.assertEqual(self.box.db.execute('SELECT native_commit FROM marsh_hide_orders').fetchone(),(None,))
        self.box.db.execute('DROP TRIGGER fail_marsh_settle')
        self.assertEqual(self.reopen().settle(q),16)
        self.assertEqual(self.box.progress(self.owner),(16,2,1))

    def test_explicit_new_lane_changes_only_verified_earnings_and_is_retained(self):
        self.path=self.path.with_name('dry-alpha-pace.sqlite')
        self.box=self.reopen('local_alpha_low_cadence_v2')
        first=self.victory(1)
        self.view(first)
        a=self.box.prepare_hidework(self.owner,UUID(int=201),first,0,1)
        self.assertIsNone(self.box.settle(a))
        self.assertEqual(self.box.progress(self.owner),(0,1,0))
        self.host.receipt=self.settlement(a)
        self.assertEqual(self.box.settle(a),32)
        self.assertEqual(self.box.progress(self.owner),(32,2,1))
        with self.assertRaisesRegex(m.Conflict,'identity differs'):
            self.reopen()
        after=self.reopen('local_alpha_low_cadence_v2')
        second=self.victory(2)
        self.view(second)
        b=after.prepare_hidework(self.owner,UUID(int=202),second,0,1)
        self.host.receipt=replace(self.settlement(b,901),removed_fiber=(1,0))
        with self.assertRaisesRegex(m.Conflict,'durable exact'):
            after.settle(b)
        self.assertEqual(after.progress(self.owner),(32,2,1))
        self.host.receipt=self.settlement(b,901)
        self.assertEqual(after.settle(b),64)
        self.assertEqual(after.progress(self.owner),(96,4,2))

    def test_old_pending_history_never_backfilled_or_moved_to_faster_lane(self):
        a=self.victory(1)
        self.view(a)
        q=self.box.prepare_hidework(self.owner,UUID(int=207),a,0,1)
        # Simulate a real pre-pacing v1 database: only the old pending record is present.
        self.box.db.execute('DROP TABLE marsh_skinning_rate')
        with self.assertRaisesRegex(m.Conflict,'existing v1 Hideworking'):
            self.reopen('local_alpha_low_cadence_v2')
        old=self.reopen()
        self.host.receipt=self.settlement(q)
        self.assertEqual(old.settle(q),16)
        self.assertEqual(old.progress(self.owner),(16,2,1))

    def test_open_is_off_and_no_rare_or_skinning_mint(self):
        with self.assertRaises(PermissionError):m.open_marsh_hideworking(self.path)
        self.assertEqual(m.compile_rule(self.catalog,self.runtime,self.workshop).output.split('[',1)[0],'minecraft:paper')
        with self.assertRaises(m.Conflict):m.compile_rule(self.catalog,self.runtime,self.workshop+b' ')


if __name__=='__main__':
    unittest.main()
