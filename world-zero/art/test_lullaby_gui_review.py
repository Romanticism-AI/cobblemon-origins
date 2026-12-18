from hashlib import sha256
import os
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from lullaby_gui_review import AFTER, BEFORE, VARIANT, candidate, numeric_patch


class LullabyGuiReview(unittest.TestCase):
    def test_exact_gui_scalars_are_reversible_without_touching_other_views(self):
        src=b'{"display":{"gui":{"rotation":[12,28,-31]},"firstperson":{"rotation":[12,28,-31]}}}'
        change=numeric_patch(src,BEFORE,AFTER)
        self.assertIn(b'"gui":{"rotation":[8,8,-55]}',change)
        self.assertIn(b'"firstperson":{"rotation":[12,28,-31]}',change)
        self.assertEqual(numeric_patch(change,AFTER,BEFORE),src)

    def test_foreign_editor_is_rejected_without_writing(self):
        with TemporaryDirectory() as d:
            root=Path(d)
            editor=root/'wrong.zip';editor.write_bytes(b'not the pinned archive')
            out=root/'never.json'
            with self.assertRaisesRegex(ValueError,'preexisting'):
                candidate(editor,out)
            self.assertFalse(out.exists())

    @unittest.skipUnless(os.environ.get('ORIGINS_LULLABY_EXACT_EDITOR'),'exact source editor not supplied')
    def test_exact_reproduced_gui_json_is_not_a_pack(self):
        with TemporaryDirectory() as d:
            out=Path(d)/'external-review.json'
            info=candidate(Path(os.environ['ORIGINS_LULLABY_EXACT_EDITOR']),out)
            self.assertEqual(sha256(out.read_bytes()).hexdigest(),VARIANT)
            self.assertIs(info['installablePack'],False)
            self.assertIs(info['issuedItem'],False)
            self.assertIs(info['minecraftClientRendered'],False)


if __name__=='__main__':
    unittest.main()
