import json
import unittest
from io import BytesIO
from zipfile import ZipFile
from hashlib import sha256

from iceglass_commercial_workface import compile_pack, check_geometry, NS, STORE, ORDERS

class Bridge(unittest.TestCase):
    def setUp(self):
        self.raw=compile_pack()
        with ZipFile(BytesIO(self.raw)) as z:self.f={k:z.read(k).decode() for k in z.namelist()}
    def fn(self,k):return self.f[f'data/{NS}/function/{k}.mcfunction']
    def test_default_off_and_no_transaction_authority(self):
        self.assertEqual(compile_pack(),self.raw)
        state=json.loads(self.f['origins-iceglass-commercial-input.json'])
        self.assertFalse(state['active']);self.assertFalse(state['nativeHostMounted'])
        self.assertFalse(state['mutationAuthority'])
        self.assertIn('scoreboard players set #armed owic_gate 0',self.fn('load'))
        self.assertIn('scoreboard players set #native_host owic_host 0',self.fn('load'))
        all_cmd='\n'.join(self.f.values())
        for forbidden in (' run give ',' run clear ','item replace','item modify','owzf.qualified','owzf_mining','origins_forge_training'):
            self.assertNotIn(forbidden,all_cmd)
        self.assertNotIn('data remove storage '+STORE+' request',all_cmd)
        self.assertNotIn('scoreboard players set #native_host owic_host 1',all_cmd)
    def test_live_exact_ground_stance_and_profile(self):
        profile=self.fn('profile')
        for token in ('OnGround:1b','DeathTime:0s','owxmf_west = @s owze_id','owxmf_lee = @s owze_id','owxmf_upper = @s owze_id','owzp_lv matches 6 if score @s owzp_xp matches 15..20'):
            self.assertIn(token,profile)
        self.assertIn('block -1694 86 -1967 minecraft:terracotta',self.fn('shape'))
        self.assertIn('block -1693 83 -1967 minecraft:andesite',self.fn('shape'))
        self.assertIn('x=-1692.5,y=84,z=-1966.5,distance=..0.72',self.fn('native/strike'))
        self.assertIn('origins_private_forge_shelf:attempt/verified_work',self.fn('bench/eligible'))
        self.assertIn('owic_oldleave = @s owic_leave',self.fn('bench/choose'))
    def test_native_event_kept_before_owner_context_and_busy_refusal(self):
        native=self.fn('native/open')
        self.assertLess(native.index('attack.timestamp'),native.index('on attacker at @s'))
        self.assertIn('attack.player',native)
        self.assertIn('entity @s UUID',native)
        strike=self.fn('native/strike')
        self.assertLess(strike.index('if data storage '+STORE+' request'),strike.index('request set value'))
        self.assertIn('request.hitTick set from storage',strike)
        self.assertIn('origins_forge:{tier:2,realm:1,commercial:1b}',strike)
        self.assertIn('request.complete set value 1b',self.fn('request/stamp'))
        self.assertTrue(self.fn('request/stamp').endswith('request.complete set value 1b\n'))
        self.assertIn('if score #marker owic_count matches 1',self.fn('tick'))
    def test_all_bench_actions_fixed_and_request_only(self):
        for order,(action,grade) in ORDERS.items():
            f=self.fn('bench/order/'+str(order))
            self.assertIn(f'action:"{action}",grade:{grade}',f)
            self.assertIn('if data storage '+STORE+' request run return 0',f)
            self.assertIn('function '+NS+':request/stamp',f)
        self.assertIn('score @s owic_age matches 0..1',self.fn('bench/choose'))
        self.assertIn('trigger owic_order set 1',self.fn('bench/desk'))
        with self.assertRaisesRegex(ValueError,'exact reviewed'):check_geometry(b'not a native archive')

if __name__=='__main__':unittest.main()
