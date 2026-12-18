import os,json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from PIL import Image
from archived_equipment_finish import build,draw,ITEMS

class FinalArchive(unittest.TestCase):
    def test_inventory_silhouette_and_no_old_aliases(self):
        native=[draw(k).resize((16,16),Image.Resampling.NEAREST) for k,n in ITEMS.values()]
        shapes=[im.getchannel('A').tobytes() for im in native]
        self.assertEqual(len(set(shapes)),5)
        for im,a in zip(native,shapes):
            self.assertEqual(set(a),{0,255});self.assertTrue(30<=a.count(255)<=180)
            w=im.getbbox();self.assertTrue(min(w[0],w[1],16-w[2],16-w[3])>=1)
        # Ring opening, branch split, neckline are optically open at native 16 px.
        for i,point in [(0,(7,10)),(1,(8,5)),(4,(7,2))]:
            self.assertEqual(native[i].getpixel(point)[3],0,(i,point))
    def test_pins_repeat_and_complete_coverage(self):
        supplied=tuple(Path(os.environ['ORIGINS_ARCHIVE_'+k]) for k in ('OLD','CENSUS','PILOT','ACTION'))
        with TemporaryDirectory() as td:
            tmp=Path(td)
            build(*supplied,tmp/'a');build(*supplied,tmp/'b')
            for p in (tmp/'a').rglob('*'):
                if p.is_file():self.assertEqual(p.read_bytes(),(tmp/'b'/p.relative_to(tmp/'a')).read_bytes())
            p=tmp/'a'/'Archive-Equipment-Complete-Register.json'
            report=json.loads(p.read_text())
            self.assertEqual((report['semantic_states'],report['historical_owning_ids'],report['distinct_drawn_forms'],report['modern_supersessions']),(16,12,15,0))
            shield=[x for x in report['items'] if x['identity']['cmd']==421803]
            self.assertEqual({x['state'] for x in shield},{'idle','block'})
            self.assertEqual(len({x['candidate_rgba_sha256'] for x in shield}),1)
            self.assertEqual(sum(x['candidate_batch']=='archive_finish' for x in report['items']),5)
            self.assertEqual(len(list((tmp/'a'/'loose-textures').glob('*.png'))),5)
            fake=tmp/'fake';fake.write_bytes(b'not an approved input')
            with self.assertRaisesRegex(ValueError,'Unrecognized'):
                build(*supplied[:2],fake,supplied[3],tmp/'reject')
            self.assertFalse((tmp/'reject').exists())

if __name__=='__main__':unittest.main()
