from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from concurrent.futures import ThreadPoolExecutor
from scheduler import Participant, Proof, Scheduler, catalog
from test_encounters import visit_fixture
from faction_blessing import FactionBlessing, CAPSTONES, RULE

class FirstEgg(unittest.TestCase):
    def setUp(self):
        tmp=TemporaryDirectory();self.addCleanup(tmp.cleanup)
        self.path=Path(tmp.name)/'s.sqlite'
        self.s=Scheduler(self.path,catalog(),fixture=True);self.addCleanup(self.s.close)
        self.f=FactionBlessing(self.s,fixture=True)
    def scenario(self,realm,world,start,with_policy=True,complete=True):
        by={'articuno':('moraine','iceglass'),'zapdos':('reedglass','fulgar'),'moltres':('cinderline','blackglass')}[realm]
        party=[Participant(realm+'-one',10,realm),Participant(realm+'-two',10,realm)]
        visit_fixture(self.s,by[0],world,party,start)
        visit_fixture(self.s,by[1],world,party,start+10)
        a,b=[p.player for p in party];t=start+20
        run=self.s.open(CAPSTONES[realm],world,party,t,t+100,approved_policy=RULE if with_policy else None)
        for i,(phase,source) in enumerate((('prepare','server-spatial'),('test','server-mechanic'),('combine','server-mechanic'))):
            self.assertEqual(self.s.record(Proof(run+phase,run,a,phase,source,t+i),world,t+i),'advanced')
        self.assertTrue(self.s.bind_native_entity(run,run+'entity',world,t+3))
        self.assertEqual(self.s.record(Proof(run+'win',run,a,'guardian','native-victory',t+4,run+'entity',(a,b)),world,t+4),'advanced')
        self.assertIsNone(self.f.review_first(world,realm,t+4))
        self.assertEqual(self.s.record(Proof(run+'egg',run,a,'egg','server-ritual',t+5,participants=(a,b)),world,t+5),'advanced')
        self.assertEqual(self.s.record(Proof(run+'one',run,a,'return','server-spatial',t+6),world,t+6),'return-witnessed')
        self.assertIsNone(self.f.review_first(world,realm,t+6))
        if complete:
            self.assertEqual(self.s.record(Proof(run+'two',run,b,'return','server-spatial',t+7),world,t+7),'complete')
        return run,t+7
    def test_realm_world_separation_and_restart(self):
        for i,realm in enumerate(CAPSTONES):
            run,end=self.scenario(realm,'origins:world1',10+i*100)
            self.assertIsNone(self.f.review_first('origins:world1',realm,end-1))
            value=self.f.review_first('origins:world1',realm,end)
            self.assertEqual(value.run,run);self.assertEqual(len(value.members),2)
            self.assertEqual(self.f.review_first('origins:world1',realm,end+50),value)
            self.assertIsNone(self.f.review_first('origins:world1',realm,end-1))
            self.assertIsNone(self.f.review_first('origins:world2',realm,end))
            second=Scheduler(self.path,catalog(),fixture=True)
            try:self.assertEqual(FactionBlessing(second,fixture=True).review_first('origins:world1',realm,end),value)
            finally:second.close()
        self.assertEqual(self.s.db.execute('SELECT count(*) FROM faction_blessing_fixture').fetchone(),(3,))
    def test_concurrent_exact_first_egg_has_one_realm_receipt(self):
        run,end=self.scenario('zapdos','origins:contest',10)
        def worker(_):
            second=Scheduler(self.path,catalog(),fixture=True)
            try:return FactionBlessing(second,fixture=True).review_first('origins:contest','zapdos',end)
            finally:second.close()
        with ThreadPoolExecutor(max_workers=4) as pool:
            results=list(pool.map(worker,range(4)))
        self.assertEqual(len({r.receipt for r in results}),1)
        self.assertEqual(results[0].run,run)
        self.assertEqual(self.s.db.execute('SELECT count(*) FROM faction_blessing_fixture').fetchone(),(1,))

    def test_unapproved_completed_egg_never_achieves_blessing(self):
        run,end=self.scenario('articuno','origins:world1',10,with_policy=False)
        self.assertIsNone(self.f.review_first('origins:world1','articuno',end))
        with self.assertRaises(PermissionError):FactionBlessing(self.s)
        self.assertEqual(self.s.db.execute('SELECT count(*) FROM faction_blessing_fixture').fetchone(),(0,))

if __name__=='__main__':unittest.main()
