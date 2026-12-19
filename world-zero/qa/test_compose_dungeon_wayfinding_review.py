"""No launch: the two independent edits cannot claim one region or mismatched bytes."""
from hashlib import sha256
from unittest import TestCase
from compose_dungeon_wayfinding_review import merge


def region(name, raw, chunks, blocks):
    return name, raw, {'regions':{name:{'sha256':sha256(raw).hexdigest(),'chunks':chunks,'dry_blocks':blocks}}}


class WayfindingPair(TestCase):
    def test_map_regions_merged_without_collision_or_fabricated_receipt(self):
        a=region('region/r.-2.-5.mca',b'one',99,95190)
        b=region('region/r.3.-2.mca',b'two',37,40093)
        out=merge([a,b])
        self.assertEqual((out['terrain_chunks'],out['dry_blocks']),(136,135283))
        self.assertEqual(set(out['regions']),{a[0],b[0]})
        with self.assertRaisesRegex(ValueError,'separate'):
            merge([a,a])
        with self.assertRaisesRegex(ValueError,'terrain bytes'):
            merge([a,(b[0],b'drift',b[2])])
        with self.assertRaisesRegex(ValueError,'both independent'):
            merge([a])
