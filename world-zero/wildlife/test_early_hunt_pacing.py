import os
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from early_hunt_pacing import verify


class EarlyHuntPacing(unittest.TestCase):
    def test_same_format_or_label_cannot_replace_exact_signed_bytes(self):
        with TemporaryDirectory() as work:
            archive=Path(work)/'ORIGINS-Twelve-Fields-Terrain.zip'
            archive.write_bytes(b'not the same signed geometry')
            with self.assertRaisesRegex(ValueError,'exact signed'):
                verify(archive)

    @unittest.skipUnless(os.environ.get('ORIGINS_EARLY_HUNT_TERRAIN'),'exact signed terrain not supplied')
    def test_direct_gaps_and_comparable_second_hunt(self):
        result=verify(Path(os.environ['ORIGINS_EARLY_HUNT_TERRAIN']))
        a,z,m=(result['realms'][n] for n in ('Articuno','Zapdos','Moltres'))
        self.assertEqual(a['fromSanctuary']['Proposed Starly L3'],605)
        self.assertEqual(z['fromSanctuary']['Rushwater Spearow L2'],634)
        paths=a['directPairs']
        self.assertEqual(paths['Chingling L2 → Proposed Starly L3']+
                         paths['Proposed Starly L3 → Moraine Intake approach']-
                         paths['Chingling L2 → Moraine Intake approach'],2)
        self.assertEqual(m['directPairs']['Ember Scrape Numel L2 → Cinderline Quarry approach'],1857)
        self.assertIn('never gameplay activation',result['mode'])


if __name__=='__main__':
    unittest.main()
