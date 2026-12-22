import os,sys,json,hashlib,unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from zipfile import ZipFile
from io import BytesIO
from PIL import Image
sys.path.insert(0,str(Path(__file__).resolve().parent))
import build_stage33_basic_visual_stack_index as b
class VisualIndex(unittest.TestCase):
 def test_bad_pack(self):
  with TemporaryDirectory() as t:
   p=Path(t)/'bad';p.write_bytes(b'{}')
   with self.assertRaisesRegex(ValueError,'wrong exact review input'):b.build(p,p,p,p,Path(t)/'out')
 @unittest.skipUnless(all(os.getenv(x) for x in ('ORIGINS_BASIC_INDEX','ORIGINS_ITEM_PACK','ORIGINS_WEARABLE_REVIEW','ORIGINS_STOCK_CLIENT')),'exact inputs')
 def test_deterministic_exact_variant(self):
  inputs=[Path(os.environ[x]) for x in ('ORIGINS_BASIC_INDEX','ORIGINS_ITEM_PACK','ORIGINS_WEARABLE_REVIEW','ORIGINS_STOCK_CLIENT')]
  with TemporaryDirectory() as t:
   a=Path(t)/'a';c=Path(t)/'b';i=b.build(*inputs,a);j=b.build(*inputs,c)
   self.assertEqual(i,j);self.assertEqual(len(i['rows']),126);self.assertEqual(sum(x['wear'] is not None for x in i['rows']),36)
   for f in a.iterdir():self.assertEqual(f.read_bytes(),(c/f.name).read_bytes())
   with ZipFile(inputs[1]) as old,ZipFile(a/'ORIGINS-All126-Untinted-Armor-Items-OFF.zip') as new:
    oldnames=set(old.namelist());newnames=set(new.namelist());self.assertEqual(newnames-oldnames,{b.BLANK_FILE})
    diff={n for n in oldnames if new.read(n)!=old.read(n)}
    self.assertEqual(len(diff),37);self.assertIn(b.META,diff)
    m1=json.loads(old.read(b.META));m2=json.loads(new.read(b.META))
    self.assertEqual(m1['reservedAll126'],m2['reservedAll126'])
    for x,y in zip(m1['items'],m2['items'],strict=True):
     self.assertEqual(x['sourceOriginalInventoryPNG'],y['sourceOriginalInventoryPNG']);self.assertEqual(old.read(x['referenceIconFile']),new.read(y['referenceIconFile']))
     if x['modelFile'] in diff:self.assertTrue(x['carrier'].startswith('minecraft:leather_'))
    blank=Image.open(BytesIO(new.read(b.BLANK_FILE))).convert('RGBA');self.assertEqual(blank.size,(16,16));self.assertEqual(blank.getchannel('A').getbbox(),None)
if __name__=='__main__':unittest.main()
