"""Detached native RegionFile evidence for all 18 resource sites in both corrected scopes."""
from corrected_resource_marker_journal import *
from corrected_profession_sources import PITH,WOODLAND
from tempfile import TemporaryDirectory
import unittest
class Host:
 def corrected_marker_activation_and_shape(self,*a):return True
 def exact_marker_absent(self,*a):return True
 def exact_marker_live(self,*a):return True
 def exact_marker_saved_entity(self,*a):return True
class Test(unittest.TestCase):
 def test_exact_36_native_resource_markers(self):
  path=os.getenv('ORIGINS_CORRECTED_RESOURCE_MARKERS_GOLDEN')
  if not path:self.skipTest('detached native actual RegionFile marker fixture required')
  rows=[json.loads(x.split('CORRECTED_RESOURCE_MARKER_GOLDEN ',1)[1]) for x in Path(path).read_text().splitlines() if 'CORRECTED_RESOURCE_MARKER_GOLDEN ' in x];self.assertEqual(len(rows),36)
  providers=Path(os.environ['ORIGINS_CORRECTED_PROVIDER_CONTAINER']).read_bytes();host=Host()
  for stage,var in ((PITH,'ORIGINS_CORRECTED_PITH'),(WOODLAND,'ORIGINS_CORRECTED_WOODLAND')):
   terrain=Path(os.environ[var]).read_bytes();book=Book(FoodBook(stage,terrain,providers),StarterBook(stage,terrain,providers));subset=[r for r in rows if json.loads(r['seat'])['stage']==stage];self.assertEqual(len(subset),18)
   with TemporaryDirectory() as tmp:
    p=Path(tmp)/'marker';first=json.loads(subset[0]['seat']);j=Journal(p,book,first['world'],first['deployment'],first['runtime'],b'k'*32,b'n'*32,create=True);saved_rows=[]
    try:
     for r in subset:
      d=json.loads(r['seat']);d.pop('schema');s=Seat(**d);self.assertEqual(canonical(s.fields()),r['seat'].encode());tag=seal(s,b'k'*32);j.prepare(host,s,tag);j.claim(host,s,tag,100)
      with self.assertRaises(ValueError):j.claim(host,s,tag,101)
      j.observe(host,s,tag,101);proof=j.recover(host,s,tag,r['raw'].encode(),bytes.fromhex(r['tag']));self.assertEqual(j.durable(s,tag),proof);saved_rows.append((s,tag,proof))
     j.close();j=Journal(p,book,first['world'],first['deployment'],first['runtime'],b'k'*32,b'n'*32)
     for s,tag,proof in saved_rows:self.assertEqual(j.durable(s,tag),proof)
    finally:j.close()
if __name__=='__main__':unittest.main()

def marker_row(stage,kind,site):
 rows=[json.loads(x.split('CORRECTED_RESOURCE_MARKER_GOLDEN ',1)[1]) for x in Path(os.environ['ORIGINS_CORRECTED_RESOURCE_MARKERS_GOLDEN']).read_text().splitlines() if 'CORRECTED_RESOURCE_MARKER_GOLDEN ' in x]
 for r in rows:
  d=json.loads(r['seat'])
  if (d['stage'],d['kind'],d['site'])==(stage,kind,site):
   d.pop('schema');return Seat(**d),r
 raise ValueError('exact detached native marker site absent')
def fixture_journal(path,stage,kind,site):
 s,r=marker_row(stage,kind,site);terrain=Path(os.environ['ORIGINS_CORRECTED_PITH' if stage==PITH else 'ORIGINS_CORRECTED_WOODLAND']).read_bytes();providers=Path(os.environ['ORIGINS_CORRECTED_PROVIDER_CONTAINER']).read_bytes();book=Book(FoodBook(stage,terrain,providers),StarterBook(stage,terrain,providers));host=Host();j=Journal(path,book,s.world,s.deployment,s.runtime,b'm'*32,b'r'*32,create=True);tag=seal(s,b'm'*32);j.prepare(host,s,tag);j.claim(host,s,tag,100);j.observe(host,s,tag,101);raw=r['raw'].encode();proof=j.recover(host,s,tag,raw,digest(b'r'*32,(NATIVE+'\0').encode()+raw,'sha256'));return j,s,proof
