from pathlib import Path
import json
import os
import unittest

from canonical_arrival import inputs, REALMS
import canonical_workshops as workshop


class CanonicalWorkshop(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        if root:=os.environ.get('ORIGINS_EVIDENCE_ROOT'):
            p=Path(root)
            cls.courts,_=inputs(p/'landmarks',p/'neutral')
        else:
            cls.courts={r:{'code':t[0],'anchor':t[4],'pad':[(t[4][0],t[4][1]-1,t[4][2],'stone')]} for r,t in REALMS.items()}
        cls.files=workshop.build(json.loads(workshop.recipes.BASE.read_text()),cls.courts)

    def test_disarmed_and_no_legacy_mode(self):
        self.assertNotIn('#build owz_state',self.files['tick'])
        self.assertEqual(self.files['tick'].count('#armed owca_gate matches 1'),3)
        for realm in REALMS:
            self.assertIn(f'set #{realm} owrp_gate 0',self.files['load'])
            self.assertNotIn(f'set #{realm} owrp_gate 1',self.files['load'])
        self.assertIn('reset * owrp_input',self.files['load'])
        self.assertEqual(self.files['bridge/skinning'].strip(),'return 0')

    def test_per_realm_exact_court_support_and_craft_proximity(self):
        for realm,info in self.courts.items():
            x,y,z=info['anchor']
            self.assertIn(f'x={x+.5},y={y},z={z+.5},distance=..3',self.files['player/'+realm])
            for u,v,w,block in info['pad']:
                self.assertIn(f'block {u} {v} {w} minecraft:{block}',self.files['court/'+realm])

    def test_uses_genuine_stock_and_no_xp(self):
        f=''.join(self.files.values())
        self.assertIn('origins_forge:',f)
        self.assertIn('origins_realm_harvest:',f)
        self.assertNotIn('owzc_xp',f)
        self.assertNotIn('owzp_xp',f)
        self.assertNotIn('summon ',f)


if __name__=='__main__':
    unittest.main()
