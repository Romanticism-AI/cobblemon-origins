import json
import os
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from zipfile import ZipFile

from canonical_blackglass import (COOLDOWN, HITS, STOCK, RECIPE_BASE, WEAR,
                                 bind, build, write)
from blackglass_copper_hosts import NODES

ROOT = os.environ.get('ORIGINS_EVIDENCE_ROOT')
STATIC = [dict(id=name, host=host, standing_feet=foot, host_base=support, standing_floor=support)
          for name,host,foot,support in NODES]


class BlackglassTests(unittest.TestCase):
    def test_dormant_without_geometry(self):
        f=build()
        self.assertEqual({'load','tick'},set(f))
        self.assertIn('#armed owxb_gate 0',f['load'])
        self.assertEqual(f['tick'],'return 0\n')

    def test_private_activation_preserves_exact_voxels(self):
        f=build(STATIC)
        self.assertEqual(3,f['operator/arm'].count(':ore/'))
        self.assertIn('if entity @a run return 0',f['operator/place_hosts'])
        self.assertLess(f['operator/place_hosts'].rindex(':empty_or_existing/'),
                        f['operator/place_hosts'].index(':place/'))
        self.assertNotIn('setblock',''.join(f[k] for k in f if not k.startswith('place/')))
        for k,h,p,_ in NODES:
            write_world=f['place/'+k]
            self.assertIn(f'setblock {" ".join(map(str,h))} minecraft:copper_ore keep',write_world)
            self.assertIn('if entity @a run return 0',write_world)
            self.assertIn(f'if function origins_canonical_blackglass:ore/{k}',f['tick'])
            self.assertIn('on attacker',f['node/'+k])
            self.assertIn('owz_realm=3',f['node/'+k])
            self.assertIn('tag=owxt.issued,tag=owrh.issued3',f['node/'+k])
            self.assertIn('custom_model_data=423232',f['node/'+k])
        for gate in ('owca_gate','owpa_gate','owxt_gate','owxb_gate'):
            self.assertIn(f'#armed {gate} matches 1',f['tick'])

    def test_finalize_orders_exact_insertion_before_wear_and_recovery(self):
        f=build(STATIC)
        for k,*_ in NODES:
            h=f['harvest/'+k]
            self.assertIn(f'owxb_owner = @s owrh_id',h)
            self.assertIn('owxb_hits matches 2',f['hit/'+k])
            self.assertNotIn('remove @s owrh_uses3',f['hit/'+k])
            self.assertLess(h.index('unless score @s owxb_placed matches 1'),
                            h.index(f'remove @s owrh_uses3 {WEAR}'))
            self.assertLess(h.index('remove @s owrh_uses3 3'),h.index(f'owxb_due {COOLDOWN}'))
            self.assertIn('owxb_delta matches 8..14',h)
        for q in STOCK:
            handoff=f['deliver/'+str(q)]
            self.assertEqual(36,handoff.count('item replace'))
            self.assertEqual(36,handoff.count('unless items entity @s'))
            self.assertEqual(36,handoff.count(f'custom_model_data=423233'))
            self.assertIn(f'quality:{q},gather:1b',handoff)
            self.assertNotIn('give @s',handoff)

    def test_existing_recipe_works_before_first_or_repeat_repair(self):
        d=json.loads(RECIPE_BASE.read_text())
        recip={a['id']:a['inputs'] for a in d['recipes']}
        demand=recip['blackglass_rivet']['blackglass_copper']+recip['cistern_fitting']['blackglass_copper']
        self.assertEqual(demand,3)
        self.assertEqual(HITS,3)
        self.assertEqual(12//WEAR,4)
        self.assertGreaterEqual(10//WEAR,demand)
        self.assertLess(12-4*WEAR+10,13)
        self.assertEqual(d['items']['cistern_fitting']['cmd'],423244)

    @unittest.skipUnless(ROOT,'Requires the exact Scoria field receipts')
    def test_real_scoria_bidirectional_and_bundled_receipt(self):
        b=bind(Path(ROOT))
        self.assertEqual((99,99),b['dry_gate_steps'])
        self.assertEqual(3,len(b['nodes']))
        self.assertFalse(b['runtime_armed'])
        for n in b['nodes']:
            self.assertGreater(n['ashford_gate_steps_after_placement'],1)
            self.assertGreater(n['ember_scrape_gate_steps_after_placement'],1)
        with TemporaryDirectory() as t:
            out=Path(t)/'blackglass.zip'
            digest=write(out,b)
            self.assertEqual(64,len(digest))
            with ZipFile(out) as z:
                self.assertNotIn(b'\x00',z.read('pack.mcmeta'))
                receipt=json.loads(z.read('origins-canonical-blackglass-evidence.json'))
                self.assertEqual([n['id'] for n in b['nodes']],[n['id'] for n in receipt['nodes']])
                self.assertFalse(receipt['client_verified'])


if __name__ == '__main__':
    unittest.main()
