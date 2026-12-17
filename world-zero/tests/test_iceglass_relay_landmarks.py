"""Test the physical landmark behavior without claiming a live client render."""
from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'continental'))
import iceglass_relay_canonical as relay


class IceglassRelayLandmarks(unittest.TestCase):
    def test_each_room_and_both_branches_stay_accessible(self):
        blocks = relay.geometry(set())
        reach = relay.walk_iceglass(blocks, relay.ORIGIN)
        for path in (relay.TRUNK, *relay.BRANCHES, relay.TAIL_LANE):
            for local in relay.trace(path):
                point = relay.world(local)
                self.assertIn(point, reach)
                self.assertFalse(any((point[0], point[1]+h, point[2]) in blocks for h in range(3)))

    def test_return_and_guides_are_distinct(self):
        blocks = relay.geometry(set())
        lights = {relay.world(p) for group in relay.LIGHTS.values() for p in group}
        self.assertEqual(24, len(lights))
        self.assertEqual(lights, {p for p, kind in blocks.items() if kind == 'sea_lantern'})
        self.assertEqual('cyan_terracotta', blocks[relay.world((-4,-1,24))])
        self.assertEqual('white_terracotta', blocks[relay.world((4,-1,24))])
        self.assertEqual('cyan_terracotta', blocks[relay.world((30,0,17))])
        ox, _, oz = relay.ORIGIN
        closed_entry = {p: m for p, m in blocks.items() if not (p[2] == oz and ox <= p[0] <= ox+2)}
        back = relay.walk_iceglass(closed_entry, relay.world(relay.OUT))
        self.assertNotIn(relay.ORIGIN, back)
        for p in relay.ROOMS.values():
            self.assertIn(relay.world(p), back)

    def test_protected_column_is_never_claimed(self):
        x, _, z = relay.world((-6,3,24))
        self.assertTrue(all((a,c) != (x,z) for a,_,c in relay.geometry({(x,z)})))
