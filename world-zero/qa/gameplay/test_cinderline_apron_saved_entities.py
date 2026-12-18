"""Synthetic typed entity region controls; not native observations."""
from pathlib import Path
import struct
from tempfile import TemporaryDirectory
import unittest
import zlib

from cinderline_apron_saved_entities import audit, api, CX, CZ, OWNER, OWNER_TAG, MARKER, MARK_TAG, POS
DEPS = api()
from offline_anvil import field, root, compound, string, tag_list, i32


def make_entity(kind, identity, tag, position=POS):
    return compound([field(8, 'id', string(kind)),
                     field(11, 'UUID', i32(4)+identity),
                     field(9, 'Tags', tag_list(8, [string(tag)])),
                     field(9, 'Pos', tag_list(6, [struct.pack('>d', x) for x in position]))])


def region(entities):
    record = root([field(3, 'DataVersion', i32(3955)),
                   field(11, 'Position', i32(2)+i32(CX)+i32(CZ)),
                   field(9, 'Entities', tag_list(10, entities))])
    compressed = zlib.compress(record)
    packet = i32(len(compressed)+1)+b'\x02'+compressed
    slot = (CZ%32)*32+CX%32
    head = bytearray(8192)
    head[slot*4:slot*4+4] = b'\x00\x00\x02\x01'
    return bytes(head)+packet+bytes(4096-len(packet))


MARK = make_entity('minecraft:marker', MARKER, MARK_TAG)


class SavedEntitiesTest(unittest.TestCase):
    def setUp(self):
        temporary = self.enterContext(TemporaryDirectory())
        self.world = Path(temporary)
        self.entities = self.world/'entities'
        self.entities.mkdir()
        self.target = self.entities/'r.-4.2.mca'
        self.target.write_bytes(region([MARK]))

    def read(self):
        return audit(self.world, *DEPS)

    def test_exact_marker_with_empty_spawn_is_accepted(self):
        (self.entities/'r.-1.-1.mca').touch()
        self.assertEqual(self.read(), {'savedEntityChunksRead':1, 'knownEmptySpawnRegions':1,
                                     'ownedLabelRecordsAfterSave':0, 'unrelatedExactMarkerRecordsAfterSave':1, 'disposableStoppedSaveEntityEvidenceOnly':True})

    def test_empty_at_any_other_name_and_any_nonempty_corruption_refused(self):
        for name, data in [('r.-4.2.mca', b''), ('r.-5.2.mca', b''), ('r.-1.-1.mca', b'malformed')]:
            with self.subTest(name=name):
                p = self.entities/name
                p.write_bytes(data)
                with self.assertRaisesRegex(ValueError, 'bad native entity region length'):
                    self.read()
                p.unlink()
                self.target.write_bytes(region([MARK]))

    def test_marker_identity_and_exact_position(self):
        moved = make_entity('minecraft:marker', MARKER, MARK_TAG, POS[:2]+(POS[2]+.25,))
        for contents in [[], [MARK, MARK], [moved]]:
            with self.subTest(contents=len(contents)):
                self.target.write_bytes(region(contents))
                with self.assertRaisesRegex(ValueError, 'missing or duplicate|changed or relocated'):
                    self.read()

    def test_either_ownership_signal_blocks_a_leaked_entity(self):
        for item in [make_entity('minecraft:text_display', OWNER, 'other'),
                     make_entity('minecraft:text_display', bytes(16), OWNER_TAG)]:
            self.target.write_bytes(region([MARK, item]))
            with self.assertRaisesRegex(ValueError, 'persisted after supposed cleanup'):
                self.read()


if __name__ == '__main__':
    unittest.main()
