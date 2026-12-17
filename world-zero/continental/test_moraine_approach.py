"""Exact private-job allocation, dry-foot and preserved-seam regressions."""
from pathlib import Path
import gzip
import json
import sys
import unittest

import moraine_approach as a


class ApproachAcceptance(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.mask=gzip.decompress(cls.mask_path.read_bytes())
        cls.proof,cls.groups=a.validate(cls.mask)

    def test_physical_endpoints_and_lookouts(self):
        p=self.proof
        self.assertEqual(p['from_feet'],[-1243,116,-502])
        self.assertEqual(p['to_feet'],[-1792,91,-1120])
        self.assertGreater(p['shortest_physical_steps'],1800)
        self.assertLess(p['shortest_physical_steps'],1960)
        self.assertGreater(p['secondary_lookout']['walking_steps'],1000)
        self.assertLess(p['original_moraine_lookout']['walking_steps'],320)
        self.assertGreater(p['connected_feet'],28000)
        for (x,y,z),(u,h,v) in zip(p['actual_route'],p['actual_route'][1:]):
            self.assertEqual(abs(x-u)+abs(z-v),1)
            self.assertLessEqual(abs(y-h),1)

    def test_first_seam_cells_unmodified(self):
        old,added,*_=a.terrain(self.mask)
        job,_=a.original.build(json.loads(a.cont.PLAN.read_text()),self.mask)
        self.assertEqual(old,a.unpack(job))
        self.assertEqual(len(old),57331)
        self.assertTrue({(x,z) for x,y,z in old}.isdisjoint({(x,z) for x,y,z in added}))
        self.assertEqual(len(self.proof['shared_seam_storage_chunks_no_shared_columns']),4)

    def test_jobs_disjoint_guarded_and_small(self):
        used=set()
        for key,voxels in self.groups.items():
            job=a.sparse.job_for('articuno',key,voxels,self.mask)
            self.assertEqual(a.unpack(job),voxels)
            self.assertIs(job['private_test'],True)
            self.assertLess(len(voxels),75000)
            self.assertLess(len(job['chunks']),70)
            here={(c['cx'],c['cz']) for c in job['chunks']}
            self.assertTrue(here.isdisjoint(used))
            used|=here
        self.assertEqual(len(self.groups),8)

    def test_roof_notch_and_surface_light_alternation(self):
        old,added,main,*_=a.terrain(self.mask);cells={**old,**added}
        covered=0
        for (x,z),y in main.items():
            if -909<=z<=-898:
                self.assertNotIn((x,y,z),cells)
                self.assertNotIn((x,y+1,z),cells)
                if (x,y+3,z) in cells:covered+=1
        self.assertGreater(covered,6)
        self.assertEqual(self.proof['status'],'complete_bounded_geometry_leg_not_installed_no_dungeon_runtime')


if __name__=='__main__':
    ApproachAcceptance.mask_path=Path(sys.argv.pop(1))
    unittest.main(verbosity=2)
