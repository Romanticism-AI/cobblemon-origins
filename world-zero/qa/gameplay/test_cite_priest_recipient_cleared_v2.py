from pathlib import Path
from unittest import TestCase, skipUnless
import json
import os
from cite_priest_recipient_cleared_v2 import BASE, PACK, RAW, cite

RAW_PATH = os.getenv("ORIGINS_PRIEST_CLEARED_V2_NATIVE_RECEIPT")
PUBLIC = Path(__file__).parent / "evidence/Priest-Recipient-Cleared-V2-Public.json"


class PriestCitation(TestCase):
    def test_unrecognized_evidence_is_refused(self):
        for input_bytes in (b"{}", b'{"passes":true}', PUBLIC.read_bytes()):
            with self.assertRaises(ValueError):
                cite(input_bytes)

    def test_public_provenance_and_no_claim_widening(self):
        public = PUBLIC.read_text()
        doc = json.loads(public)
        self.assertEqual((doc["sourceZipSha256"], doc["candidateSha256"], doc["privateReceiptSha256"]),
                         (BASE, PACK, RAW))
        for private in ("QAArticuno", "QAL4Aid", "uuid", "position", "coords", "-117", "playerName"):
            self.assertNotIn(private, public)
        for limit in ("microsoftAuthenticated", "cobblemonLoaded", "soleEpochGuardAttested",
                      "defaultActivation", "commercialReleaseAttested", "routeTraversalAttested"):
            self.assertIs(doc[limit], False)
        self.assertIs(doc["passes"], True)
        self.assertIs(doc["denialNoHealResistanceCooldownOrPrivateScratch"], True)
        self.assertIs(doc["freshOptInRestoredNativeHealAndResistance"], True)

    @skipUnless(RAW_PATH, "requires the retained private V2 receipt")
    def test_exact_receipt_reconciliation(self):
        raw = Path(RAW_PATH).read_bytes()
        self.assertEqual(json.dumps(cite(raw), sort_keys=True, indent=2) + "\n", PUBLIC.read_text())
        with self.assertRaises(ValueError):
            cite(raw + b" ")
