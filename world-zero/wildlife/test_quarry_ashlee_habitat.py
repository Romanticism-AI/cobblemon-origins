import os
from pathlib import Path
import unittest

from quarry_ashlee_habitat import BED, COURSE, NS, STAND, build, verify


class QuarryAshLee(unittest.TestCase):
    @unittest.skipUnless(os.environ.get('ORIGINS_AUDIT_WORKSPACE'),'set exact fixture root')
    def test_exact_middle_corridor_and_pending_firedrain_nonintersection(self):
        w=Path(os.environ['ORIGINS_AUDIT_WORKSPACE'])
        f=w/'origins-stage33-fixtures'
        args=(f/'ten-fields/ORIGINS-Ten-Fields-Terrain.zip',
              w/'origins-canonical-approved-trial/macro/cinderline-blackglass/quarry-drifts-proof.json',
              f/'firedrain-saddle-private/Final/Firedrain-Saddle-Private.zip',
              w/'origins-canonical-approved-trial/catalog.json',
              w/'fabric-cache-vetted.UIDN6u3a/cache-tree/mods/Cobblemon-fabric-1.8.4+1.21.1.jar')
        p=verify(*args)
        self.assertEqual((p['dryHomeEdges'],p['fromCinderlineDryEdges'],p['toBlackglassDryEdges']),
                         (3319,1390,721))
        self.assertEqual(p['species'],'Cyndaquil')
        self.assertEqual(p['stageII'],'agent_reviewed')
        self.assertEqual((p['eyeDistance'],len(p['withdraw'])-1),(6.543,7))
        self.assertEqual(p['signedTrailIndex'],1427)
        self.assertEqual(len(p['pins']),10)
        self.assertEqual({v[3] for v in p['pins'][1:]},{'tuff'})
        self.assertEqual(p['minProtectedDistances'],
            dict(road=9,firedrain=1296,cinderline=616,blackglass=431,referenceFaces=90,
                 copper=1172,visibleStructureOrMineral=90))
        self.assertFalse(p['waterOrLavaPresent'])
        self.assertFalse(p['signpostedHeat'])
        with self.assertRaisesRegex(ValueError,'Incorrect input digest'):
            verify(*args[:2],args[0],*args[3:])

    def test_isolated_stock_macro_has_no_terrain_or_economy_authority(self):
        x,y,z=BED
        p=dict(pins=[(*STAND,'tuff'),*[(u,y,v,'tuff') for u in range(x-1,x+2)
                                    for v in range(z-1,z+2)]],withdraw=COURSE[5:])
        f=build(p); base=f'data/{NS}/function/'
        lines=''.join(v for k,v in f.items() if k.endswith('.mcfunction'))
        self.assertEqual(lines.count('$spawnpokemon'),1)
        self.assertIn('$spawnpokemon $(species) level=5 uncatchable',lines)
        self.assertIn('owzp_lv matches 4..6',f[base+'eligible.mcfunction'])
        self.assertIn('owz_realm=3',f[base+'eligible.mcfunction'])
        self.assertIn('scoreboard players set #pilot owqa_spent 1',f[base+'bed.mcfunction'])
        for bad in ('kill @','setblock','forceload','experience add','give @','loot give','damage '):
            self.assertNotIn(bad,lines)
        fixture=build(p,stock=True)
        self.assertNotIn('$spawnpokemon',''.join(fixture.values()))
        self.assertFalse(any('/tags/function/' in k for k in fixture))


if __name__=='__main__':
    unittest.main()
