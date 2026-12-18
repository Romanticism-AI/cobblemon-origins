from io import BytesIO
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase
from zipfile import ZipFile
import json

from PIL import Image
from assemble_archived_sprite_wave_two import (
    COMPANIONS, SETS, args, companion, digest, verify_img,
)


def pixel(n, span):
    im = Image.new('RGBA', (n, n))
    im.paste((216, 185, 130, 255), (2, 3, span, span))
    with BytesIO() as stream:
        im.save(stream, format='PNG')
        return stream.getvalue()


class WaveTwo(TestCase):
    def test_no_overlap_unique_real_scales(self):
        ids = [i for _, group in SETS.values() for i in group]
        self.assertEqual(len(ids), len(set(ids)))
        self.assertEqual(len(ids), 34)
        self.assertEqual(set(COMPANIONS), {'warm', 'tailor'})
        verify_img(pixel(16, 12), size=16)
        with self.assertRaises(ValueError):
            verify_img(pixel(32, 19), size=16)
        im = Image.new('RGBA', (16, 16))
        im.putpixel((2, 2), (240, 185, 140, 128))
        im.putpixel((3, 3), (240, 185, 140, 255))
        with BytesIO() as f:
            im.save(f, format='PNG')
            with self.assertRaisesRegex(ValueError, 'clean'):
                verify_img(f.getvalue(), size=16)
        with self.assertRaisesRegex(ValueError, 'Repeated'):
            args(['warm=a', 'warm=b'])

    def test_companion_cannot_replace_large_or_strip_ownership(self):
        good_large, small = pixel(32, 25), pixel(16, 12)
        original_archive = 'a' * 64
        row = {'historic': {'code': 161, 'cmd': 430161}, 'review_only': True,
               'editable32_unchanged_sha256': digest(good_large), 'native16': 'one.png',
               'native16_sha256': digest(small)}
        with TemporaryDirectory() as td:
            p = Path(td) / 'a.zip'
            with ZipFile(p, 'w') as z:
                z.writestr('Warm-Native16-Pins.json', json.dumps({
                    'original_winner_archive_sha256': original_archive, 'items': [row]}))
                z.writestr('one.png', small)
            with ZipFile(p) as z:
                self.assertEqual(companion(z, 'Warm', original_archive, 161, good_large), small)
                with self.assertRaisesRegex(ValueError, 'deviates'):
                    companion(z, 'Warm', original_archive, 161, pixel(32, 26))
                with self.assertRaisesRegex(ValueError, 'deviates'):
                    companion(z, 'Warm', 'b' * 64, 161, good_large)
