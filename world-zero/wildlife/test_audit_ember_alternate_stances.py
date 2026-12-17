import os
from pathlib import Path
import unittest

from audit_ember_alternate_stances import CANDIDATES, MINIMUM, audit, inspect


class AlternateStanceTests(unittest.TestCase):
    def test_untrusted_clearance_can_never_make_a_stance(self):
        x,y,z=CANDIDATES[0]
        floor={(u,y-1,v):"stone" for u in range(x-1,x+2) for v in range(z-1,z+2)}
        proof=dict(east_outbound=[[0,80,0]],west_outbound=[],shelter_spur=[],quiet_ledge=[0,80,0])
        with self.assertRaisesRegex(ValueError, "stance review failed"):
            inspect(floor, lambda *args: "minecraft:stone",proof,{(0,0):80})

    @unittest.skipUnless(os.environ.get("ORIGINS_COUNTERPART_GEOMETRY"), "requires reviewed region archive")
    def test_exact_export_egress_and_no_authority(self):
        r=Path(os.environ["ORIGINS_CANONICAL_ROOT"])
        g=Path(os.environ["ORIGINS_COUNTERPART_GEOMETRY"])
        archive=g/"Geometry.zip" if g.is_dir() else g
        a=audit(r,archive,archive.parent/"Region-Preview-Verification.json")
        self.assertTrue(a["candidates_only"] and a["catalogue_unchanged"])
        self.assertFalse(a["encounter_authorized"] or a["runtime_tested"])
        self.assertEqual([s["dry_steps_to_existing_field_junction"] for s in a["candidates"]],[16,16,24])
        for expected,s in zip(CANDIDATES,a["candidates"],strict=True):
            self.assertEqual(s["feet"],expected)
            self.assertEqual(s["footprint_columns"],9)
            for k,m in MINIMUM.items():
                self.assertGreaterEqual(s["footprint_horizontal_margins"][k],m)


if __name__ == "__main__":
    unittest.main()
