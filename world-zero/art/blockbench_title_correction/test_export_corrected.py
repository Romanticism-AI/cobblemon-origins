import json,os,unittest,sys,subprocess,base64,copy
from pathlib import Path
from tempfile import TemporaryDirectory
from export_corrected import export,roster,artifact_parity
HERE=Path(__file__).parent
@unittest.skipUnless(os.getenv('ORIGINS_ART_CATALOG'),'exact Stage II required')
class TitleTest(unittest.TestCase):
 def test_canonical_titles_and_archive_immutability(self):
  catalog=Path(os.environ['ORIGINS_ART_CATALOG']);before=roster(catalog)
  with TemporaryDirectory() as t:
   out=Path(t)/'corrected';proof=export(catalog,HERE/'manifest.json',out)
   self.assertEqual(69,proof['sourceExporters'])
   self.assertEqual((81,81,1632,9792,0),(proof['correctedProjects'],proof['exactJavaParityProjects'],proof['cuboids'],proof['faces'],proof['crossLabelUUIDCollisions']))
   for row in proof['items']:
    self.assertEqual(json.loads((out/row['file']).read_text())['name'],row['label'])
    self.assertTrue(row['onlyRootTitleChanged'])
   self.assertEqual(roster(catalog),before)
 def test_wrong_manifest(self):
  catalog=Path(os.environ['ORIGINS_ART_CATALOG'])
  with TemporaryDirectory() as t:
   p=Path(t)/'manifest.json';v=json.loads((HERE/'manifest.json').read_text());v['rows'][0]['label']='Wrong';p.write_text(json.dumps(v))
   with self.assertRaises(ValueError):export(catalog,p,Path(t)/'out')
 def test_exact_face_texture_axis_and_atlas_tamper(self):
  with TemporaryDirectory() as t:
   out=Path(t)/'fixture';src=HERE.parent/'riverhull_shield'
   subprocess.run([sys.executable,str(src/'export_review.py'),str(src/'manual_source.json'),str(out)],check=True,capture_output=True)
   bb=json.loads(next(out.glob('*.bbmodel')).read_text())
   mp=next(out.glob('assets/*/models/item/*.json'));model=json.loads(mp.read_text());tex=next(out.glob('assets/*/textures/item/*_atlas.png'));raw=tex.read_bytes()
   artifact_parity(bb,out)
   ri=next(i for i,x in enumerate(model['elements']) if x.get('rotation',{}).get('angle'))
   face=next(iter(model['elements'][0]['faces']))
   for name,mutate in (
     ('wrong_axis',lambda b,j:j['elements'][ri]['rotation'].update(axis='x')),
     ('wrong_rescale',lambda b,j:j['elements'][ri]['rotation'].update(rescale=True)),
     ('wrong_texture',lambda b,j:j['elements'][0]['faces'][face].update(texture='#missing')),
     ('wrong_bb_slot',lambda b,j:b['elements'][0]['faces'][face].update(texture=1)),
     ('wrong_face_rotation',lambda b,j:j['elements'][0]['faces'][face].update(rotation=90)),
     ('wrong_cullface',lambda b,j:j['elements'][0]['faces'][face].update(cullface='north')),
     ('wrong_texture_dims',lambda b,j:b['textures'][0].update(width=32)),
     ('both_uv_out_of_range',lambda b,j:(b['elements'][0]['faces'][face].update(uv=[0,0,68,12]),j['elements'][0]['faces'][face].update(uv=[0,0,17,3])))):
    with self.subTest(name=name):
     b,j=copy.deepcopy(bb),copy.deepcopy(model);mutate(b,j);mp.write_text(json.dumps(j))
     with self.assertRaises(ValueError):artifact_parity(b,out)
   mp.write_text(json.dumps(model));bad=bytearray(raw);bad[16:20]=(32).to_bytes(4,'big');tex.write_bytes(bad)
   b=copy.deepcopy(bb);b['textures'][0]['source']='data:image/png;base64,'+base64.b64encode(bad).decode()
   with self.assertRaises(ValueError):artifact_parity(b,out)
if __name__=='__main__':unittest.main()
