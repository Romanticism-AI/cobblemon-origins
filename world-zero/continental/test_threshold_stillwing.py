"""Exact court fixture, mask and reciprocal physically modeled route tests."""
import gzip,json
from pathlib import Path
import sys
import unittest

import threshold_stillwing as a


class CrownJoinAcceptance(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.raw=gzip.decompress(Path(INPUTS[0]).read_bytes())
        cls.inputs=tuple(Path(x).read_bytes() for x in INPUTS[1:])
        cls.proof,cls.jobs=a.generate(cls.raw,*cls.inputs)

    def test_joins_actual_court_not_previous_approach(self):
        p=self.proof
        self.assertEqual(p['actual_court'],(-1176,116,-502))
        self.assertEqual(p['transition'],[(-222,80,-227),(-223,80,-227)])
        self.assertEqual(p['forward_steps'],p['reverse_steps'])
        self.assertGreater(p['forward_steps'],1450)
        self.assertLess(p['forward_steps'],1540)
        self.assertEqual(p['archive_to_prior_moraine_start']-p['forward_steps'],67)
        self.assertEqual(p['new_neutral_voxels'],0)

    def test_ownership_and_no_old_column_overlap(self):
        rows,_=a.geo.ownership(json.loads(a.geo.PLAN.read_text()))
        prior=a.load_prior(self.raw,*self.inputs,rows)
        occupied={(x,z) for b in prior for x,y,z in b}
        touched=set()
        self.assertEqual(len(self.jobs),6)
        for k,v in self.jobs.items():
            j=a.sparse.job_for('articuno',k,v,self.raw)
            self.assertTrue(all(q['realm']=='articuno' for q in j['chunks']))
            self.assertTrue(occupied.isdisjoint({(x,z) for x,y,z in v}))
            chunks={(q['cx'],q['cz']) for q in j['chunks']}
            self.assertTrue(chunks.isdisjoint(touched))
            touched|=chunks

    def test_exact_pinned_court_and_redwater(self):
        rows,_=a.geo.ownership(json.loads(a.geo.PLAN.read_text()))
        inputs=(*self.inputs[:-1],b'{}')
        with self.assertRaises(ValueError):a.load_prior(self.raw,*inputs,rows)
        self.assertEqual(self.proof['old_stillwing_court_voxels'],9582)
        self.assertEqual(self.proof['old_neutral_redwater_voxels'],742)


if __name__=='__main__':
    INPUTS=sys.argv[1:7]
    unittest.main(verbosity=2,argv=[sys.argv[0]])
