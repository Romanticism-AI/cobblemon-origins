import os
from pathlib import Path
import unittest

from kilnward_rim_habitat import BED, NS, STAND, build, centered, first_hit, verify


class KilnwardRimLee(unittest.TestCase):
    def test_replace_logged_solver_with_earlier_hit_fails_closed(self):
        origin=centered((0,1,0))
        target=(4,1,0)
        endpoint=centered(target)
        self.assertEqual(first_hit({target:'smooth_basalt'},origin,endpoint,target,'smooth_basalt')[-1],
                         target)
        with self.assertRaisesRegex(ValueError,'protected solver ray changed'):
            first_hit({target:'smooth_basalt',(2,1,0):'basalt'},origin,endpoint,target,'smooth_basalt')

    @unittest.skipUnless(os.environ.get('ORIGINS_AUDIT_WORKSPACE'),'set exact fixture root')
    def test_real_geometry_existing_late_route_and_solver_clearance(self):
        w=Path(os.environ['ORIGINS_AUDIT_WORKSPACE'])
        f=w/'origins-stage33-fixtures'
        args=(f/'ten-fields/ORIGINS-Ten-Fields-Terrain.zip',
              f/'kilnward-fumarole/Kilnward-Fumarole-Private.zip',
              f/'reviewed-six/ORIGINS-Private-Reviewed-Six-Rehearsal.zip',
              f/'three-expansion/native-triple-1.json',
              w/'origins-moltres-leeworks/Final/Slagveil-Ravine-Private.zip',
              w/'origins-canonical-approved-trial/catalog.json',
              w/'fabric-cache-vetted.UIDN6u3a/cache-tree/mods/Cobblemon-fabric-1.8.4+1.21.1.jar')
        p=verify(*args)
        self.assertEqual((p['dryHomeEdges'],p['eyeDistance'],len(p['withdraw'])-1),(4387,6.204,15))
        self.assertEqual(p['existingLateRoute'],dict(blackglass=4040,slagveilGeodude=5219,ashenCrown=6257))
        self.assertEqual(p['minProtectedDistances'],dict(originalRoad=12,fumaroleSolverRays=25,
            slagveilSolverRays=319,crownSolverRays=1193,existingGeodude=419,workingCopper=1594,
            otherPhysicalMaterials=108))
        self.assertEqual(len(p['pins']),10)
        self.assertEqual({v[3] for v in p['pins'][1:]},{'basalt'})
        self.assertEqual(p['registryType'],['dark','fire'])
        self.assertFalse(p['bossApproval'])
        with self.assertRaisesRegex(ValueError,'Incorrect input digest'):
            verify(*args[:3],args[4],*args[4:])

    def test_unarmed_private_cap_and_no_aggression_or_payout_commands(self):
        x,y,z=BED
        p=dict(pins=[(*STAND,'basalt'),*[(a,y,c,'basalt') for a in range(x-1,x+2)
                                       for c in range(z-1,z+2)]])
        pack=build(p)
        base=f'data/{NS}/function/'
        body=''.join(v for k,v in pack.items() if k.endswith('.mcfunction'))
        self.assertEqual(body.count('$spawnpokemon'),1)
        self.assertIn('$spawnpokemon $(species) level=7 uncatchable',body)
        self.assertIn('owzp_lv matches 7..10',pack[base+'eligible.mcfunction'])
        self.assertIn('owz_realm=3',pack[base+'eligible.mcfunction'])
        self.assertIn('set #pilot owkrh_spent 1',pack[base+'bed.mcfunction'])
        self.assertIn('set #pilot owkrh_gate 0',pack[base+'load.mcfunction'])
        for command in ('damage ','kill @','setblock','forceload','give @','loot give','experience add'):
            self.assertNotIn(command,body)
        stock=build(p,stock=True)
        self.assertFalse(any('/tags/function/' in n for n in stock))
        self.assertNotIn('$spawnpokemon',''.join(stock.values()))


if __name__=='__main__':
    unittest.main()
