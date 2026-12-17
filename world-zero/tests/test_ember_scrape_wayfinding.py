import sys
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory

sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from moltres.ember_scrape_wayfinding import LIGHTS, compose, has_view, sculpture


class EmberWayfinders(unittest.TestCase):
    def test_lights_and_columns_are_compact(self):
        blocks=sculpture()
        self.assertEqual(len({(x,z) for x,y,z in blocks}),7)
        self.assertEqual({p for p,m in blocks.items() if m=='sea_lantern'},LIGHTS)
        self.assertEqual({m for m in blocks.values()},
                         {'calcite','blackstone','basalt','yellow_terracotta','sea_lantern'})

    def test_actual_obstruction_blocks_a_view(self):
        lamp=(4,4,0)
        self.assertTrue(has_view({}, {lamp:'sea_lantern'}, (0,3,0), lamp))
        self.assertFalse(has_view({(2,4,0):'basalt'}, {lamp:'sea_lantern'}, (0,3,0), lamp))

    def test_noncanonical_inputs_fail_before_terrain_load(self):
        with TemporaryDirectory() as tmp:
            p=Path(tmp)/'wrong.json'
            p.write_text('{}')
            with self.assertRaisesRegex(ValueError,'exact reviewed hunt'):
                compose(Path(tmp)/'missing_mask',p,p,{})


if __name__=='__main__':
    unittest.main()
