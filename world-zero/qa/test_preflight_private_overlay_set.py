"""Regression tests for the OFF overlay compatibility gate, with no server startup."""
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch
from zipfile import ZipFile

import preflight_private_overlay_set as check


class PreflightTest(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.out = Path(temp.name)

    def pack(self, name, objective, coords='11 65 -33'):
        path = self.out / name
        with ZipFile(path, 'x') as z:
            z.writestr('data/test/function/load.mcfunction',
                       f'scoreboard objectives add {objective} dummy\nsetblock {coords} minecraft:air\n')
        return path

    def test_rejects_objective_redeclaration_between_overlays(self):
        with self.assertRaisesRegex(ValueError, 're-declares scoreboard objective'):
            check.pack_summary([], [self.pack('old.zip','ow_red'), self.pack('addon.zip','ow_red')])

    def test_resolves_absolute_negative_and_nested_route_witnesses(self):
        _, footprint = check.pack_summary([], [self.pack('demo.zip','ow_red')])
        self.assertIn((0,-3), footprint['demo.zip'])
        self.assertIn((-2,-5), footprint['demo.zip'])
        self.assertNotIn((0,0), footprint['demo.zip'])
        self.assertEqual([(3,-1),(0,2)], list(check.coordinates({'nested':[[3,64,-1], [0,0,2]]})))

    def test_rejects_new_terrain_on_an_overlay_approach(self):
        footprints = {'ordinary route': check.chunk_footprint([(2044,-975),(2050,-980)])}
        check.verify_terrain_witnesses({'r.4.-2.mca': [(145,-40)]}, footprints)
        with self.assertRaisesRegex(ValueError, 'ordinary route: terrain differs'):
            check.verify_terrain_witnesses({'r.4.-2.mca': [(128,-62)]}, footprints)

    def test_unapproved_rehearsal_never_reaches_parser(self):
        rej = self.out/'unknown.zip'
        rej.write_bytes(b'unapproved trial')
        with patch.object(check, 'audit') as parser, patch.object(check,'SERVER_SHA256',check.digest(rej)):
            with self.assertRaisesRegex(ValueError, 'exact hosted source required'):
                check.preflight(rej,rej,self.out,rej,'unused',rej)
            parser.assert_not_called()

    def test_unapproved_overlay_never_reaches_parser(self):
        jar = self.out/'jar'
        jar.write_bytes(b'fake')
        with patch.object(check,'SERVER_SHA256',check.digest(jar)), \
             patch.object(check,'verify_rehearsals',return_value=(check.HOSTED,{},{})), \
             patch.object(check,'CORE',check.digest(jar)), \
             patch.object(check,'audit') as parser:
            with self.assertRaisesRegex(ValueError,'missing or unreviewed SHA'):
                check.preflight(jar,jar,self.out,jar,'unused',jar)
            parser.assert_not_called()


if __name__=='__main__':
    unittest.main()
