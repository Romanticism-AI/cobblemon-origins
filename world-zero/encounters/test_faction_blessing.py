from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from concurrent.futures import ThreadPoolExecutor
from scheduler import Participant, Proof, Scheduler, catalog
from test_encounters import visit_fixture
from ownership_gate import OwnershipGate, OwnershipProof
from reward_mailbox import Mailbox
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

    def test_reopened_pre_egg_return_never_creates_faction_or_personal_reward(self):
        world,realm='origins:retained','articuno'
        run,end=self.scenario(realm,world,10)
        # Emulate a retained early-ledger return whose event remains linked,
        # but which was recorded before this attempt's actual egg gate.
        with self.s.db:
            self.s.db.execute('UPDATE return_witness SET observed=? WHERE run=?',(end-3,run))
        second=Scheduler(self.path,catalog(),fixture=True)
        try:
            own=OwnershipGate(second,{(world,realm,RULE)})
            p=OwnershipProof('retained-owner',world,realm,'fixture:faction',run,run+'egg',RULE)
            self.assertIsNone(FactionBlessing(second,fixture=True).review_first(world,realm,end))
            self.assertEqual(own.claim(p),'rejected')
            self.assertEqual(Mailbox(second,{(world,'whiteout',RULE):(('fixture:marker',1),)},fixture=True).dispatch(end),())
            self.assertEqual(second.db.execute('SELECT count(*) FROM boon_entitlement').fetchone(),(0,))
        finally:second.close()

    def test_old_receipts_stay_identical_but_wrong_attempt_epoch_is_hidden_after_restart(self):
        world,realm='origins:season-one','moltres'
        run,end=self.scenario(realm,world,10)
        faction=OwnershipGate(self.s,{(world,realm,RULE)})
        p=OwnershipProof('old-owner',world,realm,'fixture:faction',run,run+'egg',RULE)
        old=self.f.review_first(world,realm,end)
        self.assertIsNotNone(old)
        self.assertEqual(faction.claim(p),'settled')
        mail=Mailbox(self.s,{(world,'ashencrown',RULE):(('fixture:marker',1),)},fixture=True)
        good=mail.dispatch(end)
        self.assertEqual(len(good),2)
        previous=faction.entitlement(world,realm,p.faction)
        self.assertIsNotNone(previous)
        with self.s.db:
            self.s.db.execute('UPDATE proofs SET run=? WHERE id=?',('other-attempt',run+'egg'))
        second=Scheduler(self.path,catalog(),fixture=True)
        try:
            review=FactionBlessing(second,fixture=True)
            own=OwnershipGate(second,{(world,realm,RULE)})
            self.assertIsNone(review.review_first(world,realm,end))
            self.assertIsNone(own.entitlement(world,realm,p.faction))
            self.assertEqual(own.claim(p),'rejected')
            self.assertEqual(second.db.execute('SELECT receipt FROM faction_blessing_fixture').fetchone(),(old.receipt,))
            self.assertEqual(second.db.execute('SELECT receipt FROM boon_entitlement').fetchone(),(previous[0],))
            new_mail=Mailbox(second,{(world,'ashencrown',RULE):(('fixture:marker',1),)},fixture=True)
            self.assertEqual(new_mail.dispatch(end+1),())
            self.assertEqual(tuple(new_mail.mail(m.owner,world)[0] for m in good),good)
        finally:second.close()
        with self.s.db:
            self.s.db.execute('UPDATE proofs SET run=? WHERE id=?',(run,run+'egg'))
        self.assertEqual(self.f.review_first(world,realm,end),old)
        self.assertEqual(faction.entitlement(world,realm,p.faction),previous)
        self.assertEqual(faction.claim(p),'repeat')

if __name__=='__main__':unittest.main()
