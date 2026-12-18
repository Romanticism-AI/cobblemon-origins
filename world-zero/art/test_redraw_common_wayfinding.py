from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase
from zipfile import ZipFile

from PIL import Image
from redraw_common_wayfinding import ART,CMD,export,icon
from redraw_wayfinding_sigils import ART as DUNGEONS,export as export_dungeons,sprite


class Wayfinding(TestCase):
    def test_native_shapes_and_unchanged_day_to_day_labels(self):
        self.assertEqual(set(CMD.values()),{423236,423237,423238})
        for values,draw in ((ART,icon),(DUNGEONS,sprite)):
            masks={16:set(),32:set()}
            for key in values:
                a,b=draw(key,16),draw(key,32)
                self.assertNotEqual(a.tobytes(),b.resize((16,16),Image.Resampling.NEAREST).tobytes())
                for im,n in [(a,16),(b,32)]:
                    self.assertEqual(im.size,(n,n))
                    self.assertTrue(all(1<=v<=n-1 for v in im.getbbox()))
                    masks[n].add(im.getchannel('A').tobytes())
            self.assertEqual({len(used) for used in masks.values()},{len(values)})

    def test_exact_old_rgba_and_repeat(self):
        with TemporaryDirectory() as td:
            p=Path(td)
            for n,fn in ((8,export),(6,export_dungeons)):
                for h in ('first','second'): fn(p/f'{h}-{n}.zip',p/f'{h}-{n}.png')
                self.assertEqual((p/f'first-{n}.zip').read_bytes(),(p/f'second-{n}.zip').read_bytes())
                with ZipFile(p/f'first-{n}.zip') as z:
                    self.assertEqual(len(z.namelist()),2*n+1)
                    self.assertNotIn('pack.mcmeta',z.namelist())
