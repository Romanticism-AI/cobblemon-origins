"""Canonical strict pair retains a proved individual post-egg return."""
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from scheduler import Scheduler,Participant,Proof,catalog
from test_encounters import prepare_fixture,visit_fixture

class StrictCapstoneReturns(unittest.TestCase):
    def seed(self,path,realm,early,mid,site):
        s=Scheduler(path,catalog(),fixture=True)
        party=[Participant(p,10,realm) for p in ('a','b')]
        visit_fixture(s,early,'world',party,10);visit_fixture(s,mid,'world',party,20)
        run=prepare_fixture(s,site,'world',party,30)
        with s.db:s.db.execute('INSERT INTO strict_party_attempts VALUES(?,2)',(run,))
        self.assertEqual(s.record(Proof('win',run,'a','guardian','native-victory',34,run+'-entity',('a','b')),'world',34),'advanced')
        self.assertEqual(s.record(Proof('egg',run,'a','egg','server-ritual',35,participants=('a','b')),'world',35),'advanced')
        self.assertEqual(s.record(Proof('a-return',run,'a','return','server-spatial',36),'world',36),'return-witnessed')
        return s,run
    def test_each_capstone_keeps_first_returned_departure(self):
        for realm,early,mid,site in (('articuno','moraine','iceglass','whiteout'),
                                    ('zapdos','reedglass','fulgar','thunderhead'),
                                    ('moltres','cinderline','blackglass','ashencrown')):
            with self.subTest(site=site),TemporaryDirectory() as d:
                path=Path(d)/'strict.sqlite';s,run=self.seed(path,realm,early,mid,site)
                self.assertEqual(s.leave(run,'a',37),'unblocked')
                self.assertEqual(s.db.execute('SELECT status FROM runs WHERE id=?',(run,)).fetchone(),('running',))
                s.close();s=Scheduler(path,catalog(),fixture=True)
                self.assertEqual(s.record(Proof('b-return',run,'b','return','server-spatial',38),'world',38),'complete')
                self.assertEqual(s.db.execute('SELECT player FROM milestone_clears WHERE run=? ORDER BY player',(run,)).fetchall(),[('a',),('b',)])
                self.assertEqual(s.db.execute('SELECT sealed FROM egg_seals WHERE run=?',(run,)).fetchone(),(1,))
                s.close()
    def test_departure_cannot_retain_corrupt_or_missing_egg_proof(self):
        for mutation in ("DELETE FROM proofs WHERE id='egg'","DELETE FROM egg_witness WHERE player='a' AND run=?",
                         "UPDATE return_witness SET event='egg' WHERE player='a' AND run=?","UPDATE return_witness SET observed=34 WHERE player='a' AND run=?"):
            with self.subTest(mutation=mutation),TemporaryDirectory() as d:
                s,run=self.seed(Path(d)/'strict.sqlite','articuno','moraine','iceglass','whiteout')
                with s.db:s.db.execute(mutation,(run,) if "?" in mutation else ())
                self.assertEqual(s.leave(run,'a',37),'unblocked')
                self.assertEqual(s.db.execute('SELECT status FROM runs WHERE id=?',(run,)).fetchone(),('abandoned',))
                self.assertEqual(s.record(Proof('b-return',run,'b','return','server-spatial',38),'world',38),'rejected')
                s.close()

if __name__=='__main__':unittest.main()
