import json
import os
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from zipfile import ZipFile

from meltwater_surface_marker import build,contract,export


class Marker(unittest.TestCase):
    def test_requires_current_wet_geometry_and_only_emits_subtle_cues(self):
        f=build()
        self.assertIn('owmm_gate 0',f['operator/disarm'])
        self.assertIn('origins_meltwater_fixture:verify/wet',f['observe'])
        self.assertIn('return run function origins_meltwater_marker:operator/disarm',f['observe'])
        self.assertEqual(f['observe'].count('particle minecraft:bubble_column_up'),2)
        self.assertEqual(f['observe'].count('owmm_clock matches'),2)
        self.assertIn('owz_realm=1,owz_entry_safe=..0',f['observe'])
        self.assertIn('gamemode=adventure',f['observe'])
        self.assertIn('minecraft:fishing_rod',f['bank'])
        self.assertNotRegex('\n'.join(f.values()),r'\b(?:loot|clear|give|fill|setblock|kill|summon|spawnpokemon|experience)\b')
        self.assertNotIn('minecraft:fishing_bobber','\n'.join(f.values()))

    def test_edited_or_unknown_hydrology_is_refused(self):
        with TemporaryDirectory() as folder:
            unknown=Path(folder)/'unreviewed.zip'
            with ZipFile(unknown,'x') as z:
                z.writestr('origins-meltwater-private-fixture.json','{}')
            with self.assertRaisesRegex(ValueError,'reviewed five-cell'):
                contract(unknown)

    @unittest.skipUnless(os.getenv('ORIGINS_WET_FIXTURE'),'requires the exact approved wet fixture')
    def test_package_provenance_and_separate_default_off_namespace(self):
        wet=Path(os.environ['ORIGINS_WET_FIXTURE'])
        digest,rehearsal=contract(wet)
        with TemporaryDirectory() as folder:
            path=Path(folder)/'marker.zip'
            export(path,wet)
            with ZipFile(path) as z:
                meta=json.loads(z.read('origins-meltwater-marker-proof.json'))
                self.assertEqual((meta['fixture_sha256'],meta['source_archive_sha256']),(digest,rehearsal))
                self.assertTrue(meta['only_particles_and_bank_hint'])
                self.assertFalse(meta['active_on_load'] or meta['reads_or_reels_bobber'] or meta['reward_or_spawn'])
                self.assertTrue(all(not name.startswith('data/origins_meltwater_fixture/') for name in z.namelist()))
