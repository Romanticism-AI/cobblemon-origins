"""Offline regression for persistent, owner-routed dungeon reward envelopes."""
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import sqlite3
from tempfile import TemporaryDirectory
import unittest

from reward_mailbox import Mailbox
from ownership_gate import OwnershipGate, OwnershipProof
from scheduler import Participant, Proof, Scheduler, catalog
from test_encounters import visit_fixture

W='minecraft:overworld'
PARTY=[Participant('A',10,'articuno'),Participant('B',10,'articuno'),Participant('not-contributor',10,'articuno')]
STARTER={(W,'moraine','fixture:trial-v1'):(('fixture:badge',1),('fixture:sample',3))}
ALPHA={(W,'whiteout','fixture:alpha-v1'):(('fixture:alpha-mark',1),)}


class RewardMailbox(unittest.TestCase):
    def setUp(self):
        self.tmp=TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.path=Path(self.tmp.name)/'rewards.sqlite'
        self.s=self.open()
        self.addCleanup(self.s.close)

    def open(self):
        return Scheduler(self.path,catalog(),fixture=True)

    def begin(self,dungeon='moraine',at=10,world=W,rule='fixture:trial-v1',group=PARTY):
        by=[p.player for p in group]
        run=self.s.open(dungeon,world,group,at,at+100,approved_policy=rule)
        for i,(phase,scope) in enumerate((('prepare','server-spatial'),('test','server-mechanic'),
                                          ('combine','server-mechanic'))):
            p=Proof(run+phase,run,by[0],phase,scope,at+i)
            self.assertEqual(self.s.record(p,world,at+i),'advanced')
        self.assertTrue(self.s.bind_native_entity(run,run+'-native',world,at+3))
        p=Proof(run+'-win',run,by[0],'guardian','native-victory',at+4,run+'-native',tuple(by[:2]))
        self.assertEqual(self.s.record(p,world,at+4),'advanced')
        return run

    def exit(self,run,player,at,world=W):
        p=Proof(run+'-return-'+player,run,player,'return','server-spatial',at)
        return self.s.record(p,world,at)

    def test_private_envelopes_deposit_once_after_all_returns_and_reopen(self):
        inbox=Mailbox(self.s,STARTER,fixture=True)
        run=self.begin()
        self.assertEqual(self.exit(run,'not-contributor',15),'rejected')
        self.assertEqual(self.exit(run,'A',15),'return-witnessed')
        self.assertEqual(inbox.dispatch(15),())
        self.assertEqual(self.exit(run,'B',16),'complete')
        self.assertEqual(inbox.dispatch(15),())  # no pre-settlement deposit
        posted=inbox.dispatch(16)
        self.assertEqual([m.owner for m in posted],['A','B'])
        self.assertEqual(len({m.receipt for m in posted}),2)
        self.assertEqual(inbox.dispatch(16),())
        self.assertIsNone(self.s.claim(16,22))
        s=self.open()
        try:
            after=Mailbox(s,{},fixture=True)
            self.assertEqual(after.mail('A',W),(posted[0],))
            self.assertEqual(after.mail('B',W),(posted[1],))
            self.assertEqual(after.mail('A','minecraft:the_end'),())
            self.assertEqual(after.mail('not-contributor',W),())
            self.assertEqual(after.mail('A',W,after=posted[0].sequence),())
        finally:
            s.close()
        self.assertEqual(posted[0].lines,STARTER[(W,'moraine','fixture:trial-v1')])

    def test_leases_scope_and_atomic_rollback_keep_other_owners_moving(self):
        run=self.begin()
        self.assertEqual(self.exit(run,'A',15),'return-witnessed')
        self.assertEqual(self.exit(run,'B',16),'complete')
        lease=self.s.claim(16,20)
        self.assertEqual(lease.player,'A')
        unsigned=Mailbox(self.s,{},fixture=True)
        self.assertEqual(unsigned.dispatch(16),())
        inbox=Mailbox(self.s,STARTER,fixture=True)
        with self.s.db:
            self.s.db.execute("CREATE TRIGGER fail_mail_ack BEFORE UPDATE OF delivery ON outbox "
                              "BEGIN SELECT RAISE(ABORT,'forced rollback'); END")
        with self.assertRaises(sqlite3.IntegrityError):
            inbox.dispatch(16)
        self.assertEqual(inbox.mail('B',W),())
        with self.s.db:
            self.s.db.execute('DROP TRIGGER fail_mail_ack')
        self.assertEqual([m.owner for m in inbox.dispatch(16)],['B'])
        self.assertEqual(inbox.dispatch(19),())
        self.assertEqual([m.owner for m in inbox.dispatch(20)],['A'])
        self.assertEqual(inbox.dispatch(20),())

    def test_exact_legacy_mail_repairs_pending_outbox_without_duplicate(self):
        run=self.begin()
        self.assertEqual(self.exit(run,'A',15),'return-witnessed')
        self.assertEqual(self.exit(run,'B',16),'complete')
        inbox=Mailbox(self.s,STARTER,fixture=True)
        original=inbox.dispatch(16,batch=1)[0]
        # Legacy imports may have preserved a committed mailbox envelope
        # but lost the outbox acknowledgement. Do not reinsert or repost.
        with self.s.db:self.s.db.execute(
            'UPDATE outbox SET delivery=NULL,dispatch_order=1 WHERE id=?',(original.receipt,))
        self.assertEqual([m.owner for m in inbox.dispatch(17,batch=1)],['B'])
        self.assertEqual(inbox.dispatch(17,batch=1),())  # repair is not another grant
        self.assertEqual(inbox.mail('A',W),(original,))
        self.assertEqual(self.s.db.execute('SELECT delivery FROM outbox WHERE id=?',
                                          (original.receipt,)).fetchone(),(original.delivery,))
        self.assertEqual(inbox.dispatch(18),())

    def test_conflicting_legacy_mail_never_starves_another_owner(self):
        run=self.begin()
        self.assertEqual(self.exit(run,'A',15),'return-witnessed')
        self.assertEqual(self.exit(run,'B',16),'complete')
        inbox=Mailbox(self.s,STARTER,fixture=True)
        original=inbox.dispatch(16,batch=1)[0]
        # A mismatched proof cannot be adopted simply because receipt and
        # owner agree; B should not wait for support to recover A's row.
        with self.s.db:
            self.s.db.execute('UPDATE outbox SET delivery=NULL,dispatch_order=1 WHERE id=?',(original.receipt,))
            self.s.db.execute('UPDATE fixture_dungeon_mail SET return_event=? WHERE receipt=?',
                              ('wrong-return',original.receipt))
        self.assertEqual([m.owner for m in inbox.dispatch(17,batch=1)],['B'])
        self.assertEqual(inbox.dispatch(17,batch=1),())
        self.assertEqual(self.s.db.execute('SELECT delivery FROM outbox WHERE id=?',
                                          (original.receipt,)).fetchone(),(None,))

    def test_parallel_dispatch_and_unauthorized_policy_cannot_redirect(self):
        run=self.begin()
        self.assertEqual(self.exit(run,'A',15),'return-witnessed')
        self.assertEqual(self.exit(run,'B',16),'complete')
        wrong={(W,'whiteout','fixture:trial-v1'):(('fixture:wrong',1),)}
        self.assertEqual(Mailbox(self.s,wrong,fixture=True).dispatch(16),())
        with self.assertRaises(PermissionError):
            Mailbox(self.s,STARTER)
        mailbox=Mailbox(self.s,STARTER,fixture=True)
        with self.assertRaises(ValueError):
            Mailbox(self.s,{k:(('fixture:different',2),) for k in STARTER},fixture=True)

        def worker(_):
            s=self.open()
            try:
                return Mailbox(s,STARTER,fixture=True).dispatch(16,batch=1)
            finally:
                s.close()
        with ThreadPoolExecutor(max_workers=4) as pool:
            rows=[m for result in pool.map(worker,range(4)) for m in result]
        self.assertEqual({m.owner for m in rows},{'A','B'})
        self.assertEqual(len(rows),2)
        self.assertEqual(mailbox.dispatch(16),())

    def test_unapproved_old_realm_does_not_starve_approved_batch(self):
        other='minecraft:the_end'
        pending=self.begin(world=other)
        self.assertEqual(self.exit(pending,'A',15,other),'return-witnessed')
        self.assertEqual(self.exit(pending,'B',16,other),'complete')
        current=self.begin(at=25)
        self.assertEqual(self.exit(current,'A',30),'return-witnessed')
        self.assertEqual(self.exit(current,'B',31),'complete')
        inbox=Mailbox(self.s,STARTER,fixture=True)
        self.assertEqual([m.owner for m in inbox.dispatch(31,batch=1)],['A'])
        self.assertEqual([m.owner for m in inbox.dispatch(31,batch=1)],['B'])
        self.assertEqual(inbox.dispatch(31,batch=1),())
        self.assertEqual(inbox.mail('A',other),())
        self.assertEqual(self.s.db.execute('SELECT count(*) FROM outbox WHERE run=? AND delivery IS NULL',
                                          (pending,)).fetchone(),(2,))

    def test_legacy_incomplete_terminal_lineage_never_delivers_pending_receipts(self):
        # Reach Whiteout through actual earned L3 and L6 fixture milestones.
        party=PARTY[:2]
        visit_fixture(self.s,'moraine',W,party,10)
        visit_fixture(self.s,'iceglass',W,party,20)
        rule='fixture:alpha-v1'
        run=self.begin('whiteout',30,rule=rule,group=party)
        self.assertEqual(self.s.record(Proof('sealed-ritual',run,'A','egg','server-ritual',36,
                                             participants=('A','B')),W,36),'advanced')
        self.assertEqual(self.exit(run,'B',37),'return-witnessed')
        self.assertEqual(self.exit(run,'A',38),'complete')
        good=self.s.db.execute('SELECT native_entity,native_bound_at,return_opened_at,observed,expires FROM runs WHERE id=?',
                               (run,)).fetchone()
        rows=self.s.db.execute('SELECT id FROM outbox WHERE run=? ORDER BY id',(run,)).fetchall()
        lease=self.s.claim(38,45)
        self.assertIsNotNone(lease)
        fields=('native_entity','native_bound_at','return_opened_at','observed','expires')
        for column,bad in zip(fields,(None,29,None,131,38)):
            with self.subTest(column=column):
                with self.s.db:self.s.db.execute(f'UPDATE runs SET {column}=? WHERE id=?',(bad,run))
                other=self.open()
                try:
                    self.assertIsNone(other.claim(40,44))
                    self.assertFalse(other.acknowledge(lease,'fixture:not-earned',now=40))
                    proof=OwnershipProof('fixture:attempt',W,'articuno','fixture:birds',run,'sealed-ritual',rule)
                    self.assertEqual(OwnershipGate(other,{(W,'articuno',rule)}).claim(proof),'rejected')
                    inbox=Mailbox(other,ALPHA,fixture=True)
                    self.assertEqual(inbox.dispatch(50),())
                    self.assertEqual(inbox.mail('A',W),())
                    self.assertEqual(other.db.execute('SELECT id FROM outbox WHERE run=? AND delivery IS NULL ORDER BY id',
                                                       (run,)).fetchall(),rows)
                finally:other.close()
                with self.s.db:self.s.db.execute(f'UPDATE runs SET {column}=? WHERE id=?',
                                                 (good[fields.index(column)],run))
        for collision in (run+'-win',run+'-return-A'):
            with self.subTest(egg_evidence_collision=collision):
                with self.s.db:self.s.db.execute('UPDATE egg_seals SET event=? WHERE run=?',(collision,run))
                other=self.open()
                try:
                    inbox=Mailbox(other,ALPHA,fixture=True)
                    if collision.endswith('-win'):
                        self.assertIsNone(other.claim(50,60))
                        self.assertEqual(inbox.dispatch(50),())
                    else:
                        # This worker’s own personal return cannot double
                        # as the faction ritual witness.
                        self.assertFalse(other.acknowledge(lease,'fixture:not-earned',now=40))
                finally:other.close()
                with self.s.db:self.s.db.execute('UPDATE egg_seals SET event=? WHERE run=?',('sealed-ritual',run))
        self.assertEqual(OwnershipGate(self.s,{(W,'articuno',rule)}).claim(proof),'settled')
        self.assertEqual({m.receipt for m in Mailbox(self.s,ALPHA,fixture=True).dispatch(50)},
                         {row[0] for row in rows})
        self.assertEqual(Mailbox(self.s,ALPHA,fixture=True).dispatch(50),())


    def test_alpha_mail_requires_separate_egg_and_personal_return(self):
        party=PARTY[:2]
        visit_fixture(self.s,'moraine',W,party,10)
        visit_fixture(self.s,'iceglass',W,party,20)
        run=self.begin('whiteout',30,rule='fixture:alpha-v1',group=party)
        inbox=Mailbox(self.s,ALPHA,fixture=True)
        self.assertEqual(self.exit(run,'A',35),'rejected')
        self.assertEqual(inbox.dispatch(35),())
        egg=Proof('alpha-egg',run,'A','egg','server-ritual',36,participants=('A','B'))
        self.assertEqual(self.s.record(egg,W,36),'advanced')
        self.assertEqual(self.exit(run,'B',37),'return-witnessed')
        self.assertEqual(inbox.dispatch(37),())
        self.assertEqual(self.exit(run,'A',38),'complete')
        out=inbox.dispatch(38)
        self.assertEqual({m.owner for m in out},{'A','B'})
        self.assertEqual({m.dungeon for m in out},{'whiteout'})


if __name__=='__main__':
    unittest.main()
