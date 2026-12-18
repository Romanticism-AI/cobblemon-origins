import os
from pathlib import Path
import unittest
from kettlecut_private_habitats import SITES, build, verify

class Kettlecut(unittest.TestCase):
    def test_private_guarded_and_distinct(self):
        for key,s in SITES.items():
            x,y,z=s['route'][0]
            proof={'pins':[(*s['stand'],'tuff'),*[(a,y,c,s['floor']) for a in range(x-1,x+2) for c in range(z-1,z+2)]]}
            f=build(proof,key)
            ns=f"data/{s['ns']}/function/"
            self.assertIn('owzp_lv matches 4..10',f[ns+'eligible.mcfunction'])
            self.assertIn('owz_realm=1',f[ns+'eligible.mcfunction'])
            self.assertIn('_gate 0',f[ns+'load.mcfunction'])
            self.assertEqual(27,f[ns+'bed.mcfunction'].count('minecraft:air'))
            self.assertLess(f[ns+'bed.mcfunction'].index('_spent 1'),f[ns+'bed.mcfunction'].index(':native_spawn'))
            self.assertFalse(any(k.startswith('data/minecraft/tags/') for k in build(proof,key,stock=True)))
            self.assertNotIn('damage ',''.join(f.values()))

    @unittest.skipUnless(os.getenv('ORIGINS_KETTLECUT_WORKSPACE'),'native terrain not staged')
    def test_exact_live_decoded_ecology_geometry(self):
        b=Path(os.environ['ORIGINS_KETTLECUT_WORKSPACE']);f=b/'origins-stage33-fixtures'
        p=verify(f/'eight-fields/ORIGINS-Eight-Fields-Terrain.zip',
                 f/'kettlecut-reach-private/Kettlecut-Reach-Private.zip',
                 f/'reviewed-six/ORIGINS-Private-Reviewed-Six-Rehearsal.zip',
                 b/'origins-canonical-approved-trial/catalog.json')
        self.assertEqual([(v['level'],v['nearest_spruce'],v['minimum_bed_buffer'],v['retreat_steps'])
                          for v in p.values()],[(4,5,6,13),(6,15,7,9)])

if __name__=='__main__':unittest.main()
