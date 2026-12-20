"""Verify exact archived optional altar geometry (never a gameplay whitelist)."""
from gzip import decompress
import json
import os
from pathlib import Path
import unittest
from zipfile import ZipFile

from capstone_altar_proposals import MASK,THUNDERHEAD,WHITEOUT,check,design,digest,pinned,read,sparse


@unittest.skipUnless(os.getenv('CAPSTONE_ALTAR_ARTIFACTS'),'Needs exact review input archive directory')
class CapstoneAltarProposals(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        inputs=Path(os.environ['CAPSTONE_ALTAR_INPUTS'])
        artifacts=Path(os.environ['CAPSTONE_ALTAR_ARTIFACTS'])
        b=inputs/'terrain'/'dungeons'
        m=decompress(pinned((inputs/'terrain'/'continent'/'Continental-Masks.json.gz').read_bytes(),MASK))
        scope=sparse.parse_masks(json.loads(m))
        cls.cases=[]
        for l,prior,f,jobs,wall in (
            (WHITEOUT,'whiteout-frost-vigil-wing.zip','Whiteout-Roost-L10-Proof.json',
             ('whiteout_l10a.json','whiteout_l10b.json'),(-612,163,-2254)),
            (THUNDERHEAD,'thunderhead-split-crown-v3.zip','Thunderhead-Array-L10-Proof.json',
             ('Thunderhead-Array-L10-Sparse-Job.json',),(1915,139,-925)),
        ):
            room=b/l.site
            proof=json.loads(pinned((room/f).read_bytes(),l.proof))
            with ZipFile(artifacts/prior) as z:
                _,old=read(pinned(z.read(l.region),l.prior_region),l.region_coords)
            owned=set()
            for f,pin in zip(jobs,l.jobs,strict=True):
                _,parts=sparse.parse_job(json.loads(pinned((room/f).read_bytes(),pin)),digest(m),scope)
                owned.update((c.cx*16+x,c.cz*16+z) for c in parts for x,_,z in c.cells)
            cls.cases.append((l,old,design(l,old),owned,proof,wall))

    def test_existing_controls_and_owners_keep_real_safe_routes(self):
        for l,old,art,owned,proof,_ in self.cases:
            with self.subTest(l.site):
                r=check(l,old,art,owned,proof)
                self.assertEqual([27,27],[s['actualFirstHitRays'] for s in r['ownerWitnesses']])
                self.assertEqual(l.target,r['markedInertTarget'])

    def test_an_actual_occluding_block_is_refused(self):
        for l,old,art,owned,proof,wall in self.cases:
            with self.subTest(l.site):
                self.assertNotIn(wall,old)
                with self.assertRaisesRegex(ValueError,'first hit the marked surface'):
                    check(l,old|{wall:'basalt'},art,owned,proof)

    def test_original_support_cannot_be_replaced(self):
        for l,old,art,owned,proof,_ in self.cases:
            with self.subTest(l.site):
                x,y,z=l.pads[0]
                with self.assertRaisesRegex(ValueError,'existing block'):
                    check(l,old,art|{(x,y-1,z):'basalt'},owned,proof)

    def test_new_marked_surface_must_not_change_material_or_position(self):
        for l,old,art,owned,proof,_ in self.cases:
            with self.subTest(l.site):
                with self.assertRaisesRegex(ValueError,'inert marked target'):
                    check(l,old,art|{l.target:'basalt'},owned,proof)

if __name__=='__main__':
    unittest.main()
