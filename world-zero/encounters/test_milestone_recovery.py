"""Admission and milestone repair must use the same durable proof boundary."""
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase

from scheduler import Scheduler, Participant, catalog
from test_encounters import visit_fixture, prepare_fixture, finish_fixture
from duo_enrollment import DuoEnrollment, Request


class MilestoneRecoveryTests(TestCase):
    def test_bad_stage_clear_repaired_in_every_realm(self):
        for realm, first, mid, end in (
            ('articuno','moraine','iceglass','whiteout'),
            ('zapdos','reedglass','fulgar','thunderhead'),
            ('moltres','cinderline','blackglass','ashencrown'),
        ):
            with self.subTest(realm=realm), TemporaryDirectory() as d:
                s=Scheduler(Path(d)/'progress.sqlite',catalog(),fixture=True)
                p=Participant('player',10,realm)
                visit_fixture(s,first,'world',[p],10)
                old=s.db.execute('SELECT run FROM milestone_clears WHERE player=?',(p.player,)).fetchone()[0]
                # A previous-format/damaged ledger keeps the proof receipts
                # but cannot prove the exact required terminal stage.
                with s.db:s.db.execute('UPDATE runs SET stage=3 WHERE id=?',(old,))
                with self.assertRaises(PermissionError):s.open(mid,'world',[p],20,100)
                visit_fixture(s,first,'world',[p],30)
                new=s.db.execute('SELECT run FROM milestone_clears WHERE player=?',(p.player,)).fetchone()[0]
                self.assertNotEqual(old,new,'fresh correctly completed run must repair stale stage')
                self.assertEqual(s.db.execute('SELECT stage FROM runs WHERE id=?',(new,)).fetchone(),(4,))
                s.close()
                s=Scheduler(Path(d)/'progress.sqlite',catalog(),fixture=True)
                visit_fixture(s,mid,'world',[p],40)
                self.assertEqual(s.db.execute('SELECT count(*) FROM milestone_clears').fetchone(),(2,))
                s.close()

    def test_capstone_invalid_egg_witness_repairs_only_affected_seat(self):
        with TemporaryDirectory() as d:
            s=Scheduler(Path(d)/'progress.sqlite',catalog(),fixture=True)
            party=[Participant('a',10,'articuno'),Participant('b',10,'articuno')]
            members=[p.player for p in party]
            visit_fixture(s,'moraine','world',party,10)
            visit_fixture(s,'iceglass','world',party,20)
            old=prepare_fixture(s,'whiteout','world',party,30)
            finish_fixture(s,old,'world',members,34,egg=True)
            # A replay of a genuinely verified existing record is retained
            # for an unaffected player; the seat lacking egg provenance
            # must acquire its own fresh complete run instead.
            with s.db:s.db.execute('DELETE FROM egg_witness WHERE run=? AND player=?',(old,'b'))
            fresh=prepare_fixture(s,'whiteout','world',party,40)
            finish_fixture(s,fresh,'world',members,44,egg=True)
            self.assertEqual(dict(s.db.execute(
                "SELECT player,run FROM milestone_clears WHERE dungeon='whiteout'")),{'a':old,'b':fresh})
            s.close()

    def test_wrong_level_rejected_without_seat_or_ticket_leak(self):
        for level in (11,10.0,float('nan'),float('inf'),None,'10',True):
            with self.subTest(level=level), TemporaryDirectory() as d:
                s=Scheduler(Path(d)/'progress.sqlite',catalog(),fixture=True)
                bad=Participant('bad',level,'articuno')
                good=Participant('good',3,'articuno')
                with self.assertRaises(PermissionError):s.open('moraine','world',[bad],10,100)
                en=DuoEnrollment(s,fixture=True)
                req=Request('id','world','clock','group',1,'articuno','moraine',(good,bad),100)
                with self.assertRaises(PermissionError):en.admit(req,10)
                for table in ('runs','duo_enrollments','duo_groups','duo_world_clock'):
                    self.assertEqual(s.db.execute(f'SELECT count(*) FROM {table}').fetchone(),(0,))
                self.assertTrue(s.open('moraine','world',[good],10,100))
                s.close()
