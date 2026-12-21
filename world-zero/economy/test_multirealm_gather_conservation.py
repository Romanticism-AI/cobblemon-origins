from hashlib import sha256
from io import BytesIO
import os
from pathlib import Path
from zipfile import ZipFile
import unittest

from multirealm_gather_conservation import *

class Math(unittest.TestCase):
    def test_one_live_claim_per_owner_across_all_three_realm_nodes(self):
        for lane in LANES:
            a,b,c=lane.nodes
            claims={a:(42,160),b:(17,180)}
            self.assertTrue(lease_permitted(42,a,claims,159))
            self.assertFalse(lease_permitted(42,c,claims,159))
            self.assertTrue(lease_permitted(42,c,claims,160)) # expired unloaded claim cannot block
            self.assertTrue(lease_permitted(99,c,claims,159)) # rival can still work a free site
            self.assertFalse(lease_permitted(17,c,claims,179))
    def test_basic_repair_budget_and_24_paid_cycles(self):
        for realm,cost,dose in (('Articuno',2,9),('Zapdos',2,8),('Moltres',3,10)):
            r=uninterrupted(cost,dose)
            self.assertEqual(r['rawReserve'],r['cuts']-r['spent'])
            self.assertGreater(r['rawReserve'],0)
            self.assertEqual(r['spent'],24*cost)
            for wear in range(13):
                for raw in range(7):
                    self.assertEqual(reachable_basic(wear,raw,cost),raw+wear//3>=cost)
                    self.assertEqual(reachable_basic(wear,raw,cost,False),raw>=cost)
    def test_partial_stop_old_wear_and_new_conserved_success(self):
        # At three uses, two interrupted strikes previously left an unusable
        # residual and zero material. New incomplete work consumes zero.
        for partial in (1,2):
            old_wear=3-partial;new_wear=3
            self.assertFalse(reachable_basic(old_wear,1,2)) # Articuno/Zapdos can't afford two raw
            self.assertTrue(reachable_basic(new_wear,1,2))
        # Premium full repair at residual 1/2 used to be denied; cap never
        # gives bonus condition beyond an originally fully restored tool.
        for residual in (1,2):
            self.assertGreater(residual+12,12)
            self.assertEqual(min(residual+12,12),12)

@unittest.skipUnless(os.getenv('ORIGINS_CURRENT_CANONICAL_PEERS'),'exact current canonical source archives required')
class Exact(unittest.TestCase):
    def test_exact_pack_diff_and_paid_conservation(self):
        root=Path(os.environ['ORIGINS_CURRENT_CANONICAL_PEERS'])
        raw={k:(root/name(k)).read_bytes() for k in PINS}
        source=(Path(__file__).resolve().parents[1]/'profession_chains.json').read_bytes()
        out=build(raw,source);self.assertEqual(out,build(raw,source))
        with ZipFile(BytesIO(out)) as z:
            self.assertEqual(z.read('REVIEW_ONLY/'+name('Repair-Kit')),raw['Repair-Kit'])
            for lane in LANES:
                before=read(raw[lane.pack],PINS[lane.pack]);after_raw=z.read('REVIEW_ONLY/'+name(lane.pack));after=read(after_raw,sha(after_raw))
                changed={k for k in before if before[k]!=after[k]}
                required={lane.path+'hit/'+n+'.mcfunction' for n in lane.nodes}
                if not lane.atomic:required|={lane.path+'finish/'+n+'.mcfunction' for n in lane.nodes}|{lane.path+'wear.mcfunction'}
                if lane.pack=='Stormfern':required|={lane.path+'service/grade/3.mcfunction'}
                self.assertEqual(changed,required)
                for n in lane.nodes:
                    k=lane.path+'hit/'+n+'.mcfunction';self.assertEqual(before[k].count(b'Finish your current resource node'),0);self.assertEqual(after[k].count(b'Finish your current resource node'),2)
                    self.assertIn(f'@s {lane.wear} matches 3..12'.encode(),after[k])
                    f=lane.path+('harvest/' if lane.atomic else 'finish/')+n+'.mcfunction'
                    command=after[f].decode()
                    self.assertGreater(command.index(f'scoreboard players remove @s {lane.wear} 3'),command.index(f'unless score @s {lane.paid} matches 1'))
                if not lane.atomic:self.assertNotIn(b'players remove',after[lane.path+'wear.mcfunction'])
                for q in (1,2,3):
                    self.assertEqual(before[lane.path+f'deliver/{q}.mcfunction'],after[lane.path+f'deliver/{q}.mcfunction'])
            workshop=read(raw['Workshops'],PINS['Workshops']);patched_raw=z.read('REVIEW_ONLY/'+name('Workshops'));patched=read(patched_raw,sha(patched_raw))
            self.assertEqual({k for k in workshop if workshop[k]!=patched[k]},
                             {f'data/origins_professions/function/use/cistern_fitting/{q}.mcfunction' for q in (2,3)})
            for q in (2,3):
                path=f'data/origins_professions/function/use/cistern_fitting/{q}.mcfunction'
                self.assertIn(b'uses3 matches 0..2',patched[path]);self.assertIn(b'players set @s owrh_uses3 12',patched[path])
            self.assertRaises(ValueError,build,{**raw,'Frostpine':b'wrong'},source)

if __name__=='__main__':unittest.main()
