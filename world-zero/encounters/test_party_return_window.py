"""Offline durable proof delivery ordering for the dungeon return phase."""
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from scheduler import Participant, PHASES, Proof, Scheduler, SOURCES, catalog
from ownership_gate import OwnershipGate,OwnershipProof
from reward_mailbox import Mailbox
from test_encounters import prepare_fixture, visit_fixture


class PartyReturnWindow(unittest.TestCase):
    def test_out_of_order_returns_settle_each_player_and_never_open_gate_early(self):
        with TemporaryDirectory() as tmp:
            db=Path(tmp)/'world.sqlite'
            s=Scheduler(db,catalog(),fixture=True)
            party=[Participant(p,6,'articuno') for p in ('a','b')]
            run=s.open('moraine','w',party,10,110,approved_policy='fixture-policy')
            for tick,(phase,source) in enumerate(zip(PHASES[:3],SOURCES[:3]),10):
                gate=Proof(phase,run,'a',phase,source,tick)
                self.assertEqual(s.record(gate,'w',tick),'advanced')
            self.assertTrue(s.bind_native_entity(run,run+'-entity','w',13))
            win=Proof('victory',run,'a','guardian','native-victory',14,run+'-entity',('a','b'))
            self.assertEqual(s.record(win,'w',14),'advanced')
            late=Proof('a-return',run,'a','return','server-spatial',22)
            self.assertEqual(s.record(late,'w',30),'return-witnessed')
            self.assertIsNone(s.claim(30,35))
            s.close()
            s=Scheduler(db,catalog(),fixture=True)
            before=Proof('b-before-victory',run,'b','return','server-spatial',13)
            self.assertEqual(s.record(before,'w',31),'rejected')
            in_order=Proof('b-return',run,'b','return','server-spatial',19)
            self.assertEqual(s.record(in_order,'w',31),'complete')
            self.assertEqual(s.record(in_order,'w',31),'repeat')
            self.assertEqual(s.record(late,'w',31),'repeat')
            receipts=[s.claim(31,40),s.claim(31,40)]
            self.assertEqual({r.payload[2:] for r in receipts},{('a','fixture-policy'),('b','fixture-policy')})
            self.assertNotEqual(receipts[0].receipt,receipts[1].receipt)
            for receipt in receipts:
                self.assertTrue(s.acknowledge(receipt,'fixture-reward-'+receipt.player,now=31))
            s.close()
            s=Scheduler(db,catalog(),fixture=True)
            self.assertIsNone(s.claim(41,50))
            with self.assertRaises(PermissionError):
                s.open('iceglass','w',party,21,45)
            self.assertTrue(s.open('iceglass','w',party,22,45))
            got=s.db.execute('SELECT player,completed_at FROM milestone_clears ORDER BY player').fetchall()
            self.assertEqual(got,[('a',22),('b',19)])
            s.close()

    def test_undated_legacy_opening_uses_conservative_floor(self):
        with TemporaryDirectory() as tmp:
            db=Path(tmp)/'world.sqlite'
            s=Scheduler(db,catalog(),fixture=True)
            party=[Participant(p,6,'articuno') for p in ('a','b','c')]
            run=prepare_fixture(s,'moraine','w',party,10)
            win=Proof('legacy-victory',run,'a','guardian','native-victory',14,run+'-entity',('a','b','c'))
            self.assertEqual(s.record(win,'w',14),'advanced')
            self.assertEqual(s.record(Proof('a-old',run,'a','return','server-spatial',22),'w',22),'return-witnessed')
            with s.db:
                s.db.execute('ALTER TABLE runs DROP COLUMN return_opened_at')
            s.close()
            s=Scheduler(db,catalog(),fixture=True)
            self.assertEqual(s.record(Proof('b-old',run,'b','return','server-spatial',21),'w',30),'rejected')
            self.assertEqual(s.record(Proof('b-reviewed',run,'b','return','server-spatial',25),'w',30),'return-witnessed')
            self.assertEqual(s.record(Proof('c-reviewed',run,'c','return','server-spatial',23),'w',30),'complete')
            s.close()


    def test_alpha_uses_egg_tick_not_guardian_and_ignores_stale_leave(self):
        with TemporaryDirectory() as tmp:
            s=Scheduler(Path(tmp)/'world.sqlite',catalog(),fixture=True)
            party=[Participant(p,10,'articuno') for p in ('a','b')]
            visit_fixture(s,'moraine','w',party,10)
            visit_fixture(s,'iceglass','w',party,20)
            run=prepare_fixture(s,'whiteout','w',party,30)
            win=Proof('alpha-victory',run,'a','guardian','native-victory',34,run+'-entity',('a','b'))
            self.assertEqual(s.record(win,'w',34),'advanced')
            egg=Proof('egg-touch',run,'b','egg','server-ritual',36,participants=('a','b'))
            self.assertEqual(s.record(egg,'w',36),'advanced')
            later=Proof('alpha-a-return',run,'a','return','server-spatial',42)
            self.assertEqual(s.record(later,'w',42),'return-witnessed')
            self.assertEqual(s.leave(run,'b',41),'rejected')
            before_egg=Proof('b-before-egg',run,'b','return','server-spatial',35)
            self.assertEqual(s.record(before_egg,'w',43),'rejected')
            other=Proof('alpha-b-return',run,'b','return','server-spatial',38)
            self.assertEqual(s.record(other,'w',43),'complete')
            self.assertEqual(s.db.execute('SELECT sealed FROM egg_seals WHERE run=?',(run,)).fetchone(),(1,))
            s.close()


    def test_each_capstone_refuses_wrong_attempt_victory_and_repairs_on_fresh_clear(self):
        tiers=(('articuno','moraine','iceglass','whiteout'),
               ('zapdos','reedglass','fulgar','thunderhead'),
               ('moltres','cinderline','blackglass','ashencrown'))
        for realm,early,mid,late in tiers:
            with self.subTest(realm=realm),TemporaryDirectory() as tmp:
                path=Path(tmp)/'world.sqlite'
                world='origins:'+realm
                party=[Participant(p,10,realm) for p in ('a','b')]
                s=Scheduler(path,catalog(),fixture=True)
                visit_fixture(s,early,world,party,10)
                visit_fixture(s,mid,world,party,20)
                clear=s.db.execute('SELECT DISTINCT run,native_victory FROM milestone_clears WHERE dungeon=?',
                                   (mid,)).fetchone()
                self.assertIsNotNone(clear)
                # True per-member exits remain. Only the guardian victory is
                # orphaned, as it may be in a retained wrong-epoch import.
                with s.db:
                    s.db.execute('UPDATE proofs SET run=? WHERE id=?',('other-attempt',clear[1]))
                s.close()
                s=Scheduler(path,catalog(),fixture=True)
                try:
                    with self.assertRaises(PermissionError):s.open(late,world,party,30,60)
                    self.assertEqual(s.db.execute('SELECT count(*) FROM runs WHERE dungeon=?',(late,)).fetchone(),(0,))
                    self.assertEqual(s.db.execute('SELECT count(*) FROM milestone_clears WHERE run=?',(clear[0],)).fetchone(),(2,))
                    visit_fixture(s,mid,world,party,40)
                    updated=s.db.execute('SELECT DISTINCT run,native_victory FROM milestone_clears WHERE dungeon=?',
                                         (mid,)).fetchone()
                    self.assertNotEqual(updated,clear)
                    capstone=s.open(late,world,party,50,80)
                    self.assertTrue(capstone)
                    s.leave(capstone,'a',51)
                    visit_fixture(s,mid,world,party,60)
                    self.assertEqual(s.db.execute('SELECT DISTINCT run,native_victory FROM milestone_clears WHERE dungeon=?',
                                                  (mid,)).fetchone(),updated)
                finally:s.close()


    def test_other_world_clock_cannot_expire_pending_capstone_or_steal_seats(self):
        with TemporaryDirectory() as tmp:
            db=Path(tmp)/'split-worlds.sqlite'
            world,other='origins:short-clock','origins:older-clock'
            party=[Participant(p,10,'articuno') for p in ('a','b')]
            rule='fixture:expedition'
            s=Scheduler(db,catalog(),fixture=True)
            visit_fixture(s,'moraine',world,party,10)
            visit_fixture(s,'iceglass',world,party,20)
            alpha=s.open('whiteout',world,party,30,60,approved_policy=rule)
            for i,(phase,source) in enumerate(zip(PHASES[:3],SOURCES[:3])):
                self.assertEqual(s.record(Proof(alpha+phase,alpha,'a',phase,source,30+i),world,30+i),'advanced')
            self.assertTrue(s.bind_native_entity(alpha,alpha+'-entity',world,33))
            self.assertEqual(s.record(Proof('world-win',alpha,'a','guardian','native-victory',34,
                                            alpha+'-entity',('a','b')),world,34),'advanced')
            self.assertEqual(s.record(Proof('world-egg',alpha,'a','egg','server-ritual',35,participants=('a','b')),
                                      world,35),'advanced')
            a=Proof('world-return-a',alpha,'a','return','server-spatial',36)
            self.assertEqual(s.record(a,world,36),'return-witnessed')
            other_run=s.open('moraine',other,[Participant('c',3,'articuno')],5000,5100)
            self.assertEqual(s.record(Proof('foreign-control',other_run,'c','prepare','server-spatial',5001),other,5001),'advanced')
            self.assertFalse(s.bind_native_entity(alpha,'wrong-world-entity',other,5002))
            b=Proof('world-return-b',alpha,'b','return','server-spatial',37)
            self.assertEqual(s.record(b,other,5003),'rejected')
            self.assertEqual(s.leave('unknown-run','b',5004),'unblocked')
            self.assertEqual(s.leave(alpha,'not-a-member',5004),'unblocked')
            # Global one-seat locking still applies; a foreign world may
            # not reuse the locked a while its own clock is ahead.
            from sqlite3 import IntegrityError
            with self.assertRaises(IntegrityError):s.open('moraine',other,[party[0]],5005,5100)
            s.close()

            s=Scheduler(db,catalog(),fixture=True)
            try:
                self.assertEqual(s.db.execute('SELECT status FROM runs WHERE id=?',(alpha,)).fetchone(),('running',))
                self.assertEqual(s.record(a,world,37),'repeat')
                self.assertEqual(s.record(b,world,37),'complete')
                self.assertEqual(s.record(b,world,37),'repeat')
                mail=Mailbox(s,{(world,'whiteout',rule):(('fixture:sealed-egg',1),)},fixture=True)
                self.assertEqual({x.owner for x in mail.dispatch(37)},{'a','b'})
                self.assertEqual(mail.dispatch(5005),())
                own=OwnershipGate(s,{(world,'articuno',rule)})
                grant=OwnershipProof('world-ownership',world,'articuno','fixture:team',alpha,'world-egg',rule)
                self.assertEqual(own.claim(grant),'settled')
                self.assertEqual(own.claim(grant),'repeat')
                self.assertIsNone(own.entitlement(other,'articuno','fixture:team'))
                self.assertIsNotNone(own.entitlement(world,'articuno','fixture:team'))
            finally:s.close()

    def test_true_expiry_does_not_cancel_another_attempt_and_permits_reentry(self):
        with TemporaryDirectory() as tmp:
            s=Scheduler(Path(tmp)/'expired.sqlite',catalog(),fixture=True)
            try:
                world='origins:one-clock'
                a,b=(Participant(p,3,'articuno') for p in ('a','b'))
                old=s.open('moraine',world,[a],10,30)
                other=s.open('moraine',world,[b],10,30)
                self.assertEqual(s.record(Proof('old-after-deadline',old,'a','prepare','server-spatial',30),
                                          world,30),'rejected')
                self.assertEqual(s.db.execute('SELECT status FROM runs WHERE id=?',(old,)).fetchone(),('expired',))
                self.assertEqual(s.db.execute('SELECT status FROM runs WHERE id=?',(other,)).fetchone(),('running',))
                fresh=s.open('moraine',world,[a],31,60)
                self.assertNotEqual(fresh,old)
                self.assertEqual(s.db.execute('SELECT status FROM runs WHERE id=?',(other,)).fetchone(),('expired',))
            finally:s.close()


if __name__=='__main__':
    unittest.main()
