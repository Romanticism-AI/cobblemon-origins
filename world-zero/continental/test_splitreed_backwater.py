"""Exact integration opt-in: set ORIGINS_SPLITREED_GEOMETRY and ORIGINS_SPLITREED_MASK."""
import os
from pathlib import Path
import unittest
from zipfile import ZipFile
from splitreed_backwater import BASE, MASK, REGION, EAST, WEST, patch, records, sha, step_route


class Splitreed(unittest.TestCase):
    def test_separate_return_centerlines(self):
        paths=[step_route(c) for c in (WEST,EAST)]
        self.assertEqual(tuple(len(p)-1 for p in paths),(120,103))
        self.assertEqual(set(paths[0])&set(paths[1]),{(924,703,71)})
        for path in paths:
            for (x,z,y),(a,b,c) in zip(path,path[1:]):
                self.assertEqual(abs(x-a)+abs(z-b),1)
                self.assertLessEqual(abs(y-c),1)

    @unittest.skipUnless(os.getenv('ORIGINS_SPLITREED_GEOMETRY') and os.getenv('ORIGINS_SPLITREED_MASK'),
                         'exact private geometry and mask required')
    def test_exact_candidate_cannot_touch_existing_columns(self):
        geometry=Path(os.environ['ORIGINS_SPLITREED_GEOMETRY'])
        mask=Path(os.environ['ORIGINS_SPLITREED_MASK']).read_bytes()
        self.assertEqual((sha(geometry.read_bytes()),sha(mask)),(BASE,MASK))
        with ZipFile(geometry) as z:
            before=z.read(REGION)
        after,proof,height,vox=patch(before,mask)
        self.assertEqual(sha(after),'88926378a3c7efa7448bd5259a9c7be16bdf2f35ffe3535388d0c71f3673cab6')
        self.assertEqual((len(height),len(vox),proof['walkable_new_columns']),(9636,57851,9612))
        self.assertEqual(proof['occupied_columns_changed'],0)
        self.assertEqual(proof['added_chunks'],42)
        self.assertEqual(len(proof['dry_contact_edges']),16)
        self.assertEqual(proof['channel_column_count'],1484)
        self.assertEqual(len(proof['stems']),5)
        a,b=records(before),records(after)
        self.assertEqual(sum(b[k]==v for k,v in a.items()),119)
        self.assertEqual(set(proof['material_counts'])&
                         {'air','water','lava','gravel','sand','powder_snow'},set())


if __name__=='__main__':
    unittest.main()
