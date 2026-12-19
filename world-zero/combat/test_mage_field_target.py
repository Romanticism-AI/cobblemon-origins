import os
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase
from zipfile import ZipFile
from mage_field_target import ROOT, TAG, build

class MageTarget(TestCase):
    def test_wrong_base_rejected(self):
        with TemporaryDirectory() as d:
            p=Path(d)/'wrong';p.write_bytes(b'not the signed fixture')
            with self.assertRaises(ValueError):build(p)
    def test_only_mage_changes(self):
        if 'ORIGINS_EXACT_DRILLS' not in os.environ:
            self.skipTest('exact private Drills fixture not staged')
        p=Path(os.environ['ORIGINS_EXACT_DRILLS'])
        with ZipFile(p) as z: original={k:z.read(k).decode() for k in z.namelist()}
        candidate=build(p)
        self.assertEqual({k for k in original if original[k]!=candidate[k]},{ROOT+'role/4.mcfunction'})
        self.assertEqual(set(candidate)-set(original),{ROOT+'mage_target/trace.mcfunction',ROOT+'mage_target/impact.mcfunction'})
        role=candidate[ROOT+'role/4.mcfunction']
        self.assertLess(role.index('if entity @e[type=minecraft:husk'),role.index('owad_cool 180'))
        self.assertIn('owad_valid matches 1 run return 0',role)
        self.assertIn('owad_power 3',role)
        self.assertTrue(role.endswith('remove '+TAG+'\n'))
        trace=candidate[ROOT+'mage_target/trace.mcfunction']
        self.assertIn('unless loaded',trace)
        self.assertIn('unless block',trace)
        self.assertIn('tag='+TAG,trace)
        impact=candidate[ROOT+'mage_target/impact.mcfunction']
        self.assertIn('owzp_class matches 4',impact)
        self.assertIn('tag='+TAG,impact)
        self.assertIn('DeathLootTable:"minecraft:empty"',impact)
