from os import environ
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from ashford_runout import build


@unittest.skipUnless(all(environ.get(k) for k in ('ORIGINS_TERRAIN','ORIGINS_MASK','ORIGINS_MOJANG_JAR')),
                     'exact terrain, mask and Mojang ZIP required')
class AshfordRunout(unittest.TestCase):
    def test_full_offline_route_and_landscape(self):
        with TemporaryDirectory() as tmp:
            out=Path(tmp)/'runout'
            r=build(Path(environ['ORIGINS_TERRAIN']),Path(environ['ORIGINS_MASK']),out,'java',
                    Path(environ['ORIGINS_MOJANG_JAR']))
            self.assertEqual((r['newRunoutColumns'],r['accessibleNewColumns'],r['newRunoutDryBlocks']),
                             (7080,7020,92040))
            self.assertEqual(r['traversalComparisons']['Numel to quarry'],[1857,1857,0])
            self.assertEqual(r['traversalComparisons']['wash to quarry'],[1053,1035,-18])
            self.assertEqual(r['retreat'],[29,26])
            self.assertTrue(r['oldSignedThroughAndRetreatStancesPreserved'])
            self.assertTrue(r['newColumnsReachNoCanonicalDungeon'])
            self.assertTrue(r['nativeOfflineRead'])
            self.assertFalse(r['installed'])
            self.assertEqual(r['archiveSHA256'],
                             '01eb694e7fc67590372ea063172aa2a32768a10ef536c290ba477bd841d21f9e')


if __name__=='__main__':
    unittest.main()
