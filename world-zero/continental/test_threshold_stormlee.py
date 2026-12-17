from pathlib import Path
import gzip
import json
import sys
import unittest

import continental as geo
from threshold_stormlee import BOUNDARY, COURT_SPAWN, END, MASK_SHA, build, digest, lab

FILES=[Path(x) for x in sys.argv[1:]]
sys.argv=sys.argv[:1]

class CheckStormlee(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        if len(FILES)!=5:
            raise unittest.SkipTest('Supply mask, neutral folder, Redwater folder, freight folder, court job')
        packed=FILES[0].read_bytes()
        cls.raw=gzip.decompress(packed) if packed[:2]==b'\x1f\x8b' else packed
        cls.result=build(cls.raw,*FILES[1:])

    def test_attaches_to_real_court_with_bidirectional_dry_walk(self):
        mask,job,bands,r=self.result
        self.assertEqual(digest(self.raw),MASK_SHA)
        self.assertEqual(r['target'],END)
        self.assertEqual(r['ownership_transition'],BOUNDARY)
        self.assertEqual(r['steps'],1259)
        self.assertEqual(r['reverse_steps'],r['steps'])
        self.assertEqual(r['court_spawn'],COURT_SPAWN)
        self.assertEqual(r['steps_to_court'],1299)
        self.assertEqual(r['court_reverse_steps'],r['steps_to_court'])
        self.assertEqual(r['overwritten_columns'],0)
        self.assertEqual(r['lab_changes'],0)

    def test_bands_are_private_nonoverlapping_and_mask_bound(self):
        mask,job,bands,_=self.result
        owner,conflicts=geo.ownership(json.loads(geo.PLAN.read_text()))
        self.assertFalse(conflicts)
        self.assertTrue(job['private_test'])
        self.assertEqual(job['pinned_realm_mask_sha256'],MASK_SHA)
        self.assertEqual(job['neutral_mask_sha256'],digest(mask))
        cols=set()
        for realm,sections in [('central',job['chunks'])]+[('zapdos',b['chunks']) for b in bands.values()]:
            current=set()
            for ch in sections:
                self.assertLessEqual(sum(hi-lo+1 for x,z,lo,hi,v in ch['columns']),4096)
                for x,z,lo,hi,mat in ch['columns']:
                    x+=ch['cx']*16;z+=ch['cz']*16
                    self.assertFalse(lab(x,z))
                    self.assertEqual(geo.realm_at(owner,x,z),realm)
                    current.add((x,z))
            self.assertFalse(cols&current)
            cols.update(current)
        self.assertEqual(len(bands),4)
        self.assertTrue(all(b['mask_sha256']==MASK_SHA and b['private_test'] for b in bands.values()))

    def test_wrong_mask_not_rebound(self):
        with self.assertRaises(ValueError):
            build(self.raw+b' ',*FILES[1:])

if __name__=='__main__':unittest.main()
