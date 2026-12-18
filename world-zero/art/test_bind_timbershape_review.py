import os
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from zipfile import ZipFile

from bind_timbershape_review import PATH, build


class TimberShapeReview(unittest.TestCase):
    def test_unknown_archive_is_rejected_before_writing(self):
        with TemporaryDirectory() as work:
            source=Path(work)/'wrong'
            source.write_bytes(b'not the exact prior review')
            output=Path(work)/'never.zip'
            with self.assertRaisesRegex(ValueError,'exact previous'):
                build(source,output)
            self.assertFalse(output.exists())

    def test_only_the_exact_png_changes_and_output_is_reproducible(self):
        prior=os.environ.get('ORIGINS_PIXEL_TIMBER_BASE')
        if not prior:
            self.skipTest('exact previous Rootweave review not supplied')
        with TemporaryDirectory() as work:
            a,b=(Path(work)/name for name in ('a.zip','b.zip'))
            ra=build(Path(prior),a)
            rb=build(Path(prior),b)
            self.assertEqual(ra,rb)
            self.assertEqual(a.read_bytes(),b.read_bytes())
            self.assertIs(ra['mounted'],False)
            self.assertIs(ra['clientRendered'],False)
            with ZipFile(prior) as old,ZipFile(a) as new:
                self.assertEqual(set(old.namelist()),set(new.namelist()))
                self.assertEqual([k for k in new.namelist() if new.read(k)!=old.read(k)],[PATH])


if __name__=='__main__':
    unittest.main()
