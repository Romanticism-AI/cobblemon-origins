"""Exact whole-map fixtures: only run actual archive lane when inputs exist."""
import hashlib
import hmac
import os
from pathlib import Path
import tempfile
import unittest
from symmetric_guardian_reservation import DraftIssuer,FullMapDraftIssuer
from symmetric_guardian_review import ReviewInbox,FullMapReviewInbox,FULL_REVIEW_FORMAT,FULL_MAPS,FORMAT,full_scope
from scheduler import Scheduler,catalog,Proof,PHASES,SOURCES
from canonical_party_admission import CanonicalPartyAdmission,Scope
from test_canonical_party_admission import WORLD,DEPLOY,KEY,packet,u,prereqs
from symmetric_guardian_fixture_promotion import FixturePromotion

ROOT=Path(__file__).resolve().parents[2]/'encounters/native_pair'
V1=os.environ.get('ORIGINS_SYMMETRIC_FULL_V1')
V3=os.environ.get('ORIGINS_SYMMETRIC_FULL_V3')
PHYSICAL=os.environ.get('ORIGINS_SYMMETRIC_FULL_V3_PHYSICAL')
STARTERS=os.environ.get('ORIGINS_SYMMETRIC_FULL_V3_STARTERS')
class FullScopeTests(unittest.TestCase):
    def test_exact_manifest_pins_distinct(self):
        for version,(m,pin) in FULL_MAPS.items():
            self.assertEqual(hashlib.sha256((ROOT/f'guardian_multi_arenas-full-{version.lower()}.json').read_bytes()).hexdigest(),pin)
        self.assertEqual(len(set(FULL_MAPS.values())),4)
    @unittest.skipUnless(V1 and V3,'actual full map source archives unavailable')
    def test_actual_full_archives_signed_draft_review_key_and_map_isolation(self):
        archives={'V1':Path(V1),'V3':Path(V3)}
        if PHYSICAL:archives['V3-PHYSICAL']=Path(PHYSICAL)
        if STARTERS:archives['V3-PHYSICAL-STARTERS']=Path(STARTERS)
        paths={version:ROOT/f'guardian_multi_arenas-full-{version.lower()}.json' for version in FULL_MAPS}
        pairs=[('V1','V3'),('V3','V1')]
        if PHYSICAL:pairs.extend([('V3-PHYSICAL','V1'),('V3-PHYSICAL','V3')])
        if STARTERS:pairs.append(('V3-PHYSICAL-STARTERS','V3'))
        if STARTERS and PHYSICAL:pairs.append(('V3-PHYSICAL-STARTERS','V3-PHYSICAL'))
        for version,other in pairs:
            with self.subTest(version=version),tempfile.TemporaryDirectory() as tmp:
                path=Path(tmp)/'actual.sqlite';s=Scheduler(path,catalog(),fixture=True)
                site={'V1':'moraine','V3':'whiteout','V3-PHYSICAL':'ashencrown','V3-PHYSICAL-STARTERS':'thunderhead'}[version]
                try:
                    a=CanonicalPartyAdmission(s,KEY,{WORLD:Scope(DEPLOY,500,502)},fixture=True)
                    self.assertTrue(a.register_scope(WORLD));prereqs(s,site);status,g=a.admit(*packet(site),30,2000)
                    self.assertEqual(status,'fixture-pair')
                    for i in range(3):
                        self.assertEqual(s.record(Proof(g.run+str(i),g.run,u(1),PHASES[i],SOURCES[i],30+i),WORLD,30+i),'advanced')
                    self.assertTrue(s.bind_native_entity(g.run,u(103),WORLD,33))
                    draft_key={'V1':b'1','V3':b'3','V3-PHYSICAL':b'P','V3-PHYSICAL-STARTERS':b'S'}[version]*32
                    review_key={'V1':b'A','V3':b'B','V3-PHYSICAL':b'E','V3-PHYSICAL-STARTERS':b'H'}[version]*32
                    with self.assertRaises(ValueError):FullMapDraftIssuer(a,draft_key,version,archives[other],paths[version],fixture=True)
                    with self.assertRaises(ValueError):FullMapDraftIssuer(a,draft_key,version,archives[version],paths[other],fixture=True)
                    d=FullMapDraftIssuer(a,draft_key,version,archives[version],paths[version],fixture=True)
                    with self.assertRaises(ValueError):DraftIssuer(a,draft_key,fixture=True)
                    with self.assertRaises(ValueError):FullMapDraftIssuer(a,draft_key,other,archives[other],paths[other],fixture=True)
                    independent=FullMapDraftIssuer(a,b'Z'*32,other,archives[other],paths[other],fixture=True)
                    args=(g.run,u(101),u(102),u(103),u(104),u(105),u(106),34,2004)
                    payload,mac=d.draft(*args);self.assertEqual(tuple(payload.decode().split('\n')[-3:-1]),FULL_MAPS[version])
                    self.assertEqual(hmac.digest(draft_key,payload,'sha256').hex(),mac)
                    self.assertEqual(d.draft(*args),(payload,mac));self.assertIsNone(independent.draft(*args))
                    other_review=FullMapReviewInbox(s.db,b'Y'*32,b'Z'*32,other,archives[other],paths[other],fixture=True)
                    with self.assertRaises(ValueError):FullMapReviewInbox(s.db,b'Y'*32,draft_key,version,archives[version],paths[version],fixture=True)
                    inbox=FullMapReviewInbox(s.db,review_key,draft_key,version,archives[version],paths[version],fixture=True)
                    with self.assertRaises(ValueError):FullMapReviewInbox(s.db,review_key,b'Z'*32,other,archives[other],paths[other],fixture=True)
                    with self.assertRaises(ValueError):FullMapReviewInbox(s.db,b'X'*32,b'Z'*32,version,archives[version],paths[version],fixture=True)
                    binding=(g.run,WORLD,site,u(1),u(2),u(103),u(104),u(105),u(106),34)
                    self.assertFalse(other_review.bind(*binding));self.assertTrue(inbox.bind(*binding))
                    room_draft=DraftIssuer(a,b'R'*32,fixture=True)
                    self.assertIsNone(room_draft.draft(*args))
                    room_review=ReviewInbox(s.db,b'Q'*32,b'R'*32,fixture=True)
                    self.assertFalse(room_review.bind(*binding))
                    fields=(g.run,WORLD,site,u(7),u(1),u(2),u(103),u(104),u(105),u(106),'35','4','5','attack','heal')
                    def sign(raw,key):return hmac.digest(key,raw,'sha256').hex()
                    raw='\n'.join((FULL_REVIEW_FORMAT,*fields,*FULL_MAPS[version])).encode()
                    wrong='\n'.join((FULL_REVIEW_FORMAT,*fields,*FULL_MAPS[other])).encode()
                    legacy='\n'.join((FORMAT,*fields)).encode()
                    self.assertEqual(inbox.ingest(wrong,sign(wrong,review_key),36),'rejected')
                    self.assertEqual(inbox.ingest(legacy,sign(legacy,review_key),36),'rejected')
                    self.assertEqual(other_review.ingest(raw,sign(raw,b'Y'*32),36),'rejected')
                    self.assertEqual(inbox.ingest(raw,sign(raw,review_key),36),'fixture-staged-only')
                    self.assertEqual(inbox.ingest(raw,sign(raw,review_key),36),'repeat')
                    self.assertEqual(s.db.execute('SELECT stage,victory_event FROM runs WHERE id=?',(g.run,)).fetchone(),(3,None))
                    self.assertEqual(s.db.execute('SELECT count(*) FROM outbox').fetchone(),(0,))
                    promotion=FixturePromotion(s,inbox,fixture=True)
                    self.assertEqual(promotion.promote(g.run,WORLD,36),'fixture-promoted')
                    self.assertEqual(promotion.promote(g.run,WORLD,36),'repeat')
                    if site!='moraine':
                        self.assertEqual(s.record(Proof('early-return',g.run,u(1),'return','server-spatial',37),WORLD,37),'rejected')
                        self.assertEqual(s.record(Proof('one-egg',g.run,u(1),'egg','server-ritual',37,participants=(u(1),)),WORLD,37),'rejected')
                        self.assertEqual(s.record(Proof('pair-egg',g.run,u(1),'egg','server-ritual',37,participants=(u(1),u(2))),WORLD,37),'advanced')
                    self.assertEqual(s.record(Proof('first-return',g.run,u(1),'return','server-spatial',38),WORLD,38),'return-witnessed')
                    s.close();s=Scheduler(path,catalog(),fixture=True)
                    inbox=FullMapReviewInbox(s.db,review_key,draft_key,version,archives[version],paths[version],fixture=True)
                    promotion=FixturePromotion(s,inbox,fixture=True)
                    self.assertEqual(promotion.promote(g.run,WORLD,39),'repeat')
                    self.assertEqual(s.record(Proof('second-return',g.run,u(2),'return','server-spatial',40),WORLD,40),'complete')
                    self.assertEqual(promotion.promote(g.run,WORLD,41),'repeat')
                    self.assertEqual(s.db.execute('SELECT count(*) FROM milestone_clears WHERE run=?',(g.run,)).fetchone(),(2,))
                    self.assertEqual(s.db.execute('SELECT count(*) FROM outbox').fetchone(),(0,))
                finally:s.close()
if __name__=='__main__':unittest.main()
