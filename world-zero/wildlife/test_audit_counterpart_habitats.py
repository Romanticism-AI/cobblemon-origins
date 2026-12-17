import os
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
import zlib

from audit_counterpart_habitats import audit, chunk_payload, matches_at


class CounterpartAuditTests(unittest.TestCase):
    def test_native_region_framing_is_strict(self):
        chunk = b"offline framing fixture"
        compressed = zlib.compress(chunk)
        region = bytearray(4096*3)
        region[:4] = bytes((0,0,2,1))
        i = 4096*2
        region[i:i+4] = (1+len(compressed)).to_bytes(4, "big")
        region[i+4] = 2
        region[i+5:i+5+len(compressed)] = compressed
        self.assertEqual(chunk_payload(region, 0, 0), chunk)
        for offset in (3, i+4, i+5):
            bad = region.copy()
            bad[offset] = 0
            with self.subTest(offset=offset), self.assertRaises((ValueError, zlib.error)):
                chunk_payload(bad, 0, 0)

    def test_air_and_floor_must_match_both_sources(self):
        center = (3, 70, 2)
        floor = (3, 69, 2)
        authored = {floor: "stone"}
        self.assertTrue(matches_at(authored, lambda x,y,z: "minecraft:stone" if y==69 else "minecraft:air", center))
        self.assertFalse(matches_at(authored, lambda x,y,z: "minecraft:stone", center))

    def test_refuses_unverified_or_unbound_archive(self):
        with TemporaryDirectory() as tmp:
            p=Path(tmp)
            (p/"map").write_bytes(b"archive fixture")
            (p/"receipt").write_text('{"native_minecraft_decode":true,"sha256":"not-the-archive"}')
            with self.assertRaisesRegex(ValueError,"exact independent"):
                audit(p/"missing",p/"missing",p/"missing",p/"map",p/"receipt")

    @unittest.skipUnless(os.environ.get("ORIGINS_COUNTERPART_GEOMETRY"), "requires actual native creative geometry")
    def test_real_archive_preserves_terrain_and_never_authorizes_runtime(self):
        r = Path(os.environ["ORIGINS_CANONICAL_ROOT"])
        g = Path(os.environ["ORIGINS_COUNTERPART_GEOMETRY"])
        archive=g/"Geometry.zip" if g.is_dir() else g
        catalog=Path(os.environ.get("ORIGINS_CANONICAL_CATALOG",r/"catalog.json"))
        report = audit(catalog,r/"continent/Continental-Routes.json",r/"hunts",
                       archive,archive.parent/"Region-Preview-Verification.json")
        self.assertTrue(report["map_only"])
        self.assertFalse(report["emits_datapack"])
        a,b=report["habitats"]
        self.assertEqual([a["authored_dry_candidates"],b["authored_dry_candidates"]],[84,2])
        self.assertEqual([len(h["candidates_with_native_3x3_dry_floor"]) for h in (a,b)],[33,2])
        self.assertTrue(a["clear_candidates_over_four_blocks_from_all_stands"])
        self.assertFalse(b["clear_candidates_over_four_blocks_from_all_stands"])
        for h in (a,b):
            self.assertFalse(h["encounter_authorized"])
            self.assertFalse(h["runtime_tested"])


if __name__ == "__main__":
    unittest.main()
