import os
from pathlib import Path
import unittest
from build_party_bond import catalogue, pack


class PackTests(unittest.TestCase):
    def test_native_provider_is_sole_status_writer(self):
        files=pack({"species":"Pidgey"})
        actions="\n".join(files.values())
        for phrase in ("owbo_gate 0","eligible/starter_slot_1","owzp_class matches 3",
                       "owzp_lv matches 2..10","owbo.tester","tag @s add owbo.request"):
            self.assertIn(phrase,actions)
        for phrase in ("add owbo.ready","summon ","damage ","give ","teleport "," xp "):
            self.assertNotIn(phrase,actions)

    @unittest.skipUnless(os.environ.get("ORIGINS_CANONICAL_ROOT"),"requires pinned catalogue")
    def test_pinned_user_approved_catalogue(self):
        row=catalogue(Path(os.environ["ORIGINS_CANONICAL_ROOT"])/"catalog.json")
        self.assertEqual((row["id"],row["approval"]),("F004","user_approved"))
        self.assertTrue(pack(row))


if __name__=="__main__":
    unittest.main()
