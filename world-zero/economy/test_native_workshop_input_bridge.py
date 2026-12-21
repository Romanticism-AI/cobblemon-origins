"""Exact current native Workshop UI/input bridge, never actual host or spend."""
import json,os,unittest
from io import BytesIO
from pathlib import Path
from zipfile import ZipFile
import native_workshop_input_bridge as b
import test_workshop_native_cas as f
class Bridge(unittest.TestCase):
 @classmethod
 def setUpClass(cls):
    f.Workshop.setUpClass();path=os.getenv('ORIGINS_ICEGLASS_PHYSICAL_SHELF')
    if not path:raise unittest.SkipTest('exact physical shelf required')
    cls.raw=b.build(Path(path).read_bytes(),Path(os.environ['ORIGINS_WORKSHOP_GRAPH']).read_bytes(),f.Workshop.workshop)
    with ZipFile(BytesIO(cls.raw)) as z:cls.files={n:z.read(n).decode() for n in z.namelist()}
 def fn(self,k):return self.files[f'data/{b.NS}/function/{k}.mcfunction']
 def test_exact24_routes_off_and_no_writer(self):
    self.assertEqual(b.h(self.raw),'c6cba140e9bb7e4cbb237df9727f05f2d16eb287dd1ae06b04be3f142267c1a6')
    meta=json.loads(self.files['origins-native-workshop-input.json']);self.assertEqual(len(meta['orders']),24);self.assertFalse(meta['active']);self.assertFalse(meta['mutationAuthority'])
    self.assertIn('scoreboard players set #native_host owfn_host 0',self.fn('load'));self.assertIn('scoreboard players set #armed owfn_gate 0',self.fn('load'))
    for r in b.REALMS:self.assertIn(f'score #{r} owrp_gate matches 0',self.fn('tick'))
    allcmd='\n'.join(self.files.values());self.assertNotIn('item modify',allcmd);self.assertNotIn('item replace',allcmd);self.assertNotIn('effect give',allcmd);self.assertNotIn('scoreboard players reset * owfn_pending',allcmd)
 def test_fresh_profile_and_owner_mailbox_written_last(self):
    meta=json.loads(self.files['origins-native-workshop-input.json'])
    for realm in b.REALMS:
      profile='owze_id' if realm=='articuno' else 'owrh_id';r=self.fn('request/'+realm)
      self.assertIn(f'owfn_oldprofile = @s {profile}',r);self.assertIn('owfn_oldleave = @s owfn_leave',r);self.assertIn('owfn_seen matches 0..',r)
      for code,order in meta['orders'].items():
        if order['realm']!=realm:continue
        s=self.fn('stamp/'+code);self.assertIn(f'owfn_profile = @s {profile}',s);self.assertLess(s.index('owfn_p_leave = @s owfn_leave'),s.index('scoreboard players set @s owfn_pending'))
        self.assertIn('if score @s owfn_pending matches 1.. run return 0',s)
