from hashlib import sha1
from pathlib import Path
import struct
import tempfile
import unittest
from zipfile import ZipFile

from measure_item_pngs import measure, PNG

PREFIX = 'assets/example/textures/item/'


def header(w, h):
    return PNG + struct.pack('>II', w, h)


class AuditTests(unittest.TestCase):
    def setUp(self):
        root = tempfile.TemporaryDirectory()
        self.addCleanup(root.cleanup)
        self.path = Path(root.name) / 'example.zip'
        with ZipFile(self.path, 'w') as archive:
            archive.writestr(PREFIX + 'blade.png', header(16, 16))
            archive.writestr(PREFIX + 'blade_held.png', header(32, 32))
            archive.writestr(PREFIX + 'lit.png', header(16, 48))
            archive.writestr(PREFIX + 'lit.png.mcmeta', '{"animation":{}}')
            archive.writestr(PREFIX + 'other.png', header(16, 48))
            archive.writestr(PREFIX + 'other.png.mcmeta', '{"texture":{}}')
            archive.writestr('assets/example/textures/gui/blade.png', header(64, 64))
            archive.writestr('assets/other/textures/item/blade.png', header(16, 16))
        self.digest = sha1(self.path.read_bytes(), usedforsecurity=False).hexdigest()

    def test_namespace_static_and_animated(self):
        result = measure(self.path, PREFIX, self.digest)
        self.assertEqual(result['dimensions'], {'16x16': 1, '16x48': 2, '32x32': 1})
        self.assertEqual(result['tall_animation_strips'], 1)
        self.assertEqual(result['png_files'], 4)

    def test_wrong_artifact_or_prefix_is_not_evidence(self):
        for prefix, digest in [(PREFIX, '0'*40), ('assets/missing/textures/item/', self.digest),
                               ('assets/example/textures/gui/', self.digest)]:
            with self.subTest(prefix=prefix, digest=digest), self.assertRaises(ValueError):
                measure(self.path, prefix, digest)
