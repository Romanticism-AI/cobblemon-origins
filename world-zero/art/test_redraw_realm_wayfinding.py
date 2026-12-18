import json, os, unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from redraw_realm_wayfinding import ART,draw,build,scale

class WayfindingRealm(unittest.TestCase):
    def test_geometry(self):
        for size in (16,32):
            sprites=[draw(k,size) for k in ART]
            self.assertEqual(len({x.getchannel('A').tobytes() for x in sprites}),9)
            for key,im in zip(ART,sprites):
                x,y,X,Y=im.getbbox()
                self.assertGreaterEqual(min(x,y,size-X,size-Y),1)
                self.assertEqual(set(im.getchannel('A').tobytes()),{0,255})
                if key.endswith('dungeon'):self.assertEqual(im.getpixel((size//2,size-3))[3],0)
                if key.endswith('station'):self.assertEqual(im.getpixel((size//2,size-2))[3],0)
                if key.endswith('route'):self.assertEqual(im.getpixel((size-2,size//2))[3],255)
        for k in ART:self.assertNotEqual(draw(k,16).tobytes(),scale(draw(k,32),16).tobytes())
    def test_history_exact_and_repeat(self):
        audit=Path(os.environ['ORIGINS_INVENTORY_SPRITE_AUDIT'])
        with TemporaryDirectory() as td:
            p=Path(td);a=p/'one';b=p/'two'
            build(audit,a);build(audit,b)
            files=[f for f in a.rglob('*') if f.is_file()]
            self.assertEqual(len(files),21)
            for f in files:self.assertEqual(f.read_bytes(),(b/f.relative_to(a)).read_bytes())
            witness=json.loads((a/'Realm-Wayfinding-Witness.json').read_text())
            self.assertTrue(witness['non_item_wayfinding'])
            self.assertFalse(witness['active'])
            self.assertEqual(set(witness['entries']),set(ART))
            wrong=p/'wrong';wrong.write_bytes(b'{}')
            with self.assertRaises(ValueError):build(wrong,p/'reject')
            self.assertFalse((p/'reject').exists())
