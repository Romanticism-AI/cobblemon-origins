"""Candidate native source shape and detached XP conservation, not player gameplay."""
from dataclasses import replace
from tempfile import TemporaryDirectory
from pathlib import Path
from uuid import UUID
from unittest import TestCase,main
import os
from hunt_progression import *
from hunt_progression import _ProjectionJournal

U=lambda n:UUID(int=n)

class Campaign(TestCase):
    @classmethod
    def setUpClass(cls):
        p=os.environ.get('ORIGINS_CANONICAL_CATALOG')
        if not p:raise __import__('unittest').SkipTest('exact catalog not supplied')
        cls.book=Book(Path(p).read_bytes())

    def player(self,realm='Articuno',xp=3,ms=(),points=2):
        return Profile(U(1),U(2),realm,2,xp,level(xp),points,3,True,True,ms)

    def evidence(self,p,index=1,level_=None,realm=None):
        realm=realm or p.realm;lv=level_ or p.level
        row=next(r for r in self.book.rows.values() if r['realm']==realm and r['level']==lv)
        b=Binding(U(index*100+1),U(index*100+2),str(p.world),realm,row['family'],row['species'],True)
        s=Start(U(index*100+3),p.owner,b,True)
        e=End(s.battle,p.owner,b.specimen,1,1,'VICTORY',True,True,True,True)
        return NativeHunt(s,e,b,lv,GEOMETRY,True,True,True,p.revision,U(99),U(index*100+4),True)

    def test_three_realms_exact_42_earned_and_milestone_gates(self):
        for realm in REALMS:
            p=self.player(realm);earned=0
            for i in range(1,43):
                if p.level in (3,6) and p.xp+1==XP[p.level]:
                    h=self.evidence(p,i);v=self.book.decide(p,h)
                    self.assertEqual(v.result,'MILESTONE_REQUIRED')
                    p=replace(p,milestones=MILESTONES[realm][:(1 if p.level==3 else 2)])
                h=self.evidence(p,i+100);v=self.book.decide(p,h)
                self.assertEqual(v.result,'EARNED');earned+=v.xp-p.xp
                p=replace(p,xp=v.xp,level=v.level,points=v.points,revision=v.revision)
            self.assertEqual((earned,p.xp,p.level,p.points),(42,45,10,9))
            self.assertEqual(self.book.decide(p,self.evidence(p,333)).result,'LEVEL_CAP')

    def test_refusal_matrix(self):
        p=self.player();h=self.evidence(p)
        for bad in (replace(p,survey_off=False),replace(p,first_service_paid=False),replace(p,class_id=True),replace(p,points=3),replace(p,xp=6,level=4)):
            with self.subTest(bad=bad),self.assertRaises(Refused):self.book.decide(bad,h)
        for bad in (replace(h,geometry='f'*64),replace(h,native_admitted_specimen=False),replace(h,native_profile_revision=4),replace(h,independently_verified=False),replace(h,receipt=h.start.battle),replace(h,observed_level=2),self.evidence(p,2,realm='Zapdos')):
            with self.subTest(bad=bad),self.assertRaises(Refused):self.book.decide(p,bad)
        for bad in (replace(h.end,result='CAPTURED'),replace(h.end,winner_count=2),replace(h.end,wild_unowned_original=False)):
            with self.assertRaises(ValueError):self.book.decide(p,replace(h,end=bad))
        self.assertEqual(self.book.decide(p,self.evidence(p,2,level_=1)).result,'LEVEL_RANGE')

    def test_restart_retains_single_claim_and_blocks_new_before_ack(self):
        p=self.player();h=self.evidence(p)
        with TemporaryDirectory() as td:
            path=Path(td)/'xp.sqlite';j=_ProjectionJournal(path,self.book,p.world)
            v,state=j.reserve(p,h);self.assertEqual((v.xp,state),(4,'HELD'));j.close()
            j=_ProjectionJournal(path,self.book,p.world)
            self.assertEqual(j.reserve(p,h),(v,state))
            for other in (self.evidence(p,9),replace(h,receipt=U(95)),replace(h,session=U(98))):
                with self.assertRaises(Refused):j.reserve(p,other)
            with self.assertRaises(PermissionError):j.acknowledge(p,h)
            self.assertEqual(j.db.execute('SELECT COUNT(*) FROM hunt_xp_claim').fetchone(),(1,))
            j.close()
            with self.assertRaises(Refused):_ProjectionJournal(path,self.book,U(17))
        with self.assertRaises(PermissionError):open_live()

    def test_separate_exact_late_stage(self):
        raw=Path(os.environ['ORIGINS_CANONICAL_CATALOG']).read_bytes()
        with self.assertRaises(Refused):Book(raw,late_stage=b'old or unreviewed')
        stage=os.environ.get('ORIGINS_LATE_STAGE')
        if not stage:self.skipTest('exact late staged artifact not supplied')
        latest=Book(raw,late_stage=Path(stage).read_bytes());self.assertEqual(latest.geometry,LATE_GEOMETRY)
        p=self.player();h=self.evidence(p)
        with self.assertRaises(Refused):latest.decide(p,h)
        current=replace(h,geometry=LATE_GEOMETRY,stage=latest.stage)
        with self.assertRaises(Refused):self.book.decide(p,current)
        self.assertEqual(latest.decide(p,current).xp,4)
        with TemporaryDirectory() as td:
            path=Path(td)/'xp.sqlite';j=_ProjectionJournal(path,self.book,p.world);j.close()
            with self.assertRaises(Refused):_ProjectionJournal(path,latest,p.world)
    def test_signed_current_commit_recovery_only_after_exact_projection(self):
        stage=os.environ.get('ORIGINS_LATE_STAGE')
        if not stage:self.skipTest('exact late staged artifact not supplied')
        raw=Path(os.environ['ORIGINS_CANONICAL_CATALOG']).read_bytes()
        book=Book(raw,late_stage=Path(stage).read_bytes());p=self.player()
        h=replace(self.evidence(p),geometry=LATE_GEOMETRY,stage=book.stage);key=bytes(range(32))
        with TemporaryDirectory() as td:
            path=Path(td)/'xp.sqlite';j=_ProjectionJournal(path,book,p.world)
            v,state=j.reserve(p,h);self.assertEqual(state,'HELD')
            wire='|'.join(map(str,('ORIGINS-HUNT-XP-COMMIT/1',LATE_GEOMETRY,h.receipt,p.world,p.owner,h.start.battle,h.binding.specimen,h.session,h.binding.encounter,
                h.binding.family,h.observed_level,1,p.class_id,v.revision,p.xp,p.level,p.points,v.xp,v.level,v.points,len(p.milestones),'0,0,0,0',v.result,'a'*64,book.stage)))
            mac=lambda w:hmac.digest(key,w.encode('ascii'),'sha256').hex()
            with self.assertRaises(Refused):j.reconcile_signed_current(wire,'a'*64,key)
            bad=wire.replace('|EARNED|','|LEVEL_RANGE|')
            with self.assertRaises(Refused):j.reconcile_signed_current(bad,mac(bad),key)
            self.assertEqual(j.reconcile_signed_current(wire,mac(wire),key),'ACKNOWLEDGED');j.close()
            j=_ProjectionJournal(path,book,p.world)
            self.assertEqual(j.reconcile_signed_current(wire,mac(wire),key),'ACKNOWLEDGED')
            bad=wire.replace('a'*64,'b'*64)
            with self.assertRaises(Refused):j.reconcile_signed_current(bad,mac(bad),key)
            p2=replace(p,xp=v.xp,level=v.level,points=v.points,revision=v.revision)
            h2=replace(self.evidence(p2,2),geometry=LATE_GEOMETRY,stage=book.stage)
            self.assertEqual(j.reserve(p2,h2)[0].xp,5);j.close()
    def test_all_planned_level_bands_have_choices(self):
        for realm in REALMS:
            for lv in range(3,10):
                rows=[r for r in self.book.rows.values() if r['realm']==realm and abs(r['level']-lv)<=1]
                self.assertGreaterEqual(len(rows),6)
                self.assertTrue(all(r['actualSpawnApproved'] is False for r in rows))

if __name__=='__main__':main()
