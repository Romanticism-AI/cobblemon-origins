"""Real neutral→Moltres crossing, immutable digests and disjoint sparse jobs."""
import gzip,json,sys
from pathlib import Path
import unittest
import threshold_emberwell as r


class RedwaterJoinAcceptance(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        own,mask,job,ash=map(Path,INPUTS)
        cls.raw=gzip.decompress(own.read_bytes())
        cls.old_mask=mask.read_bytes();cls.old_job=job.read_bytes();cls.ashford=ash
        cls.mask,cls.job,cls.r,cls.bands=r.make(cls.raw,cls.old_mask,cls.old_job,ash)

    def test_real_starter_link_two_directions_and_single_border(self):
        v=self.r
        self.assertEqual((v['source'],v['target']),([-90,76,-101],[-896,102,605]))
        self.assertEqual(v['ownership_transition'],[[-147,79,301],[-148,79,301]])
        self.assertEqual(v['steps'],v['reverse_steps'])
        self.assertGreater(v['steps'],1400)
        self.assertLess(v['steps'],1600)
        self.assertGreater(v['steps_to_lookout'],750)

    def test_no_ownership_expansion_or_prior_column_changes(self):
        owners,_=r.geo.ownership(json.loads(r.geo.PLAN.read_text()))
        old=r.read_earlier(self.raw,self.old_mask,self.old_job,self.ashford,owners)
        reuse={(x,z) for src in old for x,y,z in src}
        new_neutral=r.archive.validate_export(self.raw,self.mask,self.job,owners)
        self.assertTrue(all(r.geo.realm_at(owners,x,z)=='central' for x,y,z in new_neutral))
        jobs=set()
        for name,v in self.bands.items():
            p=r.sparse.job_for('moltres',name,v,self.raw)
            pos={(c['cx'],c['cz']) for c in p['chunks']}
            self.assertTrue(jobs.isdisjoint(pos))
            self.assertTrue({(x,z) for x,y,z in v}.isdisjoint(reuse))
            jobs|=pos
        self.assertTrue({(x,z) for x,y,z in new_neutral}.isdisjoint(reuse))
        self.assertEqual(len(self.bands),6)

    def test_original_geometry_digests_are_required(self):
        owners,_=r.geo.ownership(json.loads(r.geo.PLAN.read_text()))
        with self.assertRaises(ValueError):
            r.read_earlier(self.raw,self.old_mask,b'{}',self.ashford,owners)
        self.assertEqual(self.job['pinned_realm_mask_sha256'],r.REALM_SHA)
        self.assertTrue(self.r['private_geometry_only'])


if __name__=='__main__':
    INPUTS=sys.argv[1:5]
    unittest.main(verbosity=2,argv=[sys.argv[0]])
