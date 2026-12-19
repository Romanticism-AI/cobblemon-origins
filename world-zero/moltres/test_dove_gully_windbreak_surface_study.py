"""Offline regression for the optional, coordinate-preserving surface study."""
import json
import os
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory
import unittest

from dove_gully_windbreak_surface_study import dress


class DoveWindbreakSurfaceTest(unittest.TestCase):
    def test_rock_lobes_preserve_ground_and_calcite(self):
        base = {(x,y,z): 'terracotta' for x in range(-1718,-1695)
                for y in range(99,106) for z in range(865,890)}
        calcite = (-1709,105,870)
        base[calcite] = 'calcite'
        candidate = dress(base)
        self.assertEqual(set(candidate), set(base))
        self.assertEqual(candidate[calcite], 'calcite')
        self.assertEqual(candidate[-1708,105,870], 'basalt')
        self.assertEqual(candidate[-1710,105,883], 'tuff')
        self.assertEqual(candidate[-1715,105,877], 'blackstone')
        self.assertEqual(candidate[-1704,105,877], 'terracotta')
        self.assertEqual(dress(dict(reversed(list(base.items())))),candidate)

    @unittest.skipUnless(os.environ.get('ORIGINS_WINDBREAK_SURFACE_MASK')
                         and os.environ.get('ORIGINS_WINDBREAK_SURFACE_BASE'),
                         'exact geom audit sources not specified')
    def test_exact_cli_surface_only(self):
        tool=Path(__file__).with_name('dove_gully_windbreak_surface_study.py')
        with TemporaryDirectory() as t:
            out = Path(t)/'site'
            args = [sys.executable,'-B',str(tool),
                    '--mask',os.environ['ORIGINS_WINDBREAK_SURFACE_MASK'],
                    '--source',os.environ['ORIGINS_WINDBREAK_SURFACE_BASE'],'--out',str(out)]
            subprocess.run(args,check=True,capture_output=True)
            p=json.loads((out/'Dove-Gully-Windbreak-Surface-Study-Review.json').read_text())
            self.assertEqual(p['candidateSha256'],'f31b63eccda5773d52d8c234ef3402aebc30d244a231c3adf85c0a4d75fbd064')
            self.assertEqual(p['changedByMaterial'],dict(basalt=246,blackstone=214,tuff=57,cobblestone=54))
            self.assertTrue(p['collisionPreserved'] and p['dryStancesPreserved'])
            self.assertFalse(any(p[k] for k in ('additive','install','spawnAuthority','clientVerified')))
            self.assertIn('expected exact Windbreak v1',subprocess.run(
                args[:args.index('--source')+1]+[str(tool),'--out',str(Path(t)/'rejected')],
                capture_output=True,text=True).stderr)


if __name__=='__main__':
    unittest.main()
