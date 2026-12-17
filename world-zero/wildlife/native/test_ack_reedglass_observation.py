"""Cryptographic fixtures exercise private ACK mechanics, not a Minecraft win."""
import hashlib
from pathlib import Path
import sqlite3
import tempfile
import unittest

from ack_reedglass_observation import acknowledge
from record_reedglass_observation import LEDGER, record
from test_verify_reedglass_receipt import RUN, BINDING, KEY, BODY, fixture

DIGEST = hashlib.sha256(BODY).hexdigest()


class PrivateAcknowledgment(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        (self.root / "inbox").mkdir(mode=0o700)
        self.receipt = self.root / "inbox" / (RUN+".receipt")
        self.binding = self.root / "binding.properties"
        self.ledger = self.root / LEDGER
        for path, raw in ((self.binding, BINDING), (self.root/"receipt.key", KEY),
                          (self.receipt, fixture(BODY))):
            path.write_bytes(raw)
            path.chmod(0o600)

    def ack(self, now=1110, digest=DIGEST):
        return acknowledge(self.root, RUN, 1000, digest, now)

    def record(self):
        return record(self.root, RUN, 1000, 1100)

    def test_no_ack_without_observation_and_exact_digest(self):
        with self.assertRaises(FileNotFoundError):
            self.ack()
        self.assertFalse(self.ledger.exists())
        self.assertEqual(self.record(), "recorded")
        self.assertEqual(self.ack(digest="00"*32), "refused")
        self.assertEqual(self.ack(digest="no digest"), "refused")

    def test_one_ack_and_replay_keeps_original_deadline(self):
        self.record()
        self.assertEqual(self.ack(), "acknowledged")
        self.assertEqual(self.ack(1309), "already-acknowledged")
        self.assertEqual(self.ack(1310), "refused")
        with sqlite3.connect(self.ledger) as db:
            self.assertEqual(db.execute("SELECT acknowledged_at,use_before FROM solo_reedglass_operator_ack").fetchall(),
                             [(1110, 1310)])

    def test_authenticated_rewrite_and_unsealed_legacy_refused(self):
        self.record()
        # Valid HMAC and same run, but not the verified receipt that was recorded.
        changed = BODY.replace(b"\n1010\n", b"\n1011\n")
        self.receipt.write_bytes(fixture(changed))
        self.assertEqual(self.ack(digest=hashlib.sha256(changed).hexdigest()), "unsealed")
        self.receipt.write_bytes(fixture(BODY))
        # Valid binding still fits the receipt, but isn't the actual staged binding.
        self.binding.write_bytes(BINDING.replace(b"4600", b"4500"))
        self.assertEqual(self.ack(), "unsealed")
        self.binding.write_bytes(BINDING)
        with sqlite3.connect(self.ledger) as db:
            db.execute("DROP TABLE solo_reedglass_observation_seals")
        self.assertEqual(self.record(), "already-recorded")  # Never retroactively re-seals.
        self.assertEqual(self.ack(), "unsealed")

    def test_private_expiry_clips_short_window_and_tampering_refused(self):
        self.binding.write_bytes(BINDING.replace(b"4600", b"1120"))
        self.record()
        self.assertEqual(self.ack(1119), "acknowledged")
        self.assertEqual(self.ack(1120), "refused")
        self.receipt.write_bytes(fixture(BODY)[:-2]+b"x\n")
        with self.assertRaises(ValueError):
            self.ack(1119)


if __name__ == "__main__":
    unittest.main()
