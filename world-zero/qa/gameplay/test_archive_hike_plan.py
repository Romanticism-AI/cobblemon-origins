"""Synthetic geometry controls; a player's long walk is explicitly not tested."""
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from archive_hike_plan import navigator,plan,region_chunks

STONE='minecraft:stone'

class Route(unittest.TestCase):
    def test_reciprocal_single_rise(self):
        _,route=navigator({(0,69,0):STONE,(1,70,0):STONE,(2,70,0):STONE})
        posts=[(0,70,0),(1,71,0),(2,71,0)]
        self.assertEqual(route(posts[0],posts[-1]),posts)
        self.assertEqual(route(posts[-1],posts[0]),list(reversed(posts)))

    def test_rejects_creative_hop_and_short_ceiling(self):
        for material in ('minecraft:water','minecraft:oak_leaves',STONE):
            _,route=navigator({(0,69,0):STONE,(1,70,0):STONE,(1,73,0):material})
            with self.assertRaisesRegex(ValueError,'no jump-safe connector'):
                route((0,70,0),(1,71,0))
        _,route=navigator({(0,69,0):STONE,(1,71,0):STONE})
        with self.assertRaisesRegex(ValueError,'no jump-safe connector'):
            route((0,70,0),(1,72,0))

    def test_rejects_gap_water_and_wrong_anvil(self):
        for bad in (None,'minecraft:water','minecraft:oak_leaves','minecraft:ladder'):
            middle={(1,69,0):bad} if bad else {}
            _,route=navigator({(0,69,0):STONE,(2,69,0):STONE,**middle})
            with self.assertRaisesRegex(ValueError,'no jump-safe connector'):
                route((0,70,0),(2,70,0))
        with self.assertRaisesRegex(ValueError,'truncated'):
            list(region_chunks(b'',0,0))
        wrong=bytes.fromhex('00000101')+bytes(8188)
        with self.assertRaisesRegex(ValueError,'invalid'):
            list(region_chunks(wrong,0,0))

    def test_rejects_unknown_archive_before_parsing(self):
        with TemporaryDirectory() as folder:
            path=Path(folder)/'unreviewed.zip'
            path.write_bytes(b'not an allowed rehearsal')
            with self.assertRaisesRegex(ValueError,'exact reviewed private rehearsal'):
                plan(path)

    def test_can_detour_on_ordinary_supported_voxels(self):
        patch={(0,69,0):STONE,(2,69,0):STONE,(0,69,1):STONE,
               (1,69,1):STONE,(2,69,1):STONE}
        _,route=navigator(patch)
        self.assertEqual(route((0,70,0),(2,70,0)),
                         [(0,70,0),(0,70,1),(1,70,1),(2,70,1),(2,70,0)])

if __name__=='__main__':unittest.main()
