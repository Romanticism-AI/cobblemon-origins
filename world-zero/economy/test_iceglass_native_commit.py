from dataclasses import replace
from hashlib import sha256
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

import iceglass_commercial_miner as m
import iceglass_native_commit as c
import iceglass_slot_plan as s
from test_iceglass_commercial_miner import Host,uid

class NativeDouble(Host):
    """Only a fake host; no native playerdata, client or server is started."""
    def __init__(self,*args):
        super().__init__(*args)
        self.slots=s.InventorySlots(self.p.player,self.p.session,self.p.world,0,0,(None,)*41)
        self.saved=None;self.calls=0;self.authorized=True;self.failure=None
    def native_slots(self,owner):return self.slots
    def native_commit_authorized(self,plan):return self.authorized
    def commit_once_on_server_thread(self,plan):
        self.calls+=1
        if self.failure=='before':raise RuntimeError('died before native write')
        self.slots=plan.after
        self.saved=c.SavedCommit(plan.order,plan.before_sha256,plan.after_sha256,plan.after,
                                sha256(b'test fake native save file').hexdigest(),True,True)
        if self.failure=='after':raise RuntimeError('died after native write')
    def saved_commit(self,order):return self.saved

class Commit(unittest.TestCase):
    def setUp(self):
        self.tmp=TemporaryDirectory();self.h=NativeDouble(uid(),uid(),uid())
        self.path=Path(self.tmp.name)/'ledger'
        self.j=m.Journal(self.path,self.h.p.world,create=True)
        self.o=self.j.issue(self.h,self.h.p.player,uid(),0)
    def tearDown(self):
        self.j.close();self.tmp.cleanup()
    def reopen(self):
        self.j.close();self.j=m.Journal(self.path,self.h.p.world)
    def test_durable_prepare_then_exact_native_save_once(self):
        p=c.prepare(self.j,self.h,self.o.owner);self.reopen()
        self.assertEqual(c.prepare(self.j,self.h,self.o.owner),p)
        self.assertEqual(self.h.calls,0)
        self.assertEqual(c.invoke(self.j,self.h,self.o.owner),self.o)
        self.assertEqual(self.h.calls,1)
        self.assertIsNone(self.j.pending(self.o.owner))
    def test_crash_before_native_write_permanently_blocks_auto_retry(self):
        self.h.failure='before'
        with self.assertRaises(RuntimeError):c.invoke(self.j,self.h,self.o.owner)
        self.reopen();self.h.failure=None
        with self.assertRaises(m.Refused):c.invoke(self.j,self.h,self.o.owner)
        self.assertEqual(self.h.calls,1)
        self.assertEqual(self.j.pending(self.o.owner),self.o)
    def test_post_write_crash_recovers_same_save_without_duplicate(self):
        self.h.failure='after'
        with self.assertRaises(RuntimeError):c.invoke(self.j,self.h,self.o.owner)
        self.reopen();self.h.failure=None
        self.assertEqual(c.invoke(self.j,self.h,self.o.owner),self.o)
        self.assertEqual(self.h.calls,1)
    def test_wrong_slot_unrelated_change_and_ambiguous_receipt_refuse(self):
        self.h.failure='after'
        with self.assertRaises(RuntimeError):c.invoke(self.j,self.h,self.o.owner)
        true=self.h.saved
        unrelated=s.Cell(sha256(b'unrelated').hexdigest(),1)
        changed=replace(true.after,cells=true.after.cells[:40]+(unrelated,))
        for p in (replace(true,after=changed),replace(true,native_same_file_receipt=False),
                  replace(true,durable_readback=False),replace(true,after_sha256='0'*64),
                  replace(true,order=replace(self.o,nonce=uid()))):
            self.h.saved=p
            with self.assertRaises(m.Refused):c.recover(self.j,self.h,self.o.owner)
        self.h.saved=true
        self.assertEqual(c.recover(self.j,self.h,self.o.owner),self.o)
    def test_native_authority_and_unchanged_head_required_before_start(self):
        self.h.authorized=False
        with self.assertRaises(m.Refused):c.prepare(self.j,self.h,self.o.owner)
        self.h.authorized=True
        c.prepare(self.j,self.h,self.o.owner)
        self.h.slots=replace(self.h.slots,revision=1)
        with self.assertRaisesRegex(m.Refused,'head'):c.invoke(self.j,self.h,self.o.owner)
        self.assertEqual(self.h.calls,0)

if __name__=='__main__':unittest.main()
