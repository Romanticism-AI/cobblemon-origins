"""Synthetic signed native-debit fixtures, real same-mailbox SQLite storage only."""
from dataclasses import replace
from hashlib import sha256
import hmac
import multiprocessing
import os
from pathlib import Path
import sqlite3
from tempfile import TemporaryDirectory
import unittest
from uuid import UUID

from canonical_drop_outbox import Conflict
from canonical_drop_redemption import NativeCommit
from canonical_drop_physical_deposit import (_PhysicalDeposits,_Index,_read_receipt,_rebuild_existing_index_for_offline_test,
    open_physical_drop_deposits,Scope,DOMAIN,INDEX,_policy,_claim)
from test_canonical_drop_redemption import Witness

KEY=bytes(range(32))
WORLD=UUID(int=21);OWNER=UUID(int=22);SESSION=UUID(int=23);REQUEST=UUID(int=24)
ITEM='origins:drop_shared_marsh_hide'

def fixture(scope,after='b'*64):
    row=(DOMAIN,str(scope.world),str(scope.owner),str(scope.session),str(scope.request),scope.item,
         scope.slot,scope.old_count,scope.old_count-1,scope.fingerprint,scope.before_generation,
         scope.before_digest,scope.before_generation+1,after)
    body='\t'.join(map(str,row)).encode()
    return body+b'\t'+hmac.digest(KEY,body,'sha256').hex().encode()+b'\n'

def concurrent(path,index,scope,mode,gate,out):
    d=_PhysicalDeposits(Path(path),WORLD,index)
    try:
        gate.wait(8)
        if mode=='dispatch':result=d.dispatch_debit_once(scope)
        else:result=d.reconcile_debit(fixture(scope),KEY)
        out.put(result)
    finally:d.close()

class ClosedFactory(unittest.TestCase):
    def test_closed(self):
        with TemporaryDirectory() as d:
            p=Path(d)/'closed.sqlite'
            with self.assertRaises(PermissionError):open_physical_drop_deposits(p,WORLD,b'')
            self.assertFalse(p.exists())
            with self.assertRaises(ValueError):_PhysicalDeposits(p,WORLD,b'{}')
            self.assertFalse(p.exists())

@unittest.skipUnless(os.environ.get('ORIGINS_CANONICAL_CATALOG'),'exact Stage II bytes required')
class PhysicalDepositTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.index=_rebuild_existing_index_for_offline_test(Path(os.environ['ORIGINS_CANONICAL_CATALOG']).read_bytes())
    def setUp(self):
        self.temp=TemporaryDirectory();self.addCleanup(self.temp.cleanup)
        self.path=Path(self.temp.name)/'vault.sqlite'
        self.db=_PhysicalDeposits(self.path,WORLD,self.index);self.addCleanup(self.db.close)
        self.scope=Scope(WORLD,OWNER,SESSION,REQUEST,ITEM,5,64,_Index(self.index).fingerprint(ITEM),100,'a'*64)
    def count(self,table):return self.db.db.execute(f'SELECT count(*) FROM {table}').fetchone()[0]

    def test_exact_java_signed_fixture_and_deposit_policy(self):
        self.assertEqual(sha256(self.index).hexdigest(),INDEX)
        raw=fixture(self.scope)
        self.assertEqual(sha256(raw).hexdigest(),'ad148b1cfb1df9b2477f22795de52907b7a169fc46b794c87e8f99c382127238')
        self.assertEqual(_policy(ITEM),'98cc9b3f7b0642b8d33de9d22ee970642e0d5603b0b123107c50400e2103c6bc')
        if native:=os.getenv('ORIGINS_NATIVE_DEPOSIT_FIXTURE'):
            self.assertEqual(Path(native).read_bytes(),raw)
        self.assertEqual(_read_receipt(raw,KEY,self.db.index).scope,self.scope)
        self.assertEqual(self.db.begin_deposit(self.scope),'P')
        with self.assertRaises(Conflict):self.db.reconcile_debit(raw,KEY)
        self.assertEqual(self.count('drop_receipts'),0)
        self.assertTrue(self.db.dispatch_debit_once(self.scope))
        self.assertFalse(self.db.dispatch_debit_once(self.scope))
        claim=self.db.reconcile_debit(raw,KEY)
        self.assertEqual(claim,_claim(self.scope))
        self.assertEqual(self.db.vault_page(OWNER).available_items,((ITEM,1),))
        self.assertEqual(self.db.reconcile_debit(raw,KEY),claim)
        self.assertEqual(self.count('drop_receipts'),1)

    def test_only_undispatched_intent_can_cancel_and_nonce_stays_spent(self):
        s=self.scope;self.db.begin_deposit(s)
        self.assertTrue(self.db.cancel_prepared_deposit(s))
        self.assertFalse(self.db.cancel_prepared_deposit(s))
        self.assertEqual(self.db.begin_deposit(s),'X')
        self.assertFalse(self.db.dispatch_debit_once(s))
        with self.assertRaises(Conflict):self.db.reconcile_debit(fixture(s),KEY)
        fresh=replace(s,request=UUID(int=44))
        self.assertEqual(self.db.begin_deposit(fresh),'P')
        self.assertTrue(self.db.dispatch_debit_once(fresh))
        with self.assertRaises(Conflict):self.db.cancel_prepared_deposit(fresh)
        self.assertEqual(self.count('drop_receipts'),0)

    def test_ambiguous_debit_stays_locked_across_restart_and_ack_failure(self):
        s=self.scope;self.db.begin_deposit(s);self.db.dispatch_debit_once(s)
        other=_PhysicalDeposits(self.path,WORLD,self.index)
        try:
            self.assertEqual(other.begin_deposit(s),'D')
            self.assertFalse(other.dispatch_debit_once(s))
            self.assertEqual(other.vault_page(OWNER).claims,())
            with self.assertRaises(Conflict):other.begin_deposit(replace(s,request=UUID(int=33),before_generation=101,before_digest='c'*64))
            other.db.execute("""CREATE TRIGGER fail_deposit_ack BEFORE UPDATE ON drop_physical_deposits
              WHEN NEW.state='S' BEGIN SELECT RAISE(FAIL,'fixture lost commit'); END""")
            with self.assertRaises(Conflict):other.reconcile_debit(fixture(s),KEY)
            self.assertEqual(self.count('drop_receipts'),0)
            self.assertEqual(self.count('drop_entitlements'),0)
            self.assertEqual(self.count('drop_vault_claims'),0)
            other.db.execute('DROP TRIGGER fail_deposit_ack')
            claim=self.db.reconcile_debit(fixture(s),KEY)
            self.assertEqual(other.reconcile_debit(fixture(s),KEY),claim)
        finally:other.close()

    def test_full_inventory_withdraw_after_deposit_no_second_claim(self):
        s=self.scope;self.db.begin_deposit(s);self.db.dispatch_debit_once(s)
        claim=self.db.reconcile_debit(fixture(s),KEY)
        p=self.db.vault_prepare(claim,OWNER)
        self.assertEqual(p.items,((ITEM,1),))
        self.assertIsNone(self.db.vault_reconcile(claim,OWNER,Witness(None)))
        self.assertEqual(self.db.vault_prepare(claim,OWNER),p)
        self.assertEqual(self.db.reconcile_debit(fixture(s),KEY),claim)
        self.assertEqual(self.db.vault_page(OWNER).pending_items,((ITEM,1),))
        mark=NativeCommit(p.intent,'f'*64)
        self.assertEqual(self.db.vault_reconcile(claim,OWNER,Witness(mark)),mark)
        self.assertEqual(self.db.reconcile_debit(fixture(s),KEY),claim)
        self.assertIsNone(self.db.vault_prepare(claim,OWNER))
        self.assertEqual(self.db.vault_page(OWNER).claims,())
        self.assertEqual(self.count('drop_receipts'),1)
        self.assertEqual(self.count('drop_entitlements'),1)

    def test_wrong_slot_generation_fingerprint_and_key_refuse(self):
        s=self.scope;self.db.begin_deposit(s);self.db.dispatch_debit_once(s)
        raw=fixture(s)
        with self.assertRaises(ValueError):self.db.reconcile_debit(raw,b'x'*32)
        with self.assertRaises(ValueError):self.db.reconcile_debit(fixture(replace(s,fingerprint='f'*64)),KEY)
        with self.assertRaises(ValueError):self.db.reconcile_debit(fixture(s,after=s.before_digest),KEY)
        for altered in (replace(s,slot=4),replace(s,session=UUID(int=27)),replace(s,before_generation=99),replace(s,old_count=63)):
            with self.assertRaises(Conflict):self.db.reconcile_debit(fixture(altered),KEY)
        with self.assertRaises(ValueError):self.db.begin_deposit(replace(s,item='origins:drop_f002_draft'))
        self.assertEqual(self.count('drop_receipts'),0)
        self.db.reconcile_debit(raw,KEY)
        with self.assertRaises(Conflict):self.db.reconcile_debit(fixture(s,after='c'*64),KEY)
        with self.assertRaises(Conflict):self.db.begin_deposit(replace(s,request=UUID(int=33),before_digest='c'*64))
        self.assertEqual(self.count('drop_receipts'),1)

    def parallel(self,mode):
        ctx=multiprocessing.get_context('spawn');gate=ctx.Barrier(2);out=ctx.Queue()
        jobs=[ctx.Process(target=concurrent,args=(str(self.path),self.index,self.scope,mode,gate,out)) for _ in range(2)]
        for j in jobs:j.start()
        try:results=[out.get(timeout=15) for _ in jobs]
        finally:
            for j in jobs:
                j.join(4)
                if j.is_alive():j.terminate();j.join()
            out.close();out.join_thread()
        self.assertEqual([j.exitcode for j in jobs],[0,0])
        return results
    def test_two_processes_cannot_dispatch_or_credit_twice(self):
        self.db.begin_deposit(self.scope)
        self.assertEqual(sorted(self.parallel('dispatch')),[False,True])
        self.assertEqual(self.parallel('reconcile'),[_claim(self.scope)]*2)
        self.assertEqual(self.count('drop_receipts'),1)
        self.assertEqual(self.count('drop_vault_claims'),1)

if __name__=='__main__':unittest.main()
