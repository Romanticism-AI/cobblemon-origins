import hashlib
import json
import os
from pathlib import Path
import tempfile
import unittest
from PIL import Image
from archived_equipment_sprites import art, render, REDRAW

class ArchivedEquipment(unittest.TestCase):
    def setUp(self):
        self.temp=tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.work=Path(self.temp.name)
        self.old=Path(os.environ['ORIGINS_HISTORICAL_SPRITE_ZIP'])
        self.census=Path(os.environ['ORIGINS_SPRITE_CENSUS_JSON'])
    def test_twice(self):
        for name in ('A','B'): render(self.old,self.census,self.work/name)
        a,b=(self.work/p for p in 'AB')
        assert sorted(str(p.relative_to(a)) for p in a.rglob('*'))==sorted(str(p.relative_to(b)) for p in b.rglob('*'))
        for p in a.rglob('*'):
            if p.is_file(): self.assertEqual(p.read_bytes(),(b/p.relative_to(a)).read_bytes())
        loose={Path('loose-textures')/f'{i}.png' for i in REDRAW}
        self.assertEqual({p.relative_to(a) for p in (a/'loose-textures').rglob('*')},loose)
        for e in json.loads((a/'Sprite-Witness.json').read_text()):
            png=a/'loose-textures'/f'{e["carry"]["cmd"]}.png'
            self.assertEqual(hashlib.sha256(png.read_bytes()).hexdigest(),e['candidate_png_sha256'])
            with Image.open(png) as image: self.assertEqual(image.size,(32,32))
    def test_fake_evidence_rejected(self):
        false=self.work/'bad'
        false.write_bytes(b'not retained evidence')
        for old,census in [(false,self.census),(self.old,false)]:
            with self.assertRaisesRegex(ValueError,'wrong historical evidence'):
                render(old,census,self.work/'fail')
        self.assertFalse((self.work/'fail').exists())
    def test_states_not_flattened(self):
        o=self.work/'state'
        render(self.old,self.census,o)
        l=json.loads((o/'Legacy-Equipment-Supersession.json').read_text())
        self.assertEqual(len(l),16)
        self.assertEqual(len({x['historical_owner']['cmd'] for x in l}),12)
        self.assertEqual(len({x['semantic_id']+':'+x['state'] for x in l}),16)
        by=lambda k:{x['state']:x for x in l if x['semantic_id'].endswith('/'+k)}
        shield=by('breakwater')
        self.assertEqual(set(shield),{'idle','block'})
        self.assertEqual(shield['block']['historical_pixels'],shield['idle']['historical_pixels'])
        loom=by('loom')
        self.assertEqual(set(loom),{'idle','pull0','pull1','pull2'})
        self.assertEqual(len({dig for x in loom.values() for dig in x['historical_pixels']}),4)
        self.assertTrue(all(x['exact_modern_semantic_supersession'] is None for x in l))
        self.assertEqual(sum(x['candidate'] is not None for x in l),5)
    def test_design_witness_at_native16(self):
        imgs={k:art(k).resize((16,16),Image.Resampling.NEAREST) for k in REDRAW.values()}
        self.assertEqual(len({x.getchannel('A').tobytes() for x in imgs.values()}),5)
        for img in imgs.values():
            self.assertTrue(42<=sum(v==255 for v in img.getchannel('A').tobytes())<=142)
        for key,coords in [('float',(8,8)),('needle',(4,8)),('dune',(7,4)),('ember',(7,3)),('vigil',(9,6))]:
            self.assertEqual(imgs[key].getpixel(coords)[3],0,(key,coords))
if __name__=='__main__': unittest.main()
