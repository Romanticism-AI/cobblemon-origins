"""Check grouped HTML against exact signed IDs and real embedded RGBA bytes."""
from base64 import b64decode
from collections import Counter
from hashlib import sha256
from html.parser import HTMLParser
from io import BytesIO
import json,os,tempfile,unittest
from pathlib import Path
from PIL import Image
from build_catalogue import catalogue,HERE


class View(HTMLParser):
    def __init__(self):
        super().__init__()
        self.family=None
        self.drop=None
        self.families=[]
        self.rows=[]
        self.pictures=[]
        self.realm_groups=set()

    def handle_starttag(self,tag,attrs):
        a=dict(attrs)
        if tag=='section' and a.get('id')!='holds':self.realm_groups.add(a.get('id'))
        if tag=='article' and 'data-family' in a:
            self.family=a['data-family'];self.families.append(self.family)
        if tag=='div' and 'data-name' in a:
            self.drop=(self.family,a['data-name'],a['data-category']);self.rows.append(self.drop)
        if tag=='img':
            self.pictures.append((self.drop,a['class'],int(a['width']),int(a['height']),a['src']))


@unittest.skipUnless(os.environ.get('ORIGINS_ART_CATALOG'),'exact signed catalog required')
class CatalogueTest(unittest.TestCase):
    catalog=Path(os.environ.get('ORIGINS_ART_CATALOG','/nonexistent-exact-catalog'))

    def test_exact_grouped_html_and_actual_pixel_hashes(self):
        html,cov,holds=catalogue(self.catalog)
        parser=View();parser.feed(html)
        batch=json.loads(self.catalog.read_text())['batch']
        expected={(b['id'],d['name'],d['category']) for b in batch for d in b['drops']}
        self.assertEqual(set(parser.rows),expected)
        self.assertEqual(len(parser.rows),len(expected))
        self.assertEqual(set(parser.families),{b['id'] for b in batch})
        self.assertEqual(len(parser.families),77)
        self.assertEqual(parser.realm_groups,{'Articuno','Zapdos','Moltres','Cross-realm'})
        refs={(v['name'],v['category']):v for v in cov['items']}
        by=Counter()
        for (family,name,cat),variant,w,h,src in parser.pictures:
            self.assertIn((w,h),{(16,16),(64,64)});by[((family,name,cat),variant)]+=1
            self.assertTrue(src.startswith('data:image/png;base64,'))
            im=Image.open(BytesIO(b64decode(src.split(',',1)[1])))
            self.assertEqual(im.size,(16,16));self.assertEqual(im.mode,'RGBA')
            self.assertEqual(sha256(im.tobytes()).hexdigest(),refs[(name,cat)]['rgbaSha256'])
        self.assertEqual(by,{(r,k):2 for r in expected for k in ('native','zoom')})
        self.assertEqual(len(holds),34)
        self.assertIn('HELD — silhouette',html)
        self.assertNotIn('chance_pct',html)
        self.assertNotIn('<script',html)

    def test_unsigned_hold_refused(self):
        q=json.loads((HERE/'quality_holds.json').read_text());q['holds']['Invented item']='Invalid'
        with tempfile.TemporaryDirectory() as td:
            p=Path(td)/'q.json';p.write_text(json.dumps(q))
            with self.assertRaisesRegex(ValueError,'unsigned/missing hold reason'):
                catalogue(self.catalog,quality=p)


if __name__=='__main__':
    unittest.main()
