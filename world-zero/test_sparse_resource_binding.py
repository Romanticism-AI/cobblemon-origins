from collections import Counter
from copy import deepcopy
from pathlib import Path
import sys
import unittest

from sparse_resource_binding import CASES, OFF, ConservationModel, bind, consume_three_q1, downgrade

ROOT=Path(sys.argv.pop(1)) if len(sys.argv)>1 else None


class Conservation(unittest.TestCase):
    def test_two_players_position_and_exactly_once_after_reload(self):
        stand=(1398,67,318)
        a=ConservationModel(stand)
        self.assertEqual(a.hit('B',100,'bad',(1399,67,318)),'wrong_position')
        self.assertIsNone(a.owner)
        self.assertEqual(a.hit('A',101,'a1',stand),'working')
        self.assertEqual(a.hit('B',110,'b1',stand),'reserved')
        self.assertEqual(a.hit('A',111,'a1',stand),'duplicate')
        self.assertEqual(a.hit('A',111,'a2',stand),'working')
        self.assertEqual(a.hit('A',109,'late',stand),'stale')
        receipt=a.hit('A',121,'a3',stand)
        self.assertEqual(receipt,(stand,1,'A',3))
        self.assertFalse(a.issue((stand,1,'B',3)))
        self.assertFalse(a.issue((stand,1,'A',2)))
        reloaded=deepcopy(a)
        self.assertTrue(reloaded.issue(receipt))
        self.assertFalse(reloaded.issue(receipt))
        self.assertEqual(reloaded.goods,{'A':Counter({3:1})})
        self.assertEqual(reloaded.hit('B',720,'b2',stand),'exhausted')
        self.assertEqual(reloaded.hit('B',721,'b3',stand),'working')
        self.assertEqual(reloaded.hit('A',722,'a4',stand),'reserved')
        self.assertEqual(reloaded.hit('A',821,'a5',stand),'working')

    def test_grade_downgrade_conservation_and_consumption(self):
        for a in range(4):
            for b in range(4-a):
                c=3-a-b
                bag=Counter({1:a,2:b,3:c})
                self.assertFalse(downgrade(bag,1))
                for q in (2,3):
                    while bag[q]:
                        count=sum(bag.values())
                        self.assertTrue(downgrade(bag,q))
                        self.assertEqual(sum(bag.values()),count)
                self.assertTrue(consume_three_q1(bag))
                self.assertEqual(sum(bag.values()),0)
                self.assertFalse(consume_three_q1(bag))

    @unittest.skipIf(ROOT is None,'Exact published artifacts not supplied')
    def test_published_jobs_and_tamper(self):
        for case in CASES:
            job=(ROOT/(case+'-Sparse-Job.json')).read_bytes()
            proof=(ROOT/(case+'-Seam-Proof.json')).read_bytes()
            mask=(ROOT/'Continental-Masks.json.gz').read_bytes()
            out=bind(case,job,proof,mask)
            self.assertEqual(out['switches'],OFF)
            self.assertNotIn(True,out['switches'].values())
            self.assertIn(out['audited_dry_steps'],(125,161))
            with self.assertRaises(ValueError):bind(case,job,proof.replace(b'verified_material',b'claimed_material'),mask)
            with self.assertRaises(ValueError):bind(case,job+b' ',proof,mask)


if __name__=='__main__':unittest.main()
