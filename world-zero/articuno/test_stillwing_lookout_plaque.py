import io
from pathlib import Path
import sys
import unittest
from zipfile import ZipFile

sys.path.insert(0,str(Path(__file__).resolve().parent))
from stillwing_lookout_plaque import IDENT,NAMESPACE,PLACE,REMOVE,TAG,TARGET,WORDS,package


class LookoutPlaqueTest(unittest.TestCase):
    def test_manual_pack_has_exactly_two_handlers_and_no_schedule(self):
        packed=package()
        self.assertEqual(packed,package())
        with ZipFile(io.BytesIO(packed)) as z:
            self.assertEqual(set(z.namelist()),{'pack.mcmeta',
                f'data/{NAMESPACE}/function/place.mcfunction',f'data/{NAMESPACE}/function/remove.mcfunction'})

    def test_mount_is_guarded_and_cleanup_cannot_target_unrelated_signage(self):
        self.assertEqual(WORDS,'COURT >')
        self.assertIn('if block -1190 117 -492 minecraft:polished_tuff',PLACE)
        self.assertIn('if block -1190 117 -491 minecraft:air',PLACE)
        self.assertIn(f'unless entity @e[tag={TAG},distance=..8]',PLACE)
        self.assertTrue(REMOVE.endswith('run kill '+TARGET))
        for selector in ('type=minecraft:text_display','distance=..0.01', f'tag={TAG}', f'UUID:{IDENT}'):
            self.assertIn(selector,TARGET)
        self.assertNotIn('setblock',PLACE+REMOVE)
        self.assertNotIn('teleport',PLACE+REMOVE)
