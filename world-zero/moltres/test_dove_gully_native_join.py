from pathlib import Path
import sys
import tempfile
import unittest

sys.path.insert(0,str(Path(__file__).resolve().parent))
from dove_gully_native_join import (SECTOR, compose_packets, native_packet, payload, records,
                                     stance_graph, walk, plan)


class ExactHostTerrainTest(unittest.TestCase):
    def test_region_reallocates_packets_and_keeps_original_payload_and_timestamps(self):
        original = native_packet(b'canonical ashford chunk')
        replacement = native_packet(b'additive bank chunk')
        padding = bytes([93])*SECTOR
        composed = compose_packets(bytes(SECTOR)+padding, {19:original,31:replacement})
        self.assertEqual(composed[SECTOR:2*SECTOR],padding)
        self.assertEqual(records(composed),{19:original,31:replacement})
        self.assertEqual(payload(records(composed)[19]),b'canonical ashford chunk')

    def test_rejects_unreviewed_host_before_parsing_sources(self):
        with tempfile.TemporaryDirectory() as tmp:
            fake = Path(tmp)/'host.zip'
            fake.write_bytes(b'not the exact approved original')
            with self.assertRaisesRegex(ValueError,'unreviewed Dove Gully input'):
                plan(fake, Path(tmp)/'does-not-exist', Path(tmp)/'also-does-not-exist')

    def test_dry_graph_does_not_use_a_contested_narrow_lane(self):
        blocks={(x,0,z):'tuff' for x,z in [(0,0),(0,-1),(0,-2),(0,1),(0,2)]}
        graphs = stance_graph(blocks)
        north, south, center = (0,1,-2),(0,1,2),(0,1,0)
        _, dist = walk(blocks, graphs, center, {(0,1,-1),north})
        self.assertNotIn(north,dist)
        self.assertEqual(dist[south],2)

    def test_two_head_blocks_and_extra_clearance_prevent_false_upstep(self):
        # A ceiling sits exactly three above the first floor. Its occupant
        # may stand, but cannot rise into it to step onto the adjacent block.
        blocks={(0,0,0):'tuff',(0,3,0):'tuff',(1,1,0):'tuff'}
        graph=stance_graph(blocks)
        _,dist=walk(blocks,graph,(0,1,0))
        self.assertNotIn((1,2,0),dist)
        self.assertIn(2,graph[1,0])


if __name__ == '__main__':
    unittest.main()
