"""Assert that national reserve, existing terrain and walkability stay distinct."""
from hashlib import sha256
import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

import realm_footprint as foot


def packed(mask):
    return json.dumps({'schema':'origins.world-zero.sparse-mask.v1','chunk_size':16,
                       'realms':{r:{'chunks':[{'cx':0,'cz':0,
                                 'rows':[f'{mask[r]:04x}']+['0000']*15}]} for r in foot.REALMS}}).encode()


class Footprint(unittest.TestCase):
    def test_standalone_geometry_requires_its_own_byte_pin(self):
        blob=b'exact geometry test fixture'
        with TemporaryDirectory() as tmp:
            fixture=Path(tmp)/'terrain.zip'
            fixture.write_bytes(blob)
            with self.assertRaisesRegex(ValueError,'exact canonical'):
                foot.source_identity(fixture,True)
            with patch.object(foot,'TWELVE_GEOMETRY',sha256(blob).hexdigest()):
                self.assertEqual(foot.source_identity(fixture,True),
                                 (sha256(blob).hexdigest(),sha256(blob).hexdigest()))
                fixture.write_bytes(blob+b'altered')
                with self.assertRaisesRegex(ValueError,'exact canonical'):
                    foot.source_identity(fixture,True)

    def test_current_profile_is_separate_from_twelve(self):
        blob=b'other exact geometry'
        with TemporaryDirectory() as tmp:
            fixture=Path(tmp)/'current.zip';fixture.write_bytes(blob)
            with patch.object(foot,'CURRENT_GEOMETRY',sha256(blob).hexdigest()):
                self.assertEqual(foot.source_identity(fixture,False,True),(sha256(blob).hexdigest(),)*2)
                with self.assertRaises(ValueError):foot.source_identity(fixture,True)
                with self.assertRaises(ValueError):foot.source_identity(fixture,True,True)
    def test_two_same_column_layers_do_not_count_twice(self):
        air=foot.AIR
        found,ct=foot.chunk_measures({
            (0,64,0):'minecraft:stone',(0,65,0):'minecraft:tuff',
            (1,64,0):'minecraft:stone',(1,65,0):'minecraft:water',
            (2,64,0):air,(3,64,0):'minecraft:stone',
        },{'articuno':(1,)+(0,)*15,'zapdos':(2,)+(0,)*15})
        self.assertEqual(found,{(0,0):'articuno',(1,0):'zapdos',(3,0):foot.OUTSIDE})
        self.assertEqual(ct['articuno']['columns'],1)
        self.assertEqual(ct['articuno']['surface_solid_columns'],1)
        self.assertEqual(ct['zapdos']['surface_solid_columns'],0)
        self.assertEqual(ct['zapdos']['other_surface_columns'],1)

    def test_reserve_geometry_requires_exact_pin_and_excludes_overlap(self):
        good=packed({'articuno':1,'zapdos':2,'moltres':4})
        with self.assertRaisesRegex(ValueError,'pinned'):
            foot.owners(good)
        with patch.object(foot,'MASK',sha256(good).hexdigest()):
            _,sizes=foot.owners(good)
            self.assertEqual(sizes,{'articuno':1,'zapdos':1,'moltres':1})
        bad=packed({'articuno':1,'zapdos':1,'moltres':4})
        with patch.object(foot,'MASK',sha256(bad).hexdigest()):
            with self.assertRaisesRegex(ValueError,'Overlapping'):
                foot.owners(bad)

if __name__=='__main__':
    unittest.main()
