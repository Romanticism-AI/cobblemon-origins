"""Offline settlement-boundary tests; all receipts are local explicit fixtures."""
from pathlib import Path
import sqlite3
import tempfile
import unittest

from record_reedglass_observation import LEDGER, record
from test_verify_reedglass_receipt import RUN, BINDING, KEY, BODY, fixture


class PrivateLedger(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        (self.root / "inbox").mkdir(mode=0o700)
        self.receipt = self.root / "inbox" / (RUN+".receipt")
        for path, raw in ((self.root/"binding.properties", BINDING),
                          (self.root/"receipt.key", KEY), (self.receipt, fixture(BODY))):
            path.write_bytes(raw)
            path.chmod(0o600)

    def test_durable_repeat_and_conflict(self):
        self.assertEqual(record(self.root, RUN, 1000, 1100), "recorded")
        self.assertEqual(record(self.root, RUN, 1000, 1101), "already-recorded")
        self.receipt.write_bytes(fixture(BODY.replace(b"\n1010\n",b"\n1011\n")))
        self.assertEqual(record(self.root, RUN, 1000, 1102), "conflict")
        # A second valid private binding cannot co-opt an already recorded battle UUID.
        second="ab"*16
        (self.root/"binding.properties").write_bytes(BINDING.replace(RUN.encode(),second.encode()))
        private=self.root/"inbox"/(second+".receipt")
        private.write_bytes(fixture(BODY.replace(RUN.encode(),second.encode())))
        private.chmod(0o600)
        self.assertEqual(record(self.root, second, 1000, 1102), "conflict")
        with sqlite3.connect(self.root/LEDGER) as db:
            self.assertEqual([(RUN, 1100)], db.execute(
                "SELECT run, recorded_at FROM solo_reedglass_observations").fetchall())
            self.assertEqual([("solo_reedglass_observations",), ("solo_reedglass_observation_seals",)], db.execute(
                "SELECT name FROM sqlite_master WHERE type='table'").fetchall())

    def test_refuse_bad_receipt_before_ledger_creation(self):
        self.receipt.write_bytes(fixture(BODY)[:-4]+b"000\n")
        with self.assertRaises(ValueError):
            record(self.root, RUN, 1000, 1100)
        self.assertFalse((self.root/LEDGER).exists())

    def test_refuse_symlinked_ledger(self):
        victim = self.root/"existing"
        victim.write_text("unchanged")
        (self.root/LEDGER).symlink_to(victim)
        with self.assertRaises(OSError):
            record(self.root, RUN, 1000, 1100)
        self.assertEqual("unchanged",victim.read_text())


if __name__ == "__main__":
    unittest.main()
