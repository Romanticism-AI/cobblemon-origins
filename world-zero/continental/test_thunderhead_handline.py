"""Exact hosted/source geometry, two-cell ownership and reset commands."""
import json
from pathlib import Path
import re
import sys
from tempfile import TemporaryDirectory
import unittest

import thunderhead_handline as hand

class Handline(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.files,cls.report=hand.pack(*INPUTS)

    def mc(self,name):
        return self.files[f'data/{hand.NS}/function/{name}.mcfunction'].decode()

    def test_exact_native_floor_landings_and_wayfinding(self):
        expected={(2044,138,-975):'air',(2044,139,-975):'air',(2044,137,-975):'tuff',
                  (2044,138,-976):'andesite',(2044,139,-976):'tuff',
                  (2044,140,-976):'air',(2044,141,-980):'polished_tuff'}
        self.assertEqual(hand.native_cells(INPUTS[2],expected),expected)
        self.assertEqual(self.report['ordinary_ascent_without_ladder_steps'],33)
        self.assertEqual(self.report['upper_dry_route'][-1],hand.ROAD)
        self.assertEqual(self.report['ladder_rise'],2)
        self.assertTrue(self.report['no_walkway_removed'])
        self.assertNotEqual(self.report['array_contact'],hand.TOP)

    def test_two_cells_and_physical_states_only(self):
        compiled='\n'.join(v.decode() for k,v in self.files.items() if k.endswith('.mcfunction'))
        mutations=re.findall(r'setblock ((?:-?\d+ ){3})([^\n]+)',compiled)
        self.assertEqual(len(mutations),4)
        self.assertEqual({tuple(map(int,raw.split())) for raw,_ in mutations},set(hand.RUNGS))
        self.assertEqual({args for _,args in mutations},{hand.LADDER+' keep','minecraft:air replace'})
        for banned in ('teleport ',' tp ','fill ','damage ','effect ','loot ','give ','ocs_','owzp_xp','owzp_pt','forceload '):
            self.assertNotIn(banned,compiled)
        self.assertIn('owhl_ctl matches 1',self.mc('deploy'))
        for x,y,z in hand.RUNGS:
            self.assertIn(f'block {x} {y} {z} minecraft:air',self.mc('shape'))
            self.assertIn(f'if block {x} {y} {z} {hand.LADDER} run setblock',self.mc('retract/safe'))

    def test_deployment_and_guarded_retraction_contract(self):
        self.assertIn('#armed owhl_ctl 0',self.mc('load'))
        for condition in ('owca_gate','owpa_gate','OnGround:1b','gamemode=adventure','owzp_lv=6..10',
                          'owz_realm=2','owpa_home=2','owpa_slot1=1','owca_death=0','2044.5','-975.5'):
            self.assertIn(condition,self.mc('request'))
        self.assertIn('unless function '+hand.NS+':shape',self.mc('request'))
        self.assertIn('score #owned owhl_ctl matches 1',self.mc('retract/safe'))
        self.assertIn('if entity @a[x=2044.5,y=139,z=-975.5,distance=..4] run return 0',self.mc('retract/safe'))
        self.assertLess(self.mc('retract/safe').index('matches 1'),self.mc('retract/safe').index('setblock'))
        self.assertLess(self.mc('retract/safe').index('distance=..4'),self.mc('retract/safe').index('setblock'))
        self.assertIn('owhl_ctl 0',self.mc('operator/disarm'))
        self.assertIn('retract/safe',self.mc('tick'))

    def test_exact_source_checks_and_deterministic_zip(self):
        with TemporaryDirectory() as d:
            root=Path(d);a,b=root/'a.zip',root/'b.zip'
            hand.export(*INPUTS,a);hand.export(*INPUTS,b)
            self.assertEqual(a.read_bytes(),b.read_bytes())
            fake=root/'mutated.json';fake.write_bytes(INPUTS[0].read_bytes()+b' ')
            with self.assertRaisesRegex(ValueError,'Unreviewed exact'):
                hand.verify(fake,*INPUTS[1:])

if __name__=='__main__':
    INPUTS=tuple(map(Path,sys.argv[1:]))
    if len(INPUTS)!=3:
        raise SystemExit('usage: test_thunderhead_handline.py STORM_12 JOB_PROOF EXACT_REHEARSAL')
    unittest.main(argv=sys.argv[:1],verbosity=2)
