"""Offline pack structure and exact-input refusal. Never executes functions."""
import hashlib
import io
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from zipfile import ZipFile

import cinderline_apron_face_text as face


class FaceTextTest(unittest.TestCase):
    def test_same_frozen_pack(self):
        first = face.package()
        self.assertEqual(first, face.package())
        self.assertEqual(hashlib.sha256(first).hexdigest(), face.EXPECTED_PACK)

    def test_neither_function_is_scheduled_and_only_owned_entity_is_affected(self):
        path = 'data/' + face.N + '/function/'
        with ZipFile(io.BytesIO(face.package())) as pack:
            self.assertEqual(set(pack.namelist()), {'pack.mcmeta', path+'place.mcfunction', path+'remove.mcfunction'})
            place = pack.read(path+'place.mcfunction').decode().splitlines()
            remove = pack.read(path+'remove.mcfunction').decode().splitlines()
        self.assertEqual(len(place), 1)
        self.assertEqual(len(remove), 1)
        self.assertTrue(place[0].startswith(face.PREFIX + ' if block -1786 91 1254 minecraft:calcite if block -1787 91 1254 minecraft:air'))
        self.assertIn('unless entity @e[tag='+face.TAG+',distance=..8] run summon minecraft:text_display ~ ~ ~ ', place[0])
        self.assertIn('UUID:'+face.UUID+',Tags:["'+face.TAG+'"]', place[0])
        self.assertIn('Rotation:[90f,0f],billboard:"fixed"', place[0])
        self.assertIn('default_background:0b,shadow:0b,see_through:0b', place[0])
        self.assertEqual(remove[0], face.PREFIX+' run kill @e[type=minecraft:text_display,tag='+face.TAG+
                         ',distance=..0.012,nbt={UUID:'+face.UUID+'}]')

    def test_wrong_terrain_fails_without_creating_output(self):
        with TemporaryDirectory() as temp:
            root = Path(temp)
            wrong = root/'changed.zip'
            wrong.write_bytes(b'wrong fixture')
            out = root/'not-created'
            with self.assertRaisesRegex(ValueError, 'wrong exact Twelve Fields terrain'):
                face.build(wrong, wrong, wrong, wrong, out)
            self.assertFalse(out.exists())

    def test_wrong_official_client_fails_before_any_readback(self):
        with TemporaryDirectory() as temp:
            wrong = Path(temp)/'changed.jar'
            wrong.write_bytes(b'wrong client')
            with self.assertRaisesRegex(ValueError, 'wrong exact official texture client'):
                face.glyphs(wrong)

    def test_same_labels_do_not_accept_wrong_route_and_apron_bytes(self):
        with TemporaryDirectory() as temp:
            wrong = Path(temp)/'changed.json'
            wrong.write_bytes(b'{}')
            for exact, name in ((face.SIGNED_ROUTE, 'Cinderline signed route'), (face.QUARRY_APRON, 'authored Quarry Apron')):
                with self.subTest(name=name), self.assertRaisesRegex(ValueError, 'wrong exact '+name):
                    face.pin(wrong, exact, name)


if __name__ == '__main__':
    unittest.main()
