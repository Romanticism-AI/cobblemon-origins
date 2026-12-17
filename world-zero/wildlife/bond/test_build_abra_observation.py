import os
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from build_abra_observation import build


class AbraObservationTests(unittest.TestCase):
    def test_unreviewed_catalog_is_refused(self):
        with TemporaryDirectory() as temp:
            f=Path(temp)/"catalog.json"
            f.write_text("{}")
            with self.assertRaisesRegex(ValueError,"unreviewed"):
                build(f)

    @unittest.skipUnless(os.environ.get("ORIGINS_CANONICAL_CATALOG"), "requires pinned Stage-II catalogue")
    def test_approved_court_scope_never_grants_ring_bond(self):
        files=build(Path(os.environ["ORIGINS_CANONICAL_CATALOG"]))
        cmds="\n".join(files.values())
        for phrase in ("owba_gate 0","origins_canonical_class:court","owba.tester",
                       "owz_realm=1,owpa_home=1,owzp_class=4,owzp_lv=2..10","tag @s add owba.request"):
            self.assertIn(phrase,cmds)
        for phrase in ("origins.native.abra_psychic_bond","give @","teleport ","damage ","summon "):
            self.assertNotIn(phrase,cmds)
        source=Path(__file__).with_name("PidgeyPartyBond.java").read_text()
        self.assertIn("enabled && observeAbra && authenticated(p)",source)
        self.assertNotIn("origins.native.abra_psychic_bond",source)


if __name__=="__main__":
    unittest.main()
