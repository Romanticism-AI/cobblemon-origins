import os
from pathlib import Path
import unittest
from gustbreak_private_habitats import SITES, build, verify

class Gustbreak(unittest.TestCase):
    def test_separate_dormant_one_shot_and_selection(self):
        namespaces=set()
        for site in SITES.values():
            x,y,z=site['bed']
            p={'pins':[(*site['stand'],'tuff'),*[(a,y,c,site['material'])
               for a in range(x-1,x+2) for c in range(z-1,z+2)]]}
            f=build(p,site)
            base=f"data/{site['ns']}/function/"
            namespaces.add(base)
            self.assertIn('owzp_lv matches 6..10',f[base+'eligible.mcfunction'])
            self.assertIn('owz_realm=2',f[base+'eligible.mcfunction'])
            self.assertIn(site['prefix']+'_gate 0',f[base+'load.mcfunction'])
            bed=f[base+'bed.mcfunction']
            self.assertIn('distance=..8',bed)
            self.assertEqual(bed.count('minecraft:air'),27)
            self.assertLess(bed.index('_spent 1'),bed.index(':native_spawn'))
            self.assertIn('level='+str(site['level'])+' uncatchable',f[base+'native_spawn.mcfunction'])
            self.assertFalse(any('/tags/' in k for k in build(p,site,stock=True)))
            self.assertFalse(any(t in ''.join(f.values()) for t in ('loot give','experience add','kill @e','setblock ')))
        self.assertEqual(len(namespaces),2)

    @unittest.skipUnless(os.getenv('ORIGINS_GUSTBREAK_WORKSPACE'),'exact native evidence not staged')
    def test_native_actual_stands_margins_and_retreat(self):
        b=Path(os.environ['ORIGINS_GUSTBREAK_WORKSPACE'])
        for key,result in [('moss-lee',(15,10,6)),('basalt-shoulder',(13,6,4))]:
            p=verify(b/'origins-zapdos-windmoor/Gustbreak-Moor-Private.zip',
                     b/'origins-stage33-fixtures/reviewed-six/ORIGINS-Private-Reviewed-Six-Geometry.zip',
                     b/'origins-canonical-approved-trial/catalog.json',SITES[key])
            self.assertEqual(tuple(p[k] for k in ('retreat_steps','min_horizontal_margin','observation_horizontal_margin')),result)
            self.assertFalse(p['encounter_approved'])

if __name__=='__main__':unittest.main()
