"""The add-only final terrain must deny other archive lineages before audit."""
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase
from unittest.mock import patch
from zipfile import ZipFile

from compose_private_slatewake_extension import compose, TRIPLE_GEOMETRY


class SlatewakeCompositionQA(TestCase):
    def test_unknown_geometry_fails_without_outputs(self):
        with TemporaryDirectory() as directory:
            root=Path(directory)
            with ZipFile(root/'parent.zip','x') as z:z.writestr('geometry-receipt.json',b'{}')
            with patch('compose_private_slatewake_extension.audit') as audit:
                with self.assertRaisesRegex(ValueError,'exact offline three-expansion'):
                    compose(root/'parent.zip',root/'not-read.zip',root/'not-read.jar',
                            '/bin/false',root/'map.zip',root/'proof.json')
                audit.assert_not_called()
            self.assertFalse((root/'map.zip').exists())
            self.assertFalse((root/'proof.json').exists())

    def test_scope_rejects_nonexact_slatewake_even_if_parent_is_exact(self):
        with TemporaryDirectory() as directory:
            root=Path(directory)
            for name,raw in [('parent.zip',b'exact-parent-sentinel'),('changed.zip',b'alt-lee')]:
                (root/name).write_bytes(raw)
            hashes=lambda raw:TRIPLE_GEOMETRY if raw==b'exact-parent-sentinel' else 'wrong-archive'
            with patch('compose_private_slatewake_extension.sha',side_effect=hashes), \
                 patch('compose_private_slatewake_extension.audit') as audit:
                with self.assertRaisesRegex(ValueError,'no architecture alternate'):
                    compose(root/'parent.zip',root/'changed.zip',root/'not-read.jar',
                            '/bin/false',root/'map.zip',root/'proof.json')
                audit.assert_not_called()
            self.assertFalse((root/'map.zip').exists())
