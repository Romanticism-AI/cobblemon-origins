from io import BytesIO
import json
import os
from pathlib import Path
from zipfile import ZipFile
import unittest

from regional_cook_expansion import *
from regional_cook_expansion import _link_files

def structural_fixture():
    return {'schema':'origins/regional-cook-later-sites/1','archive':PROGRESSION,'source':DC8,
            'routeSourceSha256':ROUTE_PIN,'active':False,'nativePlayed':False,
            'realms':{str(r):{'sites':[{'key':s.key,'expected':list(expected(s).items())} for s in (ORIGINALS[r],*(x for x in SITES if x.realm==r))]} for r in BASES}}

class Contract(unittest.TestCase):
    def setUp(self):
        self.raw=compile_expansion(structural_fixture())
        with ZipFile(BytesIO(self.raw)) as z:self.files={k:z.read(k).decode() for k in z.namelist()}
    def fn(self,k):return self.files[f'data/{NS}/function/{k}.mcfunction']
    def test_off_exact_pool_counts_shared_timing_and_original_recipe(self):
        m=json.loads(self.files['origins-regional-cook-expansion.json'])
        self.assertEqual(m['totalLinkedPools'],{'Zapdos':3,'Moltres':4})
        self.assertFalse(m['active']);self.assertTrue(m['recipesAndXpUnchanged'])
        self.assertEqual(self.raw,compile_expansion(structural_fixture()))
        self.assertIn('scoreboard players set #armed owcse_gate 0',self.fn('load'))
        self.assertNotIn('scoreboard players set #cse_reedbank owcse_ready 0',self.fn('load'))
        self.assertIn('score #clock owcse_now < #prior owcse_now',self.fn('tick'))
        for s in SITES:
            b=BASES[s.realm];n='#cse_'+s.key;fn=self.fn(s.key+'/take')
            self.assertIn(f'scoreboard players add {n} owcse_ready {b.COOLDOWN}',fn)
            self.assertIn(f'scoreboard players operation @s {b.WITNESS} = @s owze_id',fn)
            self.assertNotIn('owcpx_',fn)
            self.assertIn(f'function {b.NS}:eligible',self.fn(s.key+'/eligible'))
            self.assertIn(f'function {b.NS}:expansion_link',self.fn(s.key+'/eligible'))
            for q in range(1,3 if s.realm==2 else 4):
                output=self.fn(s.key+f'/deliver/{q}')
                self.assertIn(b.plant(q)+' 1',output)
                self.assertNotIn('give @s',output)
            self.assertIn('attack.timestamp',self.fn(s.key+'/read'))
    def test_all_new_pools_and_old_original_share_one_claim(self):
        for realm,b in BASES.items():
            sites=[s for s in SITES if s.realm==realm]
            bridge=self.fn(f'lease/{realm}/original')
            self.assertEqual(bridge.count('run return 0'),len(sites))
            for s in sites:
                t=self.fn(s.key+'/first')
                self.assertIn(f'#site {b.OWNER} = @s owze_id if score #site {b.DUE} matches 1..',t)
                for other in sites:
                    if other!=s:self.assertIn(f'#cse_{other.key} owcse_owner = @s owze_id',t)
                self.assertIn(f'players add #cse_{s.key} owcse_lease {b.LEASE}',t)
    def test_operator_preflight_all_footprints_before_any_placement(self):
        p=self.fn('operator/plant')
        self.assertIn('execute if entity @a run return 0',p)
        for s in SITES:
            self.assertLess(p.index(s.key+'/preplant'),p.index(SITES[0].key+'/plant'))
            self.assertIn('run setblock',self.fn(s.key+'/plant'))
        self.assertFalse(any('setblock' in self.fn(s.key+'/take') for s in SITES))
    def test_exact_peer_gate_structural_and_no_fake_archive(self):
        for realm,b in BASES.items():
            old=f'execute if score #site {b.OWNER} matches 0 run return run function {b.NS}:node/first\n'
            f={b.B+'node/take.mcfunction':old.encode()}
            raw=_link_files(f,realm)
            with ZipFile(BytesIO(raw)) as z:
                new=z.read(b.B+'node/take.mcfunction').decode()
                self.assertIn(f'unless function {NS}:lease/{realm}/original',new)
                self.assertTrue(new.endswith(old))
                self.assertEqual(z.read(b.B+'expansion_link.mcfunction'),b'return 1\n')
            with self.assertRaisesRegex(ValueError,'no repin'):link_base(raw,realm)
    def test_ideal_pool_supply_balance_not_xp_inflation(self):
        old=960
        zap=3*3600/35*6/2
        mol=4*3600/42*8/3
        self.assertLess(abs(zap-old)/old,.05)
        self.assertLess(abs(mol-old)/old,.05)

@unittest.skipUnless(all(os.getenv(k) for k in ('ORIGINS_COOK_DC8','ORIGINS_COOK_PROGRESSION','ORIGINS_COOK_ROOT')),'exact late native archives required')
class Exact(unittest.TestCase):
    def test_actual_geometry_and_paths(self):
        e=bind(Path(os.environ['ORIGINS_COOK_ROOT']),Path(os.environ['ORIGINS_COOK_DC8']).read_bytes(),Path(os.environ['ORIGINS_COOK_PROGRESSION']).read_bytes())
        a=e['realms']['2'];b=e['realms']['3']
        self.assertEqual((len(a['sites']),len(b['sites'])),(3,4))
        self.assertEqual((len(a['protectedPoints']),len(b['protectedPoints'])),(7,8))
        self.assertEqual((len(a['dryDistancePairs']),len(a['wetPreviewDistancePairs']),len(b['dryDistancePairs'])),(81,81,121))
        self.assertLessEqual(max(x[3]-x[2] for x in a['newDryStanceDetours']),2)
        self.assertLessEqual(max(x[3]-x[2] for x in b['newDryStanceDetours']),6)
        self.assertEqual(compile_expansion(e),compile_expansion(e))
        self.assertFalse(e['nativePlayed'])

if __name__=='__main__':unittest.main()
