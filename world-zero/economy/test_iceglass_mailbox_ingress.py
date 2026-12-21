from dataclasses import replace
from pathlib import Path
import tempfile
import unittest
from uuid import uuid4

from test_iceglass_commercial_miner import Host, uid
import iceglass_commercial_miner as m
import iceglass_mailbox_ingress as b

def feet(where):return (where[0]+.5,float(where[1]),where[2]+.5)

class IngressHost(Host):
    def mailbox(self):return self.req
    def independent_callback(self,request):return self.callback
    def bench(self,tick,n):
        self.at(tick,m.BENCH)
        action,q=b.ORDERS[n]
        self.req=b.Mailbox(1,True,self.p.player,self.p.profile_id,tick,feet(m.BENCH),action,q)
        self.callback=b.Callback(uid(),self.p.player,self.p.session,self.p.world,tick,
            'plain_owic_order_trigger',n,None,None if n==1 else self.i.tool.serial,m.BENCH,True,True,True)
    def native_hit(self,tick,poll_delay=0):
        self.at(tick+poll_delay,m.STANCE)
        self.req=b.Mailbox(1,True,self.p.player,self.p.profile_id,tick+poll_delay,feet(m.STANCE),
            'strike',0,self.s.marker,self.p.player,tick)
        self.callback=b.Callback(uid(),self.p.player,self.p.session,self.p.world,tick,
            'direct_interaction_attack',None,self.s.marker,self.i.tool.serial,m.STANCE,True,True,True)

class Ingress(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory()
        self.h=IngressHost(uid(),uid(),uid())
        self.j=m.Journal(Path(self.tmp.name)/'ledger',self.h.p.world,create=True)
    def tearDown(self):
        self.j.close();self.tmp.cleanup()
    def issue(self):
        self.h.bench(100,1)
        o=b.dispatch(self.j,self.h).order
        self.assertEqual(o.action,'issue')
        self.h.accept(o);self.j.settle(self.h,o.owner)
    def test_native_request_join_then_original_timed_q3(self):
        self.issue()
        for t,d in ((110,1),(118,0)):
            self.h.native_hit(t,d)
            r=b.dispatch(self.j,self.h)
            self.assertIsNone(r.order)
            with self.assertRaisesRegex(m.Refused,'replayed'):b.dispatch(self.j,self.h)
        self.h.native_hit(132,1)
        r=b.dispatch(self.j,self.h)
        self.assertEqual(r.order.after,(0,0,1,0,0,0))
        self.assertTrue(self.h.req.complete)
        self.assertEqual(r.nonce,b.nonce(self.h.callback))
        self.h.accept(r.order);self.j.settle(self.h,r.order.owner)
    def test_refuses_spoofed_and_stale_callback_or_mailbox(self):
        h=self.h
        h.bench(100,1);original=h.req;actual=h.callback
        for bad in (replace(original,complete=False),replace(original,profile=999),
                    replace(original,position=(0.,0.,0.)),replace(original,grade=2)):
            h.req=bad
            with self.assertRaises(m.Refused):b.dispatch(self.j,h)
        h.req=original
        for bad in (None,replace(actual,authenticated=False),replace(actual,tick=98),
                    replace(actual,world=uid()),replace(actual,session=uid()),
                    replace(actual,trigger_value=2),replace(actual,grounded=False),
                    replace(actual,native_kind='direct_interaction_attack')):
            h.callback=bad
            with self.assertRaises(m.Refused):b.dispatch(self.j,h)
        h.callback=actual;self.assertEqual(b.dispatch(self.j,h).order.action,'issue')
    def test_session_swap_between_ingress_and_journal_is_refused(self):
        h=self.h;h.bench(100,1)
        calls=[0];new=uid();original=h.profile
        def swap(owner):
            calls[0]+=1
            if calls[0]==3:
                h.p=replace(h.p,session=new)
                h.i=replace(h.i,session=new)
            return original(owner)
        h.profile=swap
        with self.assertRaisesRegex(m.Refused,'profile changed'):
            b.dispatch(self.j,h)
        self.assertIsNone(self.j.pending(h.p.player))

    def test_native_serial_and_attack_uuid_are_not_mailbox_authority(self):
        self.issue();h=self.h;h.native_hit(101)
        orig=h.req;cb=h.callback
        for bad in (replace(orig,attacker=uid()),replace(orig,marker=uid()),replace(orig,hit_tick=100)):
            h.req=bad
            with self.assertRaises(m.Refused):b.dispatch(self.j,h)
        h.req=orig;h.callback=replace(cb,serial=uid())
        with self.assertRaises(m.Refused):b.dispatch(self.j,h)
        h.callback=cb;self.assertIsNone(b.dispatch(self.j,h).order)

if __name__=='__main__':unittest.main()
