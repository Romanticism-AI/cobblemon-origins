from dataclasses import replace
import multiprocessing as mp
import os
from pathlib import Path
import tempfile
from threading import Barrier, Thread
import unittest
from uuid import uuid4

import shore_cook_recovery as m


def uid():return str(uuid4())


class Fixture:
    """Never native authority; deliberate trusted-host test double."""
    def __init__(self,took=2,decision=None,vacant=True):
        self.took=took
        self.decision=decision
        self.vacant=vacant

    def debit(self,i):
        return m.Debit(i,m.SCOPE,m.PITH,self.took,i.before+1,True)

    def delivery(self,d):
        if self.decision is None:return None
        return m.Decision(d,m.SCOPE,m.CAKE,d.inventory_before+1,self.decision,
                          int(self.decision=='inserted'),True)

    def vacancy(self,*args):return self.vacant


def child_abort(path,world,order):
    j=m.Journal(path,world)
    j.dispatch(order,uid(),5,102,Fixture())
    os._exit(71) # exits after synchronous commit without close or final evidence


class RecoveryTest(unittest.TestCase):
    def setUp(self):
        self.temp=tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.file=Path(self.temp.name)/'cook.sqlite'
        self.world,self.alice,self.bob=uid(),uid(),uid()
        self.j=m.Journal(self.file,self.world,create=True)
        self.addCleanup(lambda:self.j.close())

    def intent(self,owner,before=100):
        return m.Intent(uid(),owner,self.world,uid(),11,before)

    def restart(self):
        self.j.close()
        self.j=m.Journal(self.file,self.world)

    def test_abort_dispatch_unknown_restart_and_exact_recovery(self):
        i=self.intent(self.alice)
        self.j.begin(i)
        self.assertEqual(self.j.observe_debit(i.order,Fixture()),'paid')
        p=mp.Process(target=child_abort,args=(self.file,self.world,i.order))
        p.start();p.join(10)
        self.assertEqual(p.exitcode,71)
        self.restart()
        self.assertEqual(self.j.order(i.order)[1],'ambiguous')
        with self.assertRaises(m.Refused):self.j.observe_delivery(i.order,Fixture())
        with self.assertRaises(m.Refused):self.j.dispatch(i.order,uid(),3,500,Fixture())
        with self.assertRaises(m.Refused):self.j.begin(self.intent(self.alice))
        self.assertEqual(self.j.observe_delivery(i.order,Fixture(decision='inserted')),'settled')
        self.restart()
        for call in (lambda:self.j.observe_delivery(i.order,Fixture(decision='inserted')),
                     lambda:self.j.dispatch(i.order,uid(),3,500,Fixture()),
                     lambda:self.j.begin(i),lambda:self.j.begin(self.intent(self.alice,102))):
            with self.assertRaises(m.Refused):call()
        self.j.begin(self.intent(self.alice,103))

    def test_fenced_no_output_then_new_session_and_old_evidence_refused(self):
        i=self.intent(self.alice); self.j.begin(i); self.j.observe_debit(i.order,Fixture())
        first=self.j.dispatch(i.order,uid(),1,101,Fixture())
        self.restart()
        class MerelyCurrentEmpty(Fixture):
            def delivery(self,d):
                return replace(super().delivery(d),closed=False)
        with self.assertRaises(m.Refused):
            self.j.observe_delivery(i.order,MerelyCurrentEmpty(decision='absent'))
        self.assertEqual(self.j.observe_delivery(i.order,Fixture(decision='absent')),'paid')
        with self.assertRaises(m.Refused):self.j.dispatch(i.order,uid(),1,101,Fixture())
        with self.assertRaises(m.Refused):self.j.dispatch(i.order,uid(),2,102,Fixture(vacant=False))
        second=self.j.dispatch(i.order,uid(),2,102,Fixture())
        self.assertNotEqual(first.token,second.token)
        self.assertNotEqual(first.session,second.session)
        class OldToken(Fixture):
            def delivery(self,d):
                return super().delivery(first)
        with self.assertRaises(m.Refused):
            self.j.observe_delivery(i.order,OldToken(decision='inserted'))
        self.assertEqual(self.j.observe_delivery(i.order,Fixture(decision='inserted')),'settled')
        history=self.j.db.execute('SELECT outcome FROM grants ORDER BY before').fetchall()
        self.assertEqual(history,[('absent',),('inserted',)])

    def test_partial_unknown_and_zero_never_mint_and_bob_independent(self):
        a,b=self.intent(self.alice),self.intent(self.bob)
        for i in a,b:self.j.begin(i)
        self.restart()
        with self.assertRaises(m.Refused):self.j.dispatch(a.order,uid(),3,103,Fixture())
        self.assertEqual(self.j.observe_debit(a.order,Fixture(1)),'partial')
        self.assertEqual(self.j.observe_debit(b.order,Fixture(0)),'empty')
        self.restart()
        for i in a,b:
            with self.assertRaises(m.Refused):self.j.dispatch(i.order,uid(),3,103,Fixture())
            with self.assertRaises(m.Refused):self.j.observe_debit(i.order,Fixture())
        with self.assertRaises(m.Refused):self.j.begin(self.intent(self.alice,105))
        self.j.begin(self.intent(self.bob,105))
        self.assertEqual(self.j.db.execute('SELECT COUNT(*) FROM grants').fetchone(),(0,))

    def test_concurrent_one_dispatch(self):
        i=self.intent(self.alice)
        self.j.begin(i); self.j.observe_debit(i.order,Fixture())
        barrier=Barrier(2)
        seen=[]
        def request():
            other=m.Journal(self.file,self.world)
            try:
                barrier.wait(5)
                seen.append(other.dispatch(i.order,uid(),3,101,Fixture()))
            except m.Refused:
                seen.append(False)
            finally:
                other.close()
        threads=[Thread(target=request) for _ in range(2)]
        for t in threads:t.start()
        for t in threads:t.join(10)
        self.assertEqual(len(seen),2)
        self.assertEqual(sum(bool(x) for x in seen),1)

    def test_wrong_world_recipe_and_actor_denied(self):
        with self.assertRaises(m.Refused):m.Journal(self.file,uid())
        with self.assertRaises(FileExistsError):m.Journal(self.file,self.world,create=True)
        a=self.intent(self.alice)
        self.j.begin(a)
        for mutation in (dict(scope='origins:other'),dict(item=m.CAKE),dict(took=3),
                         dict(closed=False),dict(intent=replace(a,owner=self.bob)),dict(after=1)):
            class Bad(Fixture):
                def debit(self,i):return replace(super().debit(i),**mutation)
            with self.assertRaises(m.Refused):self.j.observe_debit(a.order,Bad())
        self.assertEqual(self.j.order(a.order)[1],'intent')


if __name__=='__main__':
    unittest.main()
