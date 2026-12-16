"""Terrain acceptance gates for the additive Quebrada Ciega placement catalogue."""
import unittest

import world


class PlacementContract(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data = world.build()
        cls.content = cls.data['content']
        cls.closed = world.reachable(cls.data)
        cls.opened = world.reachable(cls.data, True)
        cls.voxels = {(x,y,z): m for x,y,z,m in cls.data['blocks']}
        cls.corridor = {(x,z) for route in cls.data['routes'].values() for x,z,_ in route}
        cls.habitats = {h['id']: h for h in cls.content['habitats']}

    def ground(self, point):
        x,z,y = point
        return world.voxel(self.data, self.voxels, x,y,z)

    def above(self, point):
        x,z,y = point
        return world.voxel(self.data, self.voxels, x,y+1,z)

    def corridor_distance(self, point):
        x,z,_ = point
        return min(abs(x-u)+abs(z-v) for u,v in self.corridor)

    def dry_work_side(self, point):
        """The voxel itself or adjacent dry square stays within a legal one-block step."""
        x,z,y = point
        return any((x+dx,z+dz,y+dy) in self.closed
                   for dx,dz in ((0,0),(-1,0),(1,0),(0,-1),(0,1))
                   for dy in (0,-1,1))

    def test_geometry_only_contract_and_atlas_projection(self):
        c = self.content
        self.assertEqual(c['schema'], 'origins-authored-content/1')
        self.assertEqual(c['coordinate_space'], 'local_x_z_support_y')
        self.assertEqual(c['status'], 'placements_validated_runtime_planned')
        self.assertIsNone(c['scope_limits']['assigned_province'])
        ids = [row['id'] for layer in ('habitats','hunts','resource_patches','pois') for row in c[layer]]
        self.assertEqual(len(ids), len(set(ids)))
        pins = {pin['id']: pin for pin in self.data['atlasPins']}
        self.assertEqual(len(pins), 14)
        self.assertEqual(len(self.data['atlasPins']), len(pins))
        for key, layer in (('pois','landmarks'),('hunts','hunts'),('resource_patches','resources')):
            for row in c[key]:
                pin = pins[row['id']]
                self.assertEqual([pin[k] for k in 'xzy'], row['anchor'])
                self.assertEqual(pin['layer'], layer)
                self.assertEqual(pin['status'], row['status'])
                self.assertEqual(pin['name'], row['name'])
                self.assertIn(pin['status'], {'planned_only','browser_prototype','built_geometry'})
        self.assertEqual(world.build(), self.data)

    def test_habitats_and_hunts_are_compatible_and_leave_corridor_clear(self):
        for habitat in self.habitats.values():
            self.assertIn(tuple(habitat['anchor']), self.closed, habitat['id'])
            if self.ground(habitat['anchor']) not in habitat['substrates']:
                # The dry observation point may be its shoulder, but evidence is close.
                x,z,y = habitat['anchor']
                self.assertTrue(any(self.ground((x+dx,z+dz,y)) in habitat['substrates']
                                    for dx,dz in ((-1,0),(1,0),(0,-1),(0,1))), habitat['id'])
        for hunt in self.content['hunts']:
            self.assertEqual(hunt['status'], 'planned_only')
            self.assertEqual(hunt['delivery'], 'planned_only')
            self.assertEqual(len(hunt['families']), 1)
            self.assertEqual(hunt['families'][0]['permission'], 'encounter_candidate_not_spawned')
            self.assertIn(hunt['families'][0]['registry_id'], {'F001','F088'})
            self.assertIn(hunt['habitat_id'], self.habitats)
            self.assertIn(hunt['route_anchor'], self.data['routes'][hunt['approach_route']])
            self.assertIn(tuple(hunt['anchor']), self.closed)
            for point in hunt['cells']:
                self.assertGreaterEqual(self.corridor_distance(point), 3, (hunt['id'],point))
                self.assertIn(self.ground(point), self.habitats[hunt['habitat_id']]['substrates'])
                if hunt['cell_kind'] == 'aquatic':
                    self.assertEqual(self.above(point), 'water', point)
                    self.assertNotIn(tuple(point), self.closed)
                else:
                    self.assertNotEqual(self.above(point), 'water', point)
                    self.assertIn(tuple(point), self.closed)

    def test_resources_keep_actual_substrate_and_can_be_worked_dry(self):
        policies = self.content['resource_rules']
        self.assertEqual(policies['status'], 'planned_only')
        self.assertEqual(policies['ownership'], 'shared_first_valid_hit')
        self.assertFalse(policies['counterweight_gate'])
        self.assertEqual(policies['reset_policy'], 'fixed_per_resource_type_unset')
        self.assertEqual(policies['terrain_protection'], 'no_real_block_break_by_player')
        all_hunt_cells = {tuple(p) for hunt in self.content['hunts'] for p in hunt['cells']}
        for patch in self.content['resource_patches']:
            self.assertEqual(patch['status'], 'planned_only')
            self.assertIn(patch['habitat_id'], self.habitats)
            self.assertIn(patch['route_anchor'], self.data['routes'][patch['approach_route']])
            self.assertIn(tuple(patch['anchor']), self.closed)
            self.assertEqual(len(set(map(tuple,patch['cells']))), 3)
            for point in patch['cells']:
                self.assertGreaterEqual(self.corridor_distance(point), 2, (patch['id'],point))
                self.assertNotIn(tuple(point), all_hunt_cells)
                self.assertTrue(self.dry_work_side(point), point)
                self.assertIn(self.ground(point), self.habitats[patch['habitat_id']]['substrates'])
                if patch['expected_evidence'] == 'reeds_at_support_plus_one':
                    self.assertEqual(self.above(point), 'reeds')
                elif patch['expected_evidence'] == 'spruce_log_at_support_plus_one':
                    self.assertEqual(self.above(point), 'spruce_log')
                else:
                    self.assertEqual(patch['expected_evidence'], 'andesite_support')
                    self.assertEqual(self.ground(point), 'andesite')

    def test_points_of_interest_follow_built_passage_and_return_state(self):
        for point in self.content['pois']:
            x,z,y = point['anchor']
            if 'terrain_site' in point:
                site = self.data['sites'][point['terrain_site']]
                self.assertEqual((x,z), (site['x'],site['z']))
            else:
                self.assertEqual(self.ground((x,z,y)), point['expected_support'])
            self.assertIn((x,z,y), self.opened, point['id'])
            self.assertEqual((x,z,y) in self.closed, not point.get('requires_return_open', False))


if __name__ == '__main__':
    unittest.main()
