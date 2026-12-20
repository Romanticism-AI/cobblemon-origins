"""Exercise deferred-wear/XP integrated Windfold on exact current archive conditions."""
import os
from io import BytesIO
from pathlib import Path
from zipfile import ZipFile
import unittest

from test_windfold_stormfern_lease import Scores
import windfold_stormfern_lease as w


class ScopedWindfold(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.terrain=Path(os.environ['ORIGINS_WINDFOLD_SURVEY_ZIP'])
        cls.stock=Path(os.environ['ORIGINS_CANONICAL_STORMFERN']).read_bytes()
        cls.scoped=Path(os.environ['ORIGINS_SCOPED_STORMFERN']).read_bytes()
        cls.survey=(w.WORLD/'qa/evidence/Windfold-Stormfern-Survey-Offline.json').read_bytes()
        cls.f=w.build(cls.scoped,cls.terrain,cls.survey,scoped=True)

    def scores(self):
        s=Scores(self.f)
        s.set('#armed','owpg_g2',1)
        return s

    def test_preserves_stock_hash_and_exact_scoped_separate_replacement(self):
        old=w.bundle(self.stock,self.terrain,self.survey)
        self.assertEqual(w.sha(old),'31501cdd433ec5f739a70bf724336a590b3f41a7d32ae0fccaed7fc8a057ae3f')
        new=w.bundle(self.scoped,self.terrain,self.survey,scoped=True)
        self.assertEqual(w.sha(new),'618fa4f0ad6f0752477deb6c3ce3f633c2123f6a1e69467d781c9779a312d454')
        self.assertEqual(new,w.bundle(self.scoped,self.terrain,self.survey,scoped=True))
        for blob,mode in ((self.scoped,False),(self.stock,True),(self.scoped+b' ',True),(new,True)):
            with self.assertRaises(ValueError):w.bundle(blob,self.terrain,self.survey,scoped=mode)
        with ZipFile(BytesIO(self.scoped)) as z:
            for k in ('wear','tick','operator/profession_arm','operator/profession_disarm',
                      'profession/derive','profession/add','profession/final','profession/announce',
                      'deliver/1','deliver/2','deliver/3','plant/overworld','service/apply'):
                member=w.P+k+'.mcfunction'
                self.assertEqual(z.read(member),self.f[member].encode())

    def test_shared_no_partial_wear_receipt_on_each_alias_original_reopen(self):
        for pool,*_ in w.SITES:
            with self.subTest(pool=pool):
                s=self.scores(); h='#sf_'+pool
                s.click('alice',pool,100,True)
                s.click('bob',pool,108,False)
                s.click('alice',pool,108,False)
                s.click('alice',pool,108,True)
                self.assertEqual((s.get('alice','owrh_uses2'),s.get('bob','owrh_uses2'),s.get(h,'owxsf_hits')),(12,12,2))
                self.assertIsNone(s.get('alice','owpg_x2'))
                s.space=False
                s.click('alice',pool,116,True)
                self.assertEqual((s.get('alice','owrh_uses2'),s.get(h,'owxsf_ready')),(12,0))
                self.assertIsNone(s.get('alice','owpg_x2'))
                s.space=True
                s.click('alice',pool,117,True)
                self.assertEqual(s.output,[('alice',3)])
                self.assertEqual((s.get('alice','owrh_uses2'),s.get('alice','owpg_x2'),s.get(h,'owxsf_ready')),(9,5,617))
                s.run('profession/award')  # no paid latch despite previous successful output
                self.assertEqual(s.get('alice','owpg_x2'),5)
                s.click('bob',pool,616,False)
                self.assertEqual(s.get('bob','owrh_uses2'),12)
                for t in (617,625,633):
                    s.click('bob',pool,t,False)
                self.assertEqual(s.output,[('alice',3),('bob',3)])
                self.assertEqual((s.get('bob','owrh_uses2'),s.get('bob','owpg_x2'),s.get(h,'owxsf_ready')),(9,5,1133))

    def test_deferred_budget_and_inactive_xp_cannot_be_replayed(self):
        s=self.scores(); pool='bank'
        s.set('alice','owrh_uses2',2)
        s.click('alice',pool,100,True)
        self.assertEqual((s.get('alice','owrh_uses2'),s.get('#sf_bank','owxsf_owner')),(2,0))
        s.set('alice','owrh_uses2',3);s.set('#armed','owpg_g2',0)
        for t in (101,109,117):
            s.click('alice',pool,t,True)
        self.assertEqual(s.output,[('alice',3)])
        self.assertEqual(s.get('alice','owrh_uses2'),0)
        self.assertIsNone(s.get('alice','owpg_x2'))
        self.assertIsNone(s.get('alice',w.PAID))
        s.set('#armed','owpg_g2',1);s.run('profession/award')
        self.assertIsNone(s.get('alice','owpg_x2'))

    def test_original_partial_load_retained_and_alias_expired_without_losing_depletion(self):
        s=self.scores(); p='clay'; h='#sf_'+p
        s.click('alice',p,100,False)
        s.data.pop((h,'owwf_origin'))  # existing scoped provider before the optional replacement
        s.run('load')
        self.assertEqual((s.get(h,'owxsf_owner'),s.get(h,'owwf_origin'),s.get(h,'owxsf_hits')),(11,1,1))
        self.assertEqual(s.get('#armed','owpg_g2'),0)
        s.set('#armed','owxsf_gate',1);s.set('#windfold','owwf_gate',1);s.set('#armed','owpg_g2',1)
        s.click('bob',p,200,True)
        self.assertEqual((s.get(h,'owxsf_owner'),s.get(h,'owwf_origin'),s.get(h,'owxsf_hits')),(22,2,1))
        s.set('bob',w.PAID,1)
        s.set(h,'owxsf_ready',900)  # regression canary; reset only aliases' ownership
        s.run('load')
        self.assertEqual((s.get(h,'owxsf_owner'),s.get(h,'owwf_origin'),s.get(h,'owxsf_hits'),s.get(h,'owxsf_ready')),(0,0,0,900))
        self.assertEqual(s.get('bob','owrh_uses2'),12)
        self.assertIsNone(s.get('bob',w.PAID))

    def test_held_cut_prechecks_budget_again_after_other_pool_paid(self):
        s=self.scores(); s.set('alice','owrh_uses2',3);s.set('alice','owpg_x2',718)
        for t in (100,108):
            s.click('alice','shelf',t,False)
        for t in (116,124,132):
            s.click('alice','bank',t,True)
        self.assertEqual((s.get('alice','owrh_uses2'),s.get('alice','owpg_x2')),(0,720))
        s.click('alice','shelf',140,False)
        self.assertEqual(s.output,[('alice',3)])
        self.assertEqual(s.get('#sf_shelf','owxsf_ready'),0)
        self.assertEqual(s.get('#sf_shelf','owxsf_hits'),2)
        s.click('bob','shelf',208,True)
        self.assertEqual(s.get('#sf_shelf','owxsf_owner'),22)
        self.assertEqual(s.get('bob','owrh_uses2'),12)


if __name__=='__main__':unittest.main()
