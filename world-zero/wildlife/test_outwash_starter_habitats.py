from fractions import Fraction
import os
from pathlib import Path
import unittest

from outwash_starter_habitats import SITES, build, geometry, voxels_between


class OutwashStarterHunts(unittest.TestCase):
    def test_exact_rational_voxel_traversal(self):
        a=(Fraction(1,2),Fraction(1,2),Fraction(1,2))
        b=(Fraction(-5,2),Fraction(9,8),Fraction(9,4))
        through=voxels_between(a,b)
        self.assertEqual(through,tuple(reversed(voxels_between(b,a))))
        self.assertEqual(through[0],(0,0,0))
        self.assertEqual(through[-1],(-3,1,2))
        self.assertGreater(len(through),5)

    @unittest.skipUnless(os.environ.get('ORIGINS_AUDIT_WORKSPACE'),'set exact fixture root')
    def test_two_exact_distinct_native_beds_and_retreats(self):
        w=Path(os.environ['ORIGINS_AUDIT_WORKSPACE'])
        f=w/'origins-stage33-fixtures'
        inp=(f/'ten-fields/ORIGINS-Ten-Fields-Terrain.zip',
             f/'cistern-outwash-pinned/Cistern-Outwash-Private.zip',
             f/'reviewed-six/ORIGINS-Private-Reviewed-Six-Rehearsal.zip',
             w/'origins-outwash-survey/Outwash-Maintenance-Survey-Private.zip',
             w/'origins-canonical-approved-trial/catalog.json',
             w/'fabric-cache-vetted.UIDN6u3a/cache-tree/mods/Cobblemon-fabric-1.8.4+1.21.1.jar')
        proofs,comparison=geometry(*inp)
        self.assertEqual(comparison['emberScrapeObservation'],236)
        self.assertEqual(comparison['scoriaApproach'],302)
        self.assertEqual(sorted(comparison['scoriaCopperWorkFaces'].values()),[308,342,346])
        for key,material,cost,steps,survey,copper,types in (
                ('silt-verge','clay',111,5,22,115,['normal',None]),
                ('basalt-shoulder','basalt',198,4,17,157,['ground','rock'])):
            p=proofs[key]; site=SITES[key]
            self.assertEqual(len(p['pins']),10)
            self.assertEqual({r[3] for r in p['pins'][1:]},{material})
            self.assertEqual(len(p['withdraw'])-1,steps)
            self.assertEqual(p['dryHomeEdges'],cost)
            self.assertEqual((p['minBedProtection'],p['minSurveyProtection'],p['minCopperProtection']),(6,survey,copper))
            self.assertEqual(p['registryType'],types)
            data=build(p,site,comparison)
            ns=site['ns']
            body=''.join(data.values())
            self.assertEqual(body.count('$spawnpokemon'),1)
            self.assertIn(f'$spawnpokemon $(species) level={site["level"]} uncatchable',body)
            self.assertIn(f'owzp_lv matches {site["profile_min"]}..3',data[f'data/{ns}/function/eligible.mcfunction'])
            self.assertIn('owz_realm=3',data[f'data/{ns}/function/eligible.mcfunction'])
            self.assertNotIn('loot give',body)
            self.assertNotIn('kill @',body)
            parser_only=build(p,site,comparison,stock=True)
            self.assertNotIn('$spawnpokemon',''.join(parser_only.values()))
            self.assertFalse(any('/tags/function/' in n for n in parser_only))
        with self.assertRaisesRegex(ValueError,'Incorrect input digest'):
            geometry(inp[1],*inp[1:])


if __name__=='__main__':
    unittest.main()
