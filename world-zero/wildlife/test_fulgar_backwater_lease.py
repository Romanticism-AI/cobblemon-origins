from dataclasses import replace
from pathlib import Path
import os
import unittest

from fulgar_backwater_lease import Bank,Sample,NS,bind,build,model,evidence


class BackwaterLease(unittest.TestCase):
    def test_two_real_roles_dry_lease_scenario(self):
        # Test model only, not a native player, score injection or native payout.
        p=Sample(player_level=5); q=Sample(claimant=2,player_level=6)
        bank,wear,yield_=model(p,Bank(),50)
        self.assertEqual((bank.owner,bank.hits,bank.until,wear,yield_),(1,1,150,11,0))
        self.assertEqual(model(q,bank,60),(bank,12,0))
        self.assertEqual(model(replace(p,source=1,wear=11),bank,59),(bank,11,0))
        second,wear,yield_=model(replace(p,wear=11),bank,59)
        self.assertEqual((second.hits,second.precision,wear,yield_),(2,True,10,0))
        self.assertEqual(model(replace(p,wear=10,free_slot=False),second,67),(second,10,0))
        exhausted,wear,yield_=model(replace(p,wear=10),second,68)
        self.assertEqual((exhausted.owner,exhausted.ready,wear,yield_),(0,568,9,2))
        self.assertEqual(model(q,exhausted,567),(exhausted,12,0))
        reaped,wear,yield_=model(q,exhausted,568)
        self.assertEqual((reaped.owner,reaped.source,reaped.hits,wear,yield_),(2,2,1,11,0))

    def test_no_auth_no_rank_no_timing_and_expiry(self):
        for s in (Sample(authenticated=False),Sample(held_tier2=False),Sample(wear=0),
                  Sample(exact_ground=False),Sample(player_level=4),Sample(player_level=7),
                  Sample(armed=False),Sample(claimant=0)):
            self.assertEqual(model(s,Bank(),50),(Bank(),s.wear,0))
        p=Sample()
        b,w,_=model(p,Bank(),50)
        b,w,_=model(replace(p,wear=w),b,56)
        self.assertEqual(model(replace(p,wear=w),b,62),(Bank(),10,0))
        old=Bank(owner=90,source=1,hits=1,last=20,until=120)
        self.assertEqual(model(p,old,119),(old,12,0))
        self.assertEqual(model(p,old,120)[0].owner,1)

    def test_generated_guard_wiring_no_old_material_changes(self):
        root=os.getenv('ORIGINS_CANONICAL_FIXTURE')
        if not root:self.skipTest('Exact canonical source not installed in this running checkout')
        f=build(*bind(Path(root)),{})
        def fn(k):return f[f'data/{NS}/function/{k}.mcfunction']
        self.assertIn('owxsf_origin matches 2',fn('finish/backwater'))
        self.assertIn('owxsf_origin matches 1',fn('hit/bank'))
        self.assertNotIn('owxsf_late_stock',fn('node/backwater'))
        self.assertNotIn('if data entity @s attack',fn('node/backwater'))
        self.assertIn('#markers owbwh_attack matches 1',fn('private/poll'))
        self.assertIn('#tap owbwh_attack = #pulse owxsf_time',fn('private/read_attack'))
        self.assertIn('#consumed owbwh_attack matches 1',fn('private/read_attack'))
        self.assertIn('origins_stormlee_herbalist_tier2:held_tier2',fn('hit/backwater'))
        self.assertIn('score @s owbwh_cap = @s owrh_id',fn('hit/backwater'))
        self.assertIn('owzp_lv=5..6',fn('hit/backwater'))
        self.assertIn('owxsf_quality matches 2..3',fn('finish/backwater'))
        self.assertIn('function '+NS+':deliver/2',fn('finish/backwater'))
        self.assertNotIn(':deliver/1',fn('finish/backwater'))
        self.assertNotIn(':deliver/3',fn('finish/backwater'))
        self.assertIn('owxsf_ready 500',fn('finish/backwater'))
        self.assertIn('scoreboard players reset * owbwh_cap',fn('load'))
        self.assertIn('execute if entity @a run return 0',fn('operator/plant_backwater'))
        for k,v in f.items():
            if k.endswith('.mcfunction'):
                self.assertNotIn('experience add',v)
                self.assertNotIn('scoreboard players set @s owrh_rank',v)
                self.assertNotIn('scoreboard players set @s owbwh_cap 1',v)

    def test_current_qualified_fulgar_requires_both_pins_and_does_not_activate(self):
        args=[os.getenv(k) for k in ('ORIGINS_CURRENT_FULGAR_DRY','ORIGINS_CURRENT_ISSUER','ORIGINS_CANONICAL_FIXTURE')]
        if not all(args):
            self.skipTest('Exact current Fulgar/issuer/canonical fixtures required')
        dry,issuer,root=map(Path,args)
        proof=evidence(dry,issuer,current_qualification=True)
        self.assertFalse(proof['nativeAuthorityAcceptsCurrentPair'])
        self.assertTrue(proof['nativeAuthorityStillRequiresIndependentReview'])
        self.assertEqual(proof['grantedQuality'],2)
        self.assertFalse(proof['independentStock'])
        with self.assertRaises(ValueError):
            evidence(dry,issuer)
        with self.assertRaises(ValueError):
            evidence(dry,dry,current_qualification=True)
        sockets=bind(root)
        old=build(*sockets,{})
        fresh=build(*sockets,proof)
        self.assertEqual({k for k in fresh if fresh[k]!=old[k]},{'origins-fulgar-backwater-lease.json'})


if __name__=='__main__':unittest.main()
