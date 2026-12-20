from os import environ
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from ashford_east_shoulder import make, read


class EastShoulder(unittest.TestCase):
    def test_rejects_unreviewed_native_geometry(self):
        with TemporaryDirectory() as d:
            p=Path(d)/'foreign.zip'
            p.write_bytes(b'not reviewed')
            with self.assertRaisesRegex(ValueError,'unchanged baseline'):
                read(p)

    def test_rejects_absent_road_even_before_compiling(self):
        with self.assertRaisesRegex(ValueError,'spine is missing'):
            make({})

    @unittest.skipUnless(environ.get('ORIGINS_GEOMETRY'), 'exact current baseline not supplied')
    def test_exact_ashford_road_and_new_flank(self):
        blocks=read(Path(environ['ORIGINS_GEOMETRY']))
        added,p=make(blocks)
        self.assertFalse({q[::2] for q in added}&{q[::2] for q in blocks})
        self.assertEqual((p['newColumns'], p['reachableCandidateColumns'],p['newDryBlocks']),
                         (1662,1633,18282))
        self.assertEqual((p['signedDryStances'],p['unchangedCheckpointPairs']), (183,49))
        self.assertEqual(sum(x['addedHit'] and not x['afterGap'] for x in p['eyes']),8)
        self.assertFalse(p['activated'])


if __name__=='__main__':
    unittest.main()
