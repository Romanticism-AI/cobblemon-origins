import sys
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory

sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from moltres.scoria_survey_gantry import DESK, DRY_FAN, HOST, compose, distances, structure


class ScoriaSurveyGantry(unittest.TestCase):
    def test_deck_is_wide_reachable_and_does_not_emit_ore(self):
        blocks,floors=structure()
        self.assertGreaterEqual(len(floors),45)
        self.assertEqual(len({z for x,z in floors if x==-985}),5)
        self.assertEqual(floors[DESK[0],DESK[2]],DESK[1])
        self.assertCountEqual([m for m in blocks.values() if m=='sea_lantern'], ['sea_lantern']*3)
        self.assertNotIn(HOST,blocks)
        self.assertNotIn(DRY_FAN,blocks)
        self.assertNotIn('copper_ore',blocks.values())
        flood=distances(blocks,DESK)
        self.assertTrue(all((x,y,z) in flood for (x,z),y in floors.items()))

    def test_unsupported_sources_are_rejected_before_terrain(self):
        with TemporaryDirectory() as folder:
            p=Path(folder)/'incorrect.json'
            p.write_text('{}')
            with self.assertRaisesRegex(ValueError,'exact reviewed Scoria and Ember'):
                compose(p,p,p,{})


if __name__=='__main__':
    unittest.main()
