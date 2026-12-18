"""Negative controls for scoped evidence admission; no Minecraft process."""
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase
from unittest.mock import patch

from release_evidence_board import (
    HOSTED, PINS, REVIEWED_SIX, check_artifact, generate, observe, strict_json, verify_vanilla,
)


class AdmissionTest(TestCase):
    def setUp(self):
        self.inputs = {stage: {name: name+".bin" for name in pins} for stage,pins in PINS.items()}

    def test_wrong_source_cannot_credit_other_world(self):
        with self.assertRaisesRegex(ValueError,"sourceZipSha256"):
            verify_vanilla({"schema":"origins/vanilla-bot-gameplay/1","sourceZipSha256":REVIEWED_SIX},
                           "talent-triad-only", HOSTED)

    def test_actual_bytes_must_match_artifact_not_filename(self):
        with TemporaryDirectory() as directory:
            file=Path(directory)/"Private-Talent-Triad-OFF.zip"
            file.write_bytes(b"other candidate")
            with self.assertRaisesRegex(ValueError,"unreviewed artifact digest"):
                check_artifact(file,PINS["vanilla-combat"]["pack"])

    def test_manifest_cannot_attach_unapproved_artifact(self):
        self.inputs["terrain-geometry"]["third_party_pack"]="nonexistent.zip"
        with self.assertRaisesRegex(ValueError,"unknown artifact"):
            generate(self.inputs,Path("."))

    def test_signoff_is_not_a_manifest_field(self):
        self.inputs["release-signoff"]={"approved":True}
        with self.assertRaisesRegex(ValueError,"supplied signoff"):
            generate(self.inputs,Path("."))

    def test_battle_cannot_be_promoted_from_boot(self):
        with self.assertRaisesRegex(ValueError,"stage is unverified"):
            generate(self.inputs,Path("."),"authenticated-fabric-battle")

    def test_unknown_stage_fails_not_a_generic_pass(self):
        with self.assertRaisesRegex(ValueError,"unknown required stage"):
            generate(self.inputs,Path("."),"complete-alpha")

    def test_known_schema_scope_cannot_be_swapped(self):
        with self.assertRaisesRegex(ValueError,"scope"):
            verify_vanilla({"schema":"origins/vanilla-bot-gameplay/1","sourceZipSha256":HOSTED,
                            "scope":"shore-cook-practice-only"},"talent-triad-only",HOSTED)

    def test_fabric_boot_with_battle_claim_is_refused(self):
        live={"sourceZipSha256":REVIEWED_SIX,"schema":"origins/private-six-fields-fabric-sealed/1",
              "runtime":"Minecraft 1.21.1 / Fabric Loader 0.20.1 / Fabric API 0.116.19+1.21.1 / Cobblemon 1.8.4",
              "authenticatedLoginVerified":True}
        with self.assertRaisesRegex(ValueError,"authenticatedLoginVerified"):
            observe("fabric-boot",live)

    def test_missing_stage_fails(self):
        del self.inputs["fabric-boot"]
        with self.assertRaisesRegex(ValueError,"missing/unknown stage"):
            generate(self.inputs,Path("."))

    def test_provenance_fields_cannot_be_shadowed_by_duplicate_json(self):
        with self.assertRaisesRegex(ValueError,"duplicate JSON key"):
            strict_json(b'{"scope":"talent-triad-only","scope":"anything"}')

    def test_only_scoped_counts_never_release_signoff(self):
        with patch("release_evidence_board.read_receipt",return_value={}), \
             patch("release_evidence_board.check_artifact"), \
             patch("release_evidence_board.observe",return_value=("a scope only",{})):
            actual=generate(self.inputs,Path("."),"vanilla-combat")
        self.assertEqual(actual["counts"],{"scoped_checks":5,"unverified_checks":3})
        self.assertFalse(actual["release_approved"])
        self.assertEqual(actual["evidence"]["authenticated-fabric-battle"]["status"],"unverified")
