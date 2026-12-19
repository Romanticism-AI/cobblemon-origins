import os
from pathlib import Path
import unittest

from rushwater_private_pilot import BED, NS, STAND, build, verify


class Rushwater(unittest.TestCase):
    def test_isolated_dormant_and_one_shot(self):
        a,b,c=BED
        proof={'pins': [(*STAND,'stone'),*[(x,b,z,'stone') for x in range(a-1,a+2) for z in range(c-1,c+2)]]}
        native=build(proof)
        root=f'data/{NS}/function/'
        body=''.join(native.values())
        self.assertNotIn('origins_frostpine_pilot',body)
        self.assertNotIn('owhe_',body)
        self.assertIn('owz_realm=2',body)
        self.assertIn('tag=owxt.issued,tag=owrh.issued2',body)
        self.assertNotIn('owze.issued',body)
        self.assertIn('tag=owhr.opt_in',body)
        self.assertIn('owhr_gate 0',native[root+'load.mcfunction'])
        bed=native[root+'bed.mcfunction']
        self.assertLess(bed.index('owhr_spent 1'),bed.index(':native_spawn'))
        self.assertEqual(bed.count('minecraft:air'),27)
        self.assertIn('distance=..8',bed)
        self.assertIn('species:"spearow"',bed)
        self.assertIn('Species:"cobblemon:spearow"',bed)
        self.assertIn('level=2 uncatchable',native[root+'native_spawn.mcfunction'])
        for forbidden in ('kill ', 'give ', 'xp add ', 'experience add ', 'loot ', 'damage ', 'setblock '):
            self.assertNotIn(forbidden,body)
        stock=build(proof,stock=True)
        self.assertFalse(any('/tags/' in path for path in stock))
        self.assertNotIn('spawnpokemon',''.join(stock.values()))

    @unittest.skipUnless(os.getenv('ORIGINS_RUSHWATER_EVIDENCE'),'exact archives not supplied')
    def test_native_decoded_archives(self):
        e=Path(os.environ['ORIGINS_RUSHWATER_EVIDENCE'])
        g=Path(os.environ.get('ORIGINS_RUSHWATER_GEOMETRY',e/'reedglass-final'))
        proof=verify(e/'catalog.json',e/'continent/Continental-Routes.json',e/'hunts',
                     g/'Geometry.zip',g/'Region-Preview-Verification.json')
        self.assertEqual(len(proof['pins']),10)
        self.assertEqual(proof['species'],'cobblemon:spearow')
        self.assertFalse(proof['native_promotion_authorized'])


if __name__=='__main__':
    unittest.main()
