"""Private SQLite vault fixtures only; no real inventory, native proof or account."""
import hashlib
import multiprocessing
from pathlib import Path
import sqlite3
from tempfile import TemporaryDirectory
import unittest
from uuid import UUID

from canonical_drop_mailbox import _Mailbox
from canonical_drop_outbox import Conflict, Plan
from canonical_drop_redemption import _Redemptions, NativeCommit, open_owner_vault
from test_canonical_drop_redemption import Witness

WORLD=UUID(int=21)
OWNER=UUID(int=22)
OTHER=UUID(int=23)
A='a'*64
B='b'*64
C='c'*64

def race(path,action,gate,result):
    box=_Redemptions(Path(path),WORLD)
    try:
        gate.wait(10)
        try:
            if action=='deposit':
                outcome=box.vault_deposit((A,),OWNER)
            else:outcome=box.prepare(A,OWNER).intent.key
            result.put((action,'ok',outcome))
        except Conflict as e:result.put((action,'refused',str(e)))
    finally:box.close()

def race_vault_mark(path,digest,gate,result):
    box=_Redemptions(Path(path),WORLD)
    try:
        prepared=box.vault_prepare(A,OWNER)
        class WitnessAfterBothPending:
            def lookup_committed(self,exact):
                gate.wait(10)
                return NativeCommit(exact,digest)
        try:
            paid=box.vault_reconcile(A,OWNER,WitnessAfterBothPending())
            result.put((prepared.intent.key,'ok',paid.save_commit_digest))
        except Conflict as e:result.put((prepared.intent.key,'refused',str(e)))
    finally:box.close()

class VaultTest(unittest.TestCase):
    def setUp(self):
        self.temp=TemporaryDirectory();self.addCleanup(self.temp.cleanup)
        self.path=Path(self.temp.name)/'drop.sqlite'
        self.box=_Redemptions(self.path,WORLD);self.addCleanup(self.box.close)
        self.grant(A,OWNER,(('origins:ore_q1',1),('origins:rare_variant',1)))
        self.grant(B,OWNER,(('origins:ore_q2',1),))
        self.grant(C,OTHER,(('origins:ore_q1',1),))

    def grant(self,claim,owner,items):
        p=Plan(claim,owner,'d'*64,items)
        self.box.insert_once(p,hashlib.sha256(p.payload()).hexdigest())

    def cents(self, table):return self.box.db.execute(f'SELECT count(*) FROM {table}').fetchone()[0]

    def test_closed_factory_and_owner_isolation_batch_atomicity(self):
        absent=self.path.with_name('other.sqlite')
        with self.assertRaises(PermissionError):open_owner_vault(absent,WORLD)
        self.assertFalse(absent.exists())
        for claims in ((),(A,A),([A],),('invalid',)):
            with self.assertRaises(ValueError):self.box.vault_deposit(claims,OWNER)
        with self.assertRaises(PermissionError):self.box.vault_deposit((A,C),OWNER)
        self.assertEqual(self.cents('drop_vault_claims'),0)
        self.assertEqual(self.box.vault_deposit((A,B),OWNER),2)
        self.assertEqual(self.box.vault_deposit((A,B),OWNER),0)
        self.assertEqual(self.box.vault_page(OTHER).claims,())
        self.assertEqual([x.claim for x in self.box.pending(OTHER)],[C])
        self.assertEqual(self.box.pending(OWNER),())
        with self.assertRaises(PermissionError):self.box.vault_prepare(A,OTHER)
        with self.assertRaises(Conflict):_Redemptions(self.path,OTHER)
        self.assertEqual(self.cents('drop_redemptions'),0)
        self.assertEqual(self.cents('drop_receipts'),3)

    def test_exact_item_ids_tiers_and_complete_claim_page(self):
        self.box.vault_deposit((A,B),OWNER)
        page=self.box.vault_page(OWNER,limit=1)
        self.assertEqual(page.next_after,A)
        self.assertEqual(page.available_items,(('origins:ore_q1',1),('origins:rare_variant',1)))
        self.assertEqual(self.box.vault_page(OWNER,after=page.next_after).available_items,(('origins:ore_q2',1),))
        both=self.box.vault_page(OWNER)
        self.assertEqual(both.available_items,(('origins:ore_q1',1),('origins:ore_q2',1),('origins:rare_variant',1)))
        self.assertEqual(self.box.vault_page(OWNER,item_id='origins:ore_q1').claims[0].items,
                         (('origins:ore_q1',1),('origins:rare_variant',1)))
        with self.assertRaises(ValueError):self.box.vault_page(OWNER,item_id='Ore Q1')
        self.assertEqual(self.cents('drop_redemptions'),0)

    def test_full_inventory_pending_restart_and_no_ordinary_bypass(self):
        self.box.vault_deposit((A,B),OWNER)
        for method in (self.box.begin,self.box.prepare):
            with self.assertRaises(Conflict):method(A,OWNER)
        w=Witness(None)
        with self.assertRaises(Conflict):self.box.reconcile(A,OWNER,w)
        self.assertEqual(w.calls,0)
        # Direct stale SQL preparation obeys the same row-level vault fence.
        exact=self.box._expected(A,OWNER)
        with self.assertRaises(sqlite3.IntegrityError):
            self.box.db.execute('INSERT INTO drop_redemptions(claim,intent,owner,entitlement_digest) VALUES(?,?,?,?)',
                                 (A,exact.key,exact.owner.hex,exact.entitlement_digest))
        prepared=self.box.vault_prepare(A,OWNER)
        self.assertEqual(prepared.intent,exact)
        self.assertEqual(len(prepared.items),2)
        self.assertIsNone(self.box.vault_reconcile(A,OWNER,Witness(None))) # no actual committed save, e.g. inventory full
        second=_Redemptions(self.path,WORLD)
        try:
            self.assertEqual(second.vault_prepare(A,OWNER),prepared)
            self.assertEqual(second.vault_page(OWNER).pending_items,prepared.items)
            self.assertEqual(second.vault_page(OWNER).available_items,(('origins:ore_q2',1),))
            with self.assertRaises(Conflict):second.prepare(A,OWNER)
            with self.assertRaises(Conflict):second.vault_deposit((A,),OWNER)
            bad=Witness(NativeCommit(prepared.intent,'wrong marker'))
            with self.assertRaises(Conflict):second.vault_reconcile(A,OWNER,bad)
            self.assertEqual(second.vault_prepare(A,OWNER),prepared)
            # Simulated native witness fixture; no real item or save.
            mark=NativeCommit(prepared.intent,'1'*64)
            second.db.execute("""CREATE TRIGGER deny_vault_ack BEFORE UPDATE ON drop_redemptions
                BEGIN SELECT RAISE(FAIL,'fixture lost ack'); END""")
            with self.assertRaises(sqlite3.IntegrityError):second.vault_reconcile(A,OWNER,Witness(mark))
            second.db.execute('DROP TRIGGER deny_vault_ack')
            self.assertEqual(self.box.vault_reconcile(A,OWNER,Witness(mark)),mark)
            self.assertIsNone(second.vault_prepare(A,OWNER))
            self.assertEqual(second.vault_page(OWNER).pending_items,())
            self.assertEqual(second.vault_page(OWNER).available_items,(('origins:ore_q2',1),))
            self.assertEqual(second.db.execute('SELECT count(*) FROM drop_redemptions').fetchone()[0],1)
            # Receipt history remains; no duplicate active entitlement.
            self.assertEqual(self.cents('drop_entitlements'),4)
        finally:second.close()

    def test_corrupted_vault_state_refuses_before_provider(self):
        self.box.vault_deposit((A,),OWNER)
        prepared=self.box.vault_prepare(A,OWNER)
        self.box.db.execute('UPDATE drop_vault_claims SET entitlement_digest=? WHERE claim=?',('f'*64,A))
        w=Witness(NativeCommit(prepared.intent,'1'*64))
        with self.assertRaises(Conflict):self.box.vault_reconcile(A,OWNER,w)
        with self.assertRaises(Conflict):self.box.vault_page(OWNER)
        self.assertEqual(w.calls,0)

    def test_cross_process_deposit_vs_ordinary_intent_excludes_other(self):
        ctx=multiprocessing.get_context('spawn');gate=ctx.Barrier(2);q=ctx.Queue()
        jobs=[ctx.Process(target=race,args=(str(self.path),mode,gate,q)) for mode in ('deposit','prepare')]
        for p in jobs:p.start()
        try:results=[q.get(timeout=15) for _ in jobs]
        finally:
            for p in jobs:
                p.join(4)
                if p.is_alive():p.terminate();p.join()
            q.close();q.join_thread()
        self.assertEqual([p.exitcode for p in jobs],[0,0])
        self.assertEqual(sum(x[1]=='ok' for x in results),1)
        self.assertEqual(sum(x[1]=='refused' for x in results),1)
        self.assertEqual(self.cents('drop_vault_claims')+self.cents('drop_redemptions'),1)

    def test_conflicting_vault_native_replies_quarantine_same_intent(self):
        self.box.vault_deposit((A,),OWNER)
        ctx=multiprocessing.get_context('spawn');gate=ctx.Barrier(2);q=ctx.Queue()
        jobs=[ctx.Process(target=race_vault_mark,args=(str(self.path),v,gate,q)) for v in ('1'*64,'2'*64)]
        for p in jobs:p.start()
        try:results=[q.get(timeout=15) for _ in jobs]
        finally:
            for p in jobs:
                p.join(4)
                if p.is_alive():p.terminate();p.join()
            q.close();q.join_thread()
        self.assertEqual([p.exitcode for p in jobs],[0,0])
        self.assertEqual(len({x[0] for x in results}),1)
        self.assertEqual(sum(x[1]=='ok' for x in results),1)
        self.assertEqual(sum(x[1]=='refused' for x in results),1)
        self.assertEqual(self.box.vault_page(OWNER).quarantined_items,(('origins:ore_q1',1),('origins:rare_variant',1)))
        with self.assertRaises(Conflict):self.box.vault_prepare(A,OWNER)
        with self.assertRaises(Conflict):self.box.prepare(A,OWNER)
        self.assertEqual(self.cents('drop_redemptions'),1)

    def test_cross_process_deposit_idempotent(self):
        ctx=multiprocessing.get_context('spawn');gate=ctx.Barrier(2);q=ctx.Queue()
        jobs=[ctx.Process(target=race,args=(str(self.path),'deposit',gate,q)) for _ in range(2)]
        for p in jobs:p.start()
        try:results=[q.get(timeout=15) for _ in jobs]
        finally:
            for p in jobs:
                p.join(4)
                if p.is_alive():p.terminate();p.join()
            q.close();q.join_thread()
        self.assertEqual([p.exitcode for p in jobs],[0,0])
        self.assertEqual(sorted(x[2] for x in results),[0,1])
        self.assertEqual(self.cents('drop_vault_claims'),1)
        self.assertEqual(self.cents('drop_redemptions'),0)

if __name__=='__main__':unittest.main()
