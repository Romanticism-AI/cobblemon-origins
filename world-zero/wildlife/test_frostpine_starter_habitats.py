import os
from pathlib import Path
import unittest

from frostpine_starter_habitats import NATIVE, SITES, build, geometry


class FrostpineStarterHunts(unittest.TestCase):
    @unittest.skipUnless(os.environ.get('ORIGINS_AUDIT_WORKSPACE'),'set exact fixture root')
    def test_two_physical_authority_separations_on_exact_anvil(self):
        w=Path(os.environ['ORIGINS_AUDIT_WORKSPACE'])
        inputs=(
            w/'origins-stage33-fixtures/ten-fields/ORIGINS-Ten-Fields-Terrain.zip',
            w/'origins-canonical-approved-trial/fields-six/Frostpine-Woodland-Proof.json',
            w/'origins-stage33-fixtures/meltwater-exact-ci/ORIGINS-Lower-Meltwater-Pocket-Private-OFF.zip',
            w/'origins-canonical-approved-trial/catalog.json',
            w/'fabric-cache-vetted.UIDN6u3a/cache-tree/mods/Cobblemon-fabric-1.8.4+1.21.1.jar')
        beds,baseline=geometry(*inputs)
        self.assertEqual(baseline['existingSwinub']['dryHomeEdges'],165)
        self.assertEqual(baseline['separateKettlecutLevels'],[4,6])
        self.assertEqual(sorted(baseline['timberDryHomeEdges'].values()),[169,199,228])
        self.assertFalse(baseline['wetFootprintEnabled'])
        for k,typ,mat,level,steps,edges,eye,margins in (
            ('calcite-bench','fairy','calcite',1,13,165,6.004,[29,30,8,20,926]),
            ('snow-ledge','psychic','snow_block',2,2,294,5.005,[62,62,57,62,990])
        ):
            b=beds[k]
            self.assertEqual(b['region'],NATIVE)
            self.assertEqual((b['registryType'],b['dominantFloor'],b['level']),(typ,mat,level))
            self.assertEqual((len(b['withdraw'])-1,b['dryHomeEdges'],b['eyeDistance']),(steps,edges,eye))
            self.assertEqual(list(b['minProtectedDistances'].values()),margins)
            self.assertEqual(b['dominantFloorCount'],9)
            self.assertEqual(len(b['pins']),10)
        with self.assertRaisesRegex(ValueError,'Incorrect input digest'):
            geometry(inputs[1],*inputs[1:])

    def test_opt_in_builds_once_per_habitat_and_no_resource_directives(self):
        for s in SITES.values():
            x,y,z=s['route'][0]
            proof=dict(pins=[(*s['stand'],'andesite'),*[(a,y,b,s['material'])
                    for a in range(x-1,x+2) for b in range(z-1,z+2)]])
            pack=build(proof,s,{})
            ns=s['ns']
            functions=''.join(v for k,v in pack.items() if k.endswith('.mcfunction'))
            self.assertIn('owz_realm=1',functions)
            self.assertIn(f'owzp_lv matches {s["profile_min"]}..3',functions)
            self.assertIn(f'tag={s["prefix"]}.opt_in',functions)
            self.assertEqual(functions.count('$spawnpokemon'),1)
            self.assertIn(f'level={s["level"]} uncatchable',functions)
            self.assertIn('distance=..4',pack[f'data/{ns}/function/bed.mcfunction'])
            for bad in ('loot give','kill @','experience add','setblock','fill ','forceload'):
                self.assertNotIn(bad,functions)
            parser=build(proof,s,{},stock=True)
            self.assertNotIn('$spawnpokemon',''.join(parser.values()))
            self.assertFalse(any('/tags/function/' in n for n in parser))


if __name__=='__main__':
    unittest.main()
