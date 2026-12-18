"""Verify the publication lock, including reconciliation when the private input is available."""
from hashlib import sha256
import json
import os
from pathlib import Path
from unittest import TestCase, skipUnless
from cite_frostiron_v4 import BASE, PACK, RAW, cite

RAW_PATH = os.getenv("ORIGINS_FROSTIRON_V4_NATIVE_RECEIPT")
PUBLIC = Path(__file__).parent / "evidence/Frostiron-Recovery-V4-Public.json"


class FrostironV4Citation(TestCase):
    def test_unknown_or_forged_bytes_rejected(self):
        for raw in (b'{}', b'{"passes": true}', PUBLIC.read_bytes()):
            with self.subTest(raw=raw[:32]), self.assertRaises(ValueError):
                cite(raw)

    def test_checked_in_citation_claims_and_privacy(self):
        text = PUBLIC.read_text()
        doc = json.loads(text)
        self.assertEqual((doc["sourceZipSha256"], doc["candidateSha256"], doc["privateReceiptSha256"]),
                         (BASE, PACK, RAW))
        for private in ("entityUuid", "entityId", "position", "username", "packets", "exactEscrow",
                        "elapsedMs", "ownerId", "operatorCommand"):
            self.assertNotIn(private, text)
        self.assertEqual(doc["counts"], {"earnedOresBeforeRecovery": 6, "ordinarySmeltsBeforeRecovery": 3,
                         "ordinaryOneWorldToss": 3, "authenticQ2Spent": 2,
                         "remainingVerifiedTimber": 2, "newOwnedOres": 2})
        self.assertEqual(doc["recoveryWear"], [0, 6, 3, 0])
        self.assertTrue(all(doc["rejoin"].values()))
        self.assertTrue(all(doc["witnessedDenials"].values()))
        for excluded in ("stockInjected", "microsoftAuthenticated", "cobblemonLoaded", "defaultActivation",
                         "commercialReleaseAttested", "hardCrashAtomicityAttested", "routeTraversalAttested"):
            self.assertIs(doc[excluded], False)
        self.assertIs(doc["passes"], True)

    @skipUnless(RAW_PATH, "needs the preserved exact private V4 receipt")
    def test_exact_native_source_roundtrips_to_locked_citation(self):
        raw = Path(RAW_PATH).read_bytes()
        self.assertEqual(sha256(raw).hexdigest(), RAW)
        self.assertEqual(json.dumps(cite(raw), sort_keys=True, indent=2) + "\n", PUBLIC.read_text())
        with self.assertRaises(ValueError):
            cite(raw + b" ")
