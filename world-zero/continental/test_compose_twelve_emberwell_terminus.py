from contextlib import redirect_stdout
from hashlib import sha256
from io import StringIO
import os
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from zipfile import ZipFile

from compose_twelve_emberwell_terminus import build,REGION


class TwelvePlinthComposition(unittest.TestCase):
    def test_blank_or_foreign_inputs_never_create_staged_archive(self):
        with TemporaryDirectory() as work:
            root=Path(work)
            fake=root/'fake.zip'
            fake.write_bytes(b'not the pinned Twelve geometry')
            with self.assertRaisesRegex(ValueError,'Unreviewed exact input'):
                build(fake,fake,root/'never')
            self.assertFalse((root/'never').exists())

    @unittest.skipUnless(os.environ.get('ORIGINS_EMBERWELL_TERMINUS_TWELVE') and
                         os.environ.get('ORIGINS_EMBERWELL_TERMINUS_OVERLAY'),
                         'exact Twelve geometry and its exact plinth overlay required')
    def test_absolute_geo_only_lossless_review_cannot_become_original_vanilla(self):
        base=Path(os.environ['ORIGINS_EMBERWELL_TERMINUS_TWELVE'])
        overlay=Path(os.environ['ORIGINS_EMBERWELL_TERMINUS_OVERLAY'])
        with TemporaryDirectory() as work,redirect_stdout(StringIO()):
            out=Path(work)/'review'
            build(base,overlay,out)
            blob=out/'ORIGINS-Twelve-Fields-Emberwell-Plinth-OFF.zip'
            self.assertEqual(sha256(blob.read_bytes()).hexdigest(),
                'fce555d650718888bc43bf1b12cbf0f9dfbfdbd2486c22dba363a0a67bb9c122')
            with ZipFile(base) as old,ZipFile(blob) as new:
                changed={n for n in old.namelist() if n.startswith('region/') and old.read(n)!=new.read(n)}
                self.assertEqual(changed,{REGION})
                self.assertFalse(any(n.startswith(('datapacks/','level.dat')) for n in new.namelist()))


if __name__=='__main__':
    unittest.main()
