"""Static command and exact terrain controls; the separately scoped harness is native."""
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase, skipUnless
from unittest.mock import patch
from zipfile import ZipFile
import os

from frostpine_field_reserve import build, write, FIELD, ROUTE_INDEX, HOSTED, NS, TIMBER

SOURCE = os.environ.get("ORIGINS_HOSTED_865E")


class ContractTest(TestCase):
    @patch("frostpine_field_reserve.plan")
    def test_wrong_field_or_world_rejected(self, plan):
        plan.return_value = {"route":[[0,0,0,"stone"]]*170,"hostedSha256":HOSTED}
        with self.assertRaisesRegex(ValueError,"turnout"):
            build(Path("not-read"))
        plan.return_value["route"][ROUTE_INDEX]=FIELD
        plan.return_value["hostedSha256"]="unexpected source"
        with self.assertRaisesRegex(ValueError,"turnout"):
            build(Path("not-read"))


@skipUnless(SOURCE,"exact hosted source required")
class ExactContractTest(TestCase):
    @classmethod
    def setUpClass(cls):
        cls.commands=build(Path(SOURCE))

    def test_off_default_no_spend_or_activation_on_startup(self):
        self.assertIn("#armed owxfr_gate 0",self.commands["load"])
        self.assertNotIn("owxfr_state 0",self.commands["load"])
        self.assertTrue(self.commands["tick"].startswith("execute unless score #armed owxfr_gate matches 1 run return 0"))
        self.assertNotIn("operator/arm",self.commands["tick"])
        self.assertNotIn("clear @",self.commands["load"])

    def test_profile_and_physical_stance_both_guard_apply(self):
        profile=self.commands["profile"]
        for token in ("owxw_r1=4", "owze_id=1..", "owz_entry_safe=0", "owxt.issued", "gamemode=adventure",
                      "origins_canonical_class:eligible/starter_slot_1"):
            self.assertIn(token,profile)
        self.assertIn("block -1254 104 -440 minecraft:tuff",self.commands["field"])
        self.assertIn("OnGround:1b",self.commands["field"])
        self.assertIn("function origins_canonical_repair_kit:court",self.commands["court"])

    def test_funding_pays_one_q1_after_reserve_and_replay_checks(self):
        rows=self.commands["fund"].splitlines()
        positive=[(i,row) for i,row in enumerate(rows) if "run clear " in row and row.endswith(" 1")]
        self.assertEqual(len(positive),1)
        i,mutation=positive[0]
        self.assertTrue(mutation.endswith(TIMBER[1]+" 1"))
        self.assertTrue(any("owxfr_stock matches 3.." in row for row in rows[:i]))
        self.assertTrue(any("owxfr_state matches 1.." in row for row in rows[:i]))
        self.assertTrue(any("owxfr_paid matches 1" in row for row in rows[i+1:]))
        self.assertNotIn("owze_dur",self.commands["fund"])

    def test_draw_is_single_small_repair_no_kit_or_progression(self):
        rows=self.commands["draw"].splitlines()
        self.assertIn(f"function {NS}:field",rows[0])
        self.assertIn("owxfr_state matches 1",rows[2])
        self.assertIn("owze_dur matches 0..3",rows[3])
        self.assertEqual(rows[4:6],["scoreboard players set @s owxfr_state 2","scoreboard players add @s owze_dur 3"])
        body="\n".join(self.commands.values())
        for forbidden in ("give @", "experience ", " xp ", "setblock ", "advancement ", "owzp_xp"):
            self.assertNotIn(forbidden,body)

    def test_dispatch_resets_trigger_no_automatic_retry(self):
        self.assertTrue(self.commands["dispatch"].endswith("scoreboard players set @s owxfr_order 0\n"))
        self.assertNotIn("draw",self.commands["tick"])

    def test_pack_repeat_and_no_recipe(self):
        with TemporaryDirectory() as w:
            a,b=Path(w)/"a.zip",Path(w)/"b.zip"
            da=write(Path(SOURCE),a)
            self.assertEqual(da,write(Path(SOURCE),b))
            with ZipFile(a) as z:
                self.assertFalse(any("/recipe/" in name for name in z.namelist()))
