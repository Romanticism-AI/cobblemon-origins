import unittest
from realm_route_parity import report, REALMS


class RouteParityTest(unittest.TestCase):
    def setUp(self):
        self.pin='e'*64
        self.plan=dict(status='reserve_only_not_a_built_or_playable_continent',
                        generated_blocks=0,installed=False,
                        territory={r:dict(cells=100,envelope_fill=.75,
                                          shared_chunk_edge_components=1) for r in REALMS})
        self.proof=dict(sha256=self.pin,region_readback_verified=True,native_minecraft_decode=True,
                        milestone_approaches_reachable=9,
                        home_progression_steps={r:{'3':100,'6':200,'10':400} for r in REALMS})

    def test_boundary_and_distinct_counts(self):
        self.plan['territory']['zapdos']['cells']=125
        self.proof['home_progression_steps']['articuno']['10']=520
        data=report(self.plan,self.proof,self.pin)
        self.assertTrue(data['within_both_targets'])
        self.assertEqual(data['reserved_territory']['max_relative_gap_percent'],25)
        self.assertEqual(data['authored_dry_approach']['10']['max_relative_gap_percent'],30)
        self.assertIn('real-player travel time',data['excludes'])

    def test_targets_fail_independently(self):
        self.plan['territory']['zapdos']['cells']=126
        data=report(self.plan,self.proof,self.pin)
        self.assertFalse(data['within_both_targets'])
        self.assertTrue(data['authored_dry_approach']['10']['within_target'])
        self.plan['territory']['zapdos']['cells']=100
        self.proof['home_progression_steps']['articuno']['10']=521
        data=report(self.plan,self.proof,self.pin)
        self.assertTrue(data['reserved_territory']['within_target'])
        self.assertFalse(data['within_both_targets'])

    def test_reject_unbound_square_and_boolean_steps(self):
        with self.assertRaisesRegex(ValueError,'exact geometry'):
            report(self.plan,self.proof,'a'*64)
        self.plan['territory']['zapdos']['envelope_fill']=1
        with self.assertRaisesRegex(ValueError,'non-rectangular'):
            report(self.plan,self.proof,self.pin)
        self.plan['territory']['zapdos']['envelope_fill']=.82
        self.proof['home_progression_steps']['articuno']['3']=True
        with self.assertRaisesRegex(ValueError,'approach counts'):
            report(self.plan,self.proof,self.pin)
