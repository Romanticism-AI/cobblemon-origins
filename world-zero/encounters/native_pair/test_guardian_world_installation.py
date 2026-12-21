import os
from pathlib import Path
import tempfile
import unittest
from zipfile import ZipFile
from verify_guardian_world_installation import audit,ARENAS,REGION_SET,PATTERN

HERE=Path(__file__).parent
INPUTS={
 'V1':os.environ.get('ORIGINS_SYMMETRIC_FULL_V1'),
 'V3':os.environ.get('ORIGINS_SYMMETRIC_FULL_V3'),
 'V3-PHYSICAL':os.environ.get('ORIGINS_SYMMETRIC_FULL_V3_PHYSICAL'),
 'V3-PHYSICAL-STARTERS':os.environ.get('ORIGINS_SYMMETRIC_FULL_V3_STARTERS'),
 'V3-PHYSICAL-COMMERCIAL':os.environ.get('ORIGINS_SYMMETRIC_FULL_31DB'),
}
class InstallTests(unittest.TestCase):
    def test_exact_raw_map_install_preflight(self):
        available={version:p for version,p in INPUTS.items() if p}
        if not available:self.skipTest('actual explicit source archives unavailable')
        for version,path in available.items():
            with self.subTest(version=version),tempfile.TemporaryDirectory() as d:
                root=Path(d).resolve();archive=Path(path);manifest=HERE/f'guardian_multi_arenas-full-{version.lower()}.json'
                with ZipFile(archive) as z:
                    for n in z.namelist():
                        if PATTERN.fullmatch(n):
                            p=root/n;p.parent.mkdir(exist_ok=True);p.write_bytes(z.read(n))
                review=audit(version,archive,manifest,root)
                self.assertTrue(review['allRegionBytesExact']);self.assertEqual(review['regionInventorySha256'],REGION_SET[version])
                self.assertFalse(review['signed']);self.assertFalse(review['installedAuthority'])
                changed=next((root/'region').iterdir());changed.write_bytes(b'corrupt')
                with self.assertRaises(ValueError):audit(version,archive,manifest,root)
    def test_explicit_scope_inventory_pins_unique(self):
        self.assertEqual(len(set(ARENAS.values())),5);self.assertEqual(len(set(REGION_SET.values())),5)
if __name__=='__main__':unittest.main()
