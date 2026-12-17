"""Contract checks; no parties, events, or outcomes are created."""
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase

from audit_topology import bundled_counts, inspect


class TopologyAudit(TestCase):
    def test_four_slots_mandatory_and_two_slot_formats_cannot_encode_three(self):
        case = 'this.playerCount = this.gameType === "multi" || this.gameType === "freeforall" ? 4 : 2;'
        start = ('if (!this.sides.every((side) => !!side)) '
                 'this.sides.every((playerSide) => !!playerSide) && !this.started '
                 'this.sides[0].allySide = this.sides[2]; this.sides[1].allySide = this.sides[3]')
        self.assertEqual(set(bundled_counts(case,start).values()),{2,4})
        with self.assertRaises(ValueError):
            bundled_counts(case.replace("4 : 2","3 : 2"),start)
        with self.assertRaises(ValueError):
            bundled_counts(case,start.replace("!this.sides","this.sides"))

    def test_wrong_jar_denied_before_javap(self):
        with TemporaryDirectory() as d:
            other=Path(d)/"fake.jar"
            other.write_bytes(b"not the trusted mod")
            with self.assertRaisesRegex(ValueError,"pin mismatch"):
                inspect(other,"must-not-run")

    def test_typed_preflight_never_calls_registration_or_start(self):
        content=(Path(__file__).parent/"NativeMultiTopology.java").read_text()
        self.assertNotIn("implements ModInitializer",content)
        self.assertNotIn("startBattle(",content)
        self.assertNotIn("subscribe(",content)
