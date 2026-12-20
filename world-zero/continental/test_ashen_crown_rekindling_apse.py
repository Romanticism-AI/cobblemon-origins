"""Test historical Ashen Crown native controls, dry escape, and scenery failures."""
import json
import os
from pathlib import Path
import unittest
from zipfile import ZipFile

from ashen_crown_rekindling_apse import DAIS,NATIVE,RC,REGION,SEATS,check,design,pinned,read,signed_job


@unittest.skipUnless(os.getenv('ASHEN_APSE_NATIVE_TEST'), 'Needs exact Ashen Crown archive')
class NativeAshenApse(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        b=Path(os.environ['ASHEN_APSE_NATIVE_TEST'])
        with ZipFile(b/'ORIGINS-Late-Three-Realm-Review-DO-NOT-INSTALL.zip') as z:
            _,cls.old=read(pinned(z.read(REGION),NATIVE),RC)
        cls.proof=json.loads((b/'terrain'/'dungeons'/'ashencrown'/'Ashen-Crown-L10-Proof.json').read_text())
        cls.art=design(cls.old)
        job=b/'terrain'/'dungeons'/'ashencrown'/'Ashen-Crown-L10-Sparse-Job.json'
        mask=b/'terrain'/'continent'/'Continental-Masks.json.gz'
        cls.columns={k[::2] for k in signed_job(job,mask)}

    def test_routes_bearings_and_dais_first_hits_are_unchanged(self):
        p=check(self.old,self.art,self.proof,self.columns)
        self.assertTrue(p['oldMovementEdgesIdentical'])
        self.assertEqual(3,p['unchangedCalciteDaisFirstHits'])
        self.assertEqual({str(i):t for i,(_,_,t,_) in SEATS.items() if t},p['traverseFirstHits'])

    def test_no_old_solid_dais_replacement(self):
        with self.assertRaisesRegex(ValueError,'original native block'):
            check(self.old,self.art|{DAIS:'obsidian'},self.proof,self.columns)

    def test_guarded_air_above_empty_plinth(self):
        x,y,z=DAIS
        with self.assertRaisesRegex(ValueError,'old dais'):
            check(self.old,self.art|{(x,y+1,z):'obsidian'},self.proof,self.columns)

    def test_no_unsupported_roof(self):
        old=dict(self.old)
        del old[203,170,2147]
        with self.assertRaisesRegex(ValueError,'Original roof'):
            design(old)

    def test_refuses_historical_bearing_material_change(self):
        old=dict(self.old)
        old[SEATS[1][2]]='basalt'
        with self.assertRaisesRegex(ValueError,'bearing first-hit'):
            check(old,self.art,self.proof,self.columns)

if __name__=='__main__':
    unittest.main()
