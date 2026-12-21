import hmac
from pathlib import Path
import tempfile
import unittest
from symmetric_guardian_reservation import DraftIssuer
from symmetric_guardian_review import ReviewInbox,FORMAT
from symmetric_guardian_fixture_promotion import FixturePromotion
from guardian_inbox import SCHEMA as OLD
from scheduler import Scheduler,catalog,Proof,PHASES,SOURCES
from canonical_party_admission import CanonicalPartyAdmission,Scope
from test_canonical_party_admission import WORLD,DEPLOY,KEY,packet,u,prereqs

class PromotionTests(unittest.TestCase):
    def ready(self,s,site='moraine'):
        prereqs(s,site)
        a=CanonicalPartyAdmission(s,KEY,{WORLD:Scope(DEPLOY,500,502)},fixture=True)
        self.assertTrue(a.register_scope(WORLD));status,g=a.admit(*packet(site),30,2000)
        self.assertEqual(status,'fixture-pair')
        for i in range(3):
            self.assertEqual(s.record(Proof(g.run+str(i),g.run,u(1),PHASES[i],SOURCES[i],30+i),WORLD,30+i),'advanced')
        self.assertTrue(s.bind_native_entity(g.run,u(103),WORLD,33))
        d=DraftIssuer(a,b'D'*32,fixture=True);self.assertIsNotNone(d.draft(g.run,u(101),u(102),u(103),u(104),u(105),u(106),34,2004))
        key=b'R'*32;review=ReviewInbox(s.db,key,b'D'*32,fixture=True)
        self.assertTrue(review.bind(g.run,WORLD,site,u(1),u(2),u(103),u(104),u(105),u(106),34))
        raw='\n'.join((FORMAT,g.run,WORLD,site,u(7),u(1),u(2),u(103),u(104),u(105),u(106),'35','4','5','attack','heal')).encode()
        self.assertEqual(review.ingest(raw,hmac.digest(key,raw,'sha256').hex(),36),'fixture-staged-only')
        return g.run,review
    def test_actual_canonical_capstone_egg_return_restart(self):
        with tempfile.TemporaryDirectory() as d:
            path=Path(d)/'actual.sqlite';s=Scheduler(path,catalog(),fixture=True)
            try:
                run,review=self.ready(s,'whiteout')
                with self.assertRaises(PermissionError):FixturePromotion(s,review)
                bridge=FixturePromotion(s,review,fixture=True)
                self.assertEqual(s.db.execute('SELECT stage,victory_event FROM runs WHERE id=?',(run,)).fetchone(),(3,None))
                self.assertEqual(bridge.promote(run,WORLD,36),'fixture-promoted')
                self.assertEqual(bridge.promote(run,WORLD,36),'repeat')
                self.assertEqual(s.db.execute('SELECT stage FROM runs WHERE id=?',(run,)).fetchone(),(4,))
                self.assertEqual(s.record(Proof('early-return',run,u(1),'return','server-spatial',37),WORLD,37),'rejected')
                self.assertEqual(s.record(Proof('solo-egg',run,u(1),'egg','server-ritual',37,participants=(u(1),)),WORLD,37),'rejected')
                self.assertEqual(s.record(Proof('both-egg',run,u(1),'egg','server-ritual',37,participants=(u(1),u(2))),WORLD,37),'advanced')
                self.assertEqual(s.record(Proof('first-return',run,u(1),'return','server-spatial',38),WORLD,38),'return-witnessed')
                self.assertEqual(s.leave(run,u(1),39),'unblocked')
                s.close();s=Scheduler(path,catalog(),fixture=True)
                review=ReviewInbox(s.db,b'R'*32,b'D'*32,fixture=True);bridge=FixturePromotion(s,review,fixture=True)
                self.assertEqual(bridge.promote(run,WORLD,40),'repeat')
                self.assertEqual(s.record(Proof('second-return',run,u(2),'return','server-spatial',40),WORLD,40),'complete')
                self.assertEqual(bridge.promote(run,WORLD,41),'repeat')
                self.assertEqual(s.db.execute('SELECT count(*) FROM milestone_clears WHERE run=?',(run,)).fetchone(),(2,))
                self.assertEqual(s.db.execute('SELECT count(*) FROM outbox').fetchone(),(0,))
                s.db.execute('DELETE FROM proofs WHERE id=?',('cobblemon:'+u(7),));s.db.commit()
                self.assertEqual(bridge.promote(run,WORLD,42),'conflict')
            finally:s.close()
    def test_partial_or_old_proof_or_faction_does_not_promote(self):
        with tempfile.TemporaryDirectory() as d:
            s=Scheduler(Path(d)/'actual.sqlite',catalog(),fixture=True)
            try:
                run,r=self.ready(s);bridge=FixturePromotion(s,r,fixture=True)
                s.db.execute("UPDATE runs SET policy='not-approved' WHERE id=?",(run,));s.db.commit()
                self.assertEqual(bridge.promote(run,WORLD,36),'rejected')
                s.db.execute('UPDATE runs SET policy=NULL WHERE id=?',(run,));s.db.commit()
                s.db.executescript(OLD)
                s.db.execute('INSERT INTO native_guardian_inbox VALUES(?,?,?,?,1)',(run,'cobblemon:'+u(7),'x',b'old'));s.db.commit()
                self.assertEqual(bridge.promote(run,WORLD,36),'conflict')
                s.db.execute('DELETE FROM native_guardian_inbox');s.db.execute('UPDATE roster SET present=0 WHERE run=? AND player=?',(run,u(2)));s.db.commit()
                self.assertEqual(bridge.promote(run,WORLD,36),'rejected')
                self.assertEqual(s.db.execute('SELECT stage,victory_event FROM runs WHERE id=?',(run,)).fetchone(),(3,None))
                self.assertEqual(s.db.execute('SELECT count(*) FROM outbox').fetchone(),(0,))
            finally:s.close()
if __name__=='__main__':unittest.main()
