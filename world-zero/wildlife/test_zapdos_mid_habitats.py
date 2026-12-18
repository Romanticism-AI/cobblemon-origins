import os
from pathlib import Path
import unittest

from zapdos_mid_habitats import SITES, build, verify


class ZapdosMidHabitat(unittest.TestCase):
    @unittest.skipUnless(os.environ.get('ORIGINS_AUDIT_WORKSPACE'),'set exact fixture root')
    def test_signed_middle_bracket_native_terrain_role_and_reserves(self):
        w=Path(os.environ['ORIGINS_AUDIT_WORKSPACE'])
        args=(w/'origins-stage33-fixtures/ten-fields/ORIGINS-Ten-Fields-Terrain.zip',
              w/'origins-canonical-approved-trial/macro/reedglass-fulgar/Reedglass-Fulgar-Approach-Proof.json',
              w/'origins-canonical-approved-trial/catalog.json',
              w/'fabric-cache-vetted.UIDN6u3a/cache-tree/mods/Cobblemon-fabric-1.8.4+1.21.1.jar')
        actual,bracket=verify(*args)
        self.assertEqual((bracket['reedglassApproach'],bracket['fulgarApproach']),(2076,4100))
        for key,edges,eye,step,road,ore,contact,material in (
                ('fracture-lee',2349,6.398,10,7,487,311,'andesite'),
                ('haul-brow',3846,6.004,9,10,894,2027,'basalt')):
            p=actual[key]; expected=SITES[key]
            self.assertEqual((p['dryHomeEdges'],p['eyeDistance'],len(p['withdraw'])-1),(edges,eye,step))
            self.assertEqual(p['signedTrailIndex'],contact)
            self.assertEqual(p['minProtectedDistances']['road'],road)
            self.assertEqual(p['minProtectedDistances']['signedResource'],ore)
            self.assertGreaterEqual(sum(q[-1]==material for q in p['pins'][1:]),8)
            self.assertEqual(len(p['pins']),10)
            self.assertEqual(p['registryType'],expected['typed'])
            self.assertEqual(p['stageII'],'agent_reviewed')
            self.assertFalse(p['runtimeTested'])
        with self.assertRaisesRegex(ValueError,'Incorrect input digest'):
            verify(args[1],*args[1:])

    def test_separate_off_authority_no_awards_or_advances(self):
        for s in SITES.values():
            x,y,z=s['route'][0]
            p=dict(pins=[(*s['stand'],'tuff'),*[(a,y,c,s['material']) for a in range(x-1,x+2)
                                                 for c in range(z-1,z+2)]])
            f=build(p,s,{})
            ns=s['ns']
            lines=''.join(v for k,v in f.items() if k.endswith('.mcfunction'))
            self.assertEqual(lines.count('$spawnpokemon'),1)
            self.assertIn(f'level={s["level"]} uncatchable',lines)
            self.assertIn('owz_realm=2',f[f'data/{ns}/function/eligible.mcfunction'])
            self.assertIn(f'owzp_lv matches {s["profile_min"]}..6',f[f'data/{ns}/function/eligible.mcfunction'])
            self.assertIn(f'scoreboard players set #pilot {s["prefix"]}_spent 1',lines)
            self.assertIn(f'scoreboard players set #pilot {s["prefix"]}_gate 0',lines)
            for bad in ('setblock','kill @','experience add','give @','set @s owzp_lv','loot give'):
                self.assertNotIn(bad,lines)
            stock=build(p,s,{},stock=True)
            self.assertNotIn('$spawnpokemon',''.join(stock.values()))
            self.assertFalse(any('/tags/function/' in n for n in stock))


if __name__=='__main__':
    unittest.main()
