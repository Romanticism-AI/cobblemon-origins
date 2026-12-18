"""Exact geometry and pure command-contract regression; no game boot."""
import argparse,json,os
from pathlib import Path
import unittest
from ashen_crown_traverse import compile_pack,NS

class CrownTraverse(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        host=os.environ.get('ORIGINS_ASHEN_TRAVERSE_HOST')
        proof=os.environ.get('ORIGINS_ASHEN_TRAVERSE_PROOF')
        if not host or not proof:
            raise unittest.SkipTest('exact private six and continental Ashen proof required')
        cls.host,cls.proof=Path(host),Path(proof)
        cls.pack=compile_pack(cls.host,cls.proof)
    def fn(self,name):
        return self.pack[f'data/{NS}/function/{name}.mcfunction'].decode()
    def test_exact_trace_and_no_award_commands(self):
        p=json.loads(self.pack['origins-ashen-crown-traverse-evidence.json'])
        self.assertEqual(p['adjacentRouteSteps'],[43,37])
        self.assertEqual(p['retreatPathSteps'],[58,85,122])
        self.assertFalse(p['nativeRunVerified'])
        for k,v in self.pack.items():
            if k.endswith('.mcfunction'):
                for term in ('setblock','fill ','summon','loot ','advancement grant','experience ',' give ',' tp ',' tag '):
                    self.assertNotIn(term,v.decode())
    def test_default_off_and_double_player_fail_closed(self):
        self.assertIn('operator/disarm',self.fn('load'))
        self.assertIn('unless score #armed owct_ctl matches 1',self.fn('tick'))
        self.assertIn('score @s owct_role matches 1.. run return 0',self.fn('receive'))
        for term in ('owz_realm=3,owpa_home=3','owzp_lv=10','if score @s owct_stamp = @s owct_leave',
                     'if score @s owct_run = #serial owct_ctl','score #lost owct_ctl matches 30..',
                     'score #remaining owct_ctl matches ..0'):
            self.assertIn(term,self.fn('lease'))
        self.assertIn('function '+NS+':reset',self.fn('finish'))
        self.assertEqual(self.pack,compile_pack(self.host,self.proof))

if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('host',type=Path);p.add_argument('proof',type=Path)
    args=p.parse_args()
    os.environ['ORIGINS_ASHEN_TRAVERSE_HOST']=str(args.host)
    os.environ['ORIGINS_ASHEN_TRAVERSE_PROOF']=str(args.proof)
    unittest.main(argv=[__file__])
