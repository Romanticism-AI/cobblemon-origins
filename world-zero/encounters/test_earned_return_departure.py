"""Durable proof and mailbox conservation after a qualified physical return."""
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from ownership_gate import OwnershipGate,OwnershipProof
from reward_mailbox import Mailbox
from scheduler import PHASES,SOURCES,Participant,Proof,Scheduler,catalog
from test_encounters import visit_fixture

W='fixture:earned-return'
P='fixture:earned-mail-v1'
TEAM=tuple(Participant(name,10,'articuno') for name in ('a','b','spectator'))


class EarnedReturnDeparture(unittest.TestCase):
    def setUp(self):
        self.tmp=TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.path=Path(self.tmp.name)/'world.sqlite'
        self.s=self.reopen()

    def reopen(self):
        s=Scheduler(self.path,catalog(),fixture=True)
        self.addCleanup(s.close)
        return s

    def start(self,dungeon,party):
        if dungeon=='whiteout':
            visit_fixture(self.s,'moraine',W,party,10)
            visit_fixture(self.s,'iceglass',W,party,20)
        run=self.s.open(dungeon,W,party,40,100,approved_policy=P)
        for tick,(phase,source) in enumerate(zip(PHASES,SOURCES),40):
            if phase=='guardian':break
            self.assertEqual(self.s.record(Proof(run+phase,run,'a',phase,source,tick),W,tick),'advanced')
        self.assertTrue(self.s.bind_native_entity(run,run+'-entity',W,43))
        win=Proof(run+'-win',run,'a','guardian','native-victory',44,run+'-entity',('a','b'))
        self.assertEqual(self.s.record(win,W,44),'advanced')
        if dungeon=='whiteout':
            p=Proof(run+'-egg',run,'a','egg','server-ritual',45,participants=('a','b'))
            self.assertEqual(self.s.record(p,W,45),'advanced')
        return run

    def physical(self,run,actor,tick):
        return Proof(run+'-return-'+actor,run,actor,'return','server-spatial',tick)

    def test_capstone_both_independent_returns_survive_first_exit_and_restart(self):
        run=self.start('whiteout',TEAM[:2])
        a=self.physical(run,'a',46)
        self.assertEqual(self.s.record(a,W,46),'return-witnessed')
        self.assertEqual(self.s.leave(run,'a',47),'unblocked')
        self.s.close()
        s=self.reopen()
        self.assertEqual(s.db.execute('SELECT status FROM runs WHERE id=?',(run,)).fetchone(),('running',))
        self.assertEqual(s.db.execute('SELECT present FROM roster WHERE run=? AND player=?',(run,'a')).fetchone(),(0,))
        policies={(W,'whiteout',P):(('fixture:earned-alpha',1),)}
        inbox=Mailbox(s,policies,fixture=True)
        self.assertEqual(inbox.dispatch(48),())
        b=self.physical(run,'b',48)
        self.assertEqual(s.record(b,W,48),'complete')
        self.assertEqual(s.record(a,W,49),'repeat')
        self.assertEqual(s.record(b,W,49),'repeat')
        self.assertEqual(s.leave(run,'a',49),'unblocked')
        posted=inbox.dispatch(49)
        self.assertEqual([(q.owner,q.return_event) for q in posted],[('a',a.event_id),('b',b.event_id)])
        self.assertEqual(inbox.dispatch(49),())
        self.assertEqual(s.db.execute('SELECT sealed FROM egg_seals WHERE run=?',(run,)).fetchone(),(1,))
        own=OwnershipGate(s,{(W,'articuno','fixture:ownership-v1')})
        proof=OwnershipProof('owner-event',W,'articuno','fixture:team',run,run+'-egg','fixture:ownership-v1')
        self.assertEqual(own.claim(proof),'settled')
        self.assertEqual(own.claim(proof),'repeat')
        self.assertIsNotNone(own.entitlement(W,'articuno','fixture:team'))

    def test_early_dungeon_does_not_revoke_previous_valid_return(self):
        run=self.start('moraine',TEAM)
        a=self.physical(run,'a',46)
        self.assertEqual(self.s.record(a,W,46),'return-witnessed')
        self.assertEqual(self.s.leave(run,'a',47),'unblocked')
        self.assertEqual(self.s.record(self.physical(run,'b',48),W,48),'complete')
        inbox=Mailbox(self.s,{(W,'moraine',P):(('fixture:earned-early',1),)},fixture=True)
        self.assertEqual([q.owner for q in inbox.dispatch(48)],['a','b'])
        self.assertEqual(inbox.mail('spectator',W),())

    def test_unreturned_departed_capstone_member_cannot_be_replaced_by_spectator(self):
        run=self.start('whiteout',TEAM)
        self.assertEqual(self.s.record(self.physical(run,'a',46),W,46),'return-witnessed')
        self.assertEqual(self.s.leave(run,'b',47),'unblocked')
        self.assertEqual(self.s.db.execute('SELECT status FROM runs WHERE id=?',(run,)).fetchone(),('abandoned',))
        self.assertEqual(self.s.record(self.physical(run,'spectator',48),W,48),'rejected')
        self.assertIsNone(self.s.claim(48,55))

    def test_orphan_witness_is_not_retained(self):
        run=self.start('whiteout',TEAM[:2])
        fake=next(iter(self.s.db.execute("SELECT p.id FROM proofs p JOIN runs r ON r.id=p.run WHERE r.id!=?",(run,))))[0]
        with self.s.db:
            self.s.db.execute('INSERT INTO return_witness(run,player,event,observed) VALUES(?,?,?,?)',
                              (run,'a',fake,46))
        self.assertEqual(self.s.leave(run,'a',47),'unblocked')
        self.assertEqual(self.s.db.execute('SELECT status FROM runs WHERE id=?',(run,)).fetchone(),('abandoned',))
        self.assertIsNone(self.s.claim(48,55))


if __name__=='__main__':
    unittest.main()
