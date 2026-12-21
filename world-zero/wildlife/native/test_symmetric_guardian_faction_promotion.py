import hmac
import os
from pathlib import Path
import tempfile
import unittest
from symmetric_guardian_reservation import DraftIssuer,FullMapDraftIssuer
from symmetric_guardian_review import ReviewInbox,FullMapReviewInbox,FORMAT,FULL_REVIEW_FORMAT,FULL_MAPS
from symmetric_guardian_fixture_promotion import FixturePromotion
from scheduler import Scheduler,catalog,Proof,PHASES,SOURCES
from canonical_party_admission import CanonicalPartyAdmission,Scope
from shared_faction_authority import SharedRealmAuthority,POLICY,FORMAT as FACTION_FORMAT
from test_canonical_party_admission import WORLD,DEPLOY,KEY,FKEY,FACTION,OWNERS,packet,u,prereqs

ROOT=Path(__file__).resolve().parents[2]/'encounters/native_pair'
ARCHIVE=os.environ.get('ORIGINS_SYMMETRIC_FULL_V1')
PHYSICAL=os.environ.get('ORIGINS_SYMMETRIC_FULL_V3_PHYSICAL')
STARTERS=os.environ.get('ORIGINS_SYMMETRIC_FULL_V3_STARTERS')
class FactionPromotion(unittest.TestCase):
    def exercise(self,version=None):
        full=version is not None
        archive={"V1":ARCHIVE,"V3-PHYSICAL":PHYSICAL,"V3-PHYSICAL-STARTERS":STARTERS}.get(version)
        manifest=ROOT/f"guardian_multi_arenas-full-{version.lower()}.json" if full else None
        with tempfile.TemporaryDirectory() as d:
            path=Path(d)/'realm.sqlite';s=Scheduler(path,catalog(),fixture=True)
            scope={(WORLD,'articuno'):DEPLOY}
            def review_for(db):
                return FullMapReviewInbox(db,b'R'*32,b'D'*32,version,Path(archive),manifest,fixture=True) if full                     else ReviewInbox(db,b'R'*32,b'D'*32,fixture=True)
            try:
                prereqs(s,'whiteout')
                f=SharedRealmAuthority(s,FKEY,scope,fixture=True);self.assertTrue(f.register_scope(WORLD,'articuno'))
                a=CanonicalPartyAdmission(s,KEY,{WORLD:Scope(DEPLOY,500,502,True)},fixture=True,faction_authority=f)
                self.assertTrue(a.register_scope(WORLD))
                status,p=a.admit(*packet('whiteout',policy=POLICY,faction=FACTION),30,2000)
                self.assertEqual(status,'pending-faction');self.assertIsNone(a.resolve(WORLD,500,30,2000))
                original='\n'.join((FACTION_FORMAT,DEPLOY,WORLD,'articuno',p.run,FACTION,','.join(OWNERS),'30',u(81),POLICY)).encode()
                mac=hmac.digest(FKEY,original,'sha256').hex()
                self.assertEqual(f.bind_original(original,mac,30),'fixture-bound');g=a.resolve(WORLD,500,30,2000)
                self.assertIsNotNone(g)
                for i in range(3):
                    self.assertEqual(s.record(Proof(g.run+str(i),g.run,u(1),PHASES[i],SOURCES[i],30+i),WORLD,30+i),'advanced')
                self.assertTrue(s.bind_native_entity(g.run,u(103),WORLD,33))
                args=(g.run,u(101),u(102),u(103),u(104),u(105),u(106),34,2004)
                if full:
                    self.assertIsNone(FullMapDraftIssuer(a,b'D'*32,version,Path(archive),manifest,fixture=True).draft(*args))
                    draft=FullMapDraftIssuer(a,b'D'*32,version,Path(archive),manifest,fixture=True,faction_authority=f)
                else:
                    self.assertIsNone(DraftIssuer(a,b'D'*32,fixture=True).draft(*args))
                    draft=DraftIssuer(a,b'D'*32,fixture=True,faction_authority=f)
                self.assertIsNotNone(draft.draft(*args))
                review=review_for(s.db)
                self.assertTrue(review.bind(g.run,WORLD,'whiteout',u(1),u(2),u(103),u(104),u(105),u(106),34))
                fields=(g.run,WORLD,'whiteout',u(7),u(1),u(2),u(103),u(104),u(105),u(106),'35','4','5','attack','heal')
                raw='\n'.join((FULL_REVIEW_FORMAT,*fields,*FULL_MAPS[version]) if full else (FORMAT,*fields)).encode()
                self.assertEqual(review.ingest(raw,hmac.digest(b'R'*32,raw,'sha256').hex(),36),'fixture-staged-only')
                self.assertEqual(FixturePromotion(s,review,fixture=True).promote(g.run,WORLD,36),'rejected')
                promotion=FixturePromotion(s,review,fixture=True,faction_authority=f)
                s.db.execute('UPDATE realm_faction_original_binding SET mac=? WHERE run=?',('0'*64,g.run));s.db.commit()
                self.assertEqual(promotion.promote(g.run,WORLD,36),'rejected')
                s.db.execute('UPDATE realm_faction_original_binding SET mac=? WHERE run=?',(mac,g.run));s.db.commit()
                self.assertEqual(promotion.promote(g.run,WORLD,36),'fixture-promoted')
                self.assertIsNone(f.review_first(WORLD,'articuno',36))
                self.assertEqual(s.record(Proof('pair-egg',g.run,u(1),'egg','server-ritual',37,participants=OWNERS),WORLD,37),'advanced')
                self.assertEqual(s.record(Proof('first-return',g.run,u(1),'return','server-spatial',38),WORLD,38),'return-witnessed')
                self.assertIsNone(f.review_first(WORLD,'articuno',38))
                self.assertEqual(s.record(Proof('second-return',g.run,u(2),'return','server-spatial',39),WORLD,39),'complete')
                # Promotion and returns create no faction ownership by themselves.
                for table in ('realm_ownership','boon_entitlement','faction_blessing_fixture','outbox'):
                    self.assertEqual(s.db.execute(f'SELECT count(*) FROM {table}').fetchone(),(0,))
                entitlement=f.review_first(WORLD,'articuno',40)
                self.assertIsNotNone(entitlement);self.assertEqual((entitlement.run,entitlement.faction),(g.run,FACTION))
                s.close();s=Scheduler(path,catalog(),fixture=True)
                review=review_for(s.db);f=SharedRealmAuthority(s,FKEY,scope,fixture=True)
                self.assertEqual(FixturePromotion(s,review,fixture=True,faction_authority=f).promote(g.run,WORLD,41),'repeat')
                self.assertEqual(f.review_first(WORLD,'articuno',41),entitlement)
                self.assertEqual(f.entitlement(WORLD,'articuno',FACTION,41),entitlement)
                self.assertIsNone(f.entitlement(WORLD,'articuno',u(999),41))
                for table in ('realm_ownership','boon_entitlement','faction_blessing_fixture'):
                    self.assertEqual(s.db.execute(f'SELECT count(*) FROM {table}').fetchone(),(1,))
                self.assertEqual(s.db.execute('SELECT count(*) FROM outbox').fetchone(),(0,))
            finally:s.close()
    def test_room_signed_faction_promotion(self):self.exercise()
    @unittest.skipUnless(ARCHIVE,'explicit full archive unavailable')
    def test_full_v1_signed_faction_promotion(self):self.exercise("V1")
    @unittest.skipUnless(PHYSICAL,"explicit physical full archive unavailable")
    def test_full_v3_physical_signed_faction_promotion(self):self.exercise("V3-PHYSICAL")
    @unittest.skipUnless(STARTERS,"explicit starter-restored full archive unavailable")
    def test_full_v3_starters_signed_faction_promotion(self):self.exercise("V3-PHYSICAL-STARTERS")
if __name__=='__main__':unittest.main()
