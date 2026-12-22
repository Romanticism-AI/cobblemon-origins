"""Actual corrected source and detached native saved marker proof golden tests."""
from corrected_lockbank_marker_journal import *
from corrected_lockbank_source import PITH,WOODLAND
from tempfile import TemporaryDirectory
from dataclasses import replace
from pathlib import Path
import unittest
class Host:
 def corrected_marker_activation_and_shape(self,*a):return True
 def exact_marker_absent(self,*a):return True
 def exact_marker_live(self,*a):return True
 def exact_marker_saved_entity(self,*a):return True
class Test(unittest.TestCase):
 def test_exact_two_corrected_scopes(self):
  path=os.getenv('ORIGINS_CORRECTED_LOCKBANK_GOLDEN')
  if not path:self.skipTest('actual native saved marker detached golden required')
  rows=[json.loads(r.split('CORRECTED_LOCKBANK_MARKER_GOLDEN ',1)[1]) for r in Path(path).read_text().splitlines() if 'CORRECTED_LOCKBANK_MARKER_GOLDEN ' in r];self.assertEqual(len(rows),2)
  providers=Path(os.environ['ORIGINS_CORRECTED_PROVIDER_CONTAINER']).read_bytes()
  for row in rows:
   d=json.loads(row['seat']);d.pop('schema');d.pop('legacy');s=Seat(**d);terrain=Path(os.environ['ORIGINS_CORRECTED_PITH' if s.stage==PITH else 'ORIGINS_CORRECTED_WOODLAND']).read_bytes();b=Book(s.stage,terrain,providers);self.assertEqual(canonical(s.fields()),row['seat'].encode());tag=seal(s,b'k'*32);raw=row['raw'].encode();native=bytes.fromhex(row['tag']);host=Host()
   with TemporaryDirectory() as tmp:
    p=Path(tmp)/'marker';j=Journal(p,b,s.world,s.deployment,s.runtime,b'k'*32,b'n'*32,create=True)
    try:
     j.prepare(host,s,tag);j.claim(host,s,tag,100);j.close();j=Journal(p,b,s.world,s.deployment,s.runtime,b'k'*32,b'n'*32)
     with self.assertRaises(ValueError):j.claim(host,s,tag,101)
     with self.assertRaises(ValueError):j.durable(s,tag)
     j.observe(host,s,tag,101)
     with self.assertRaises(ValueError):j.recover(host,s,tag,raw,b'X'*32)
     proof=j.recover(host,s,tag,raw,native);self.assertEqual(j.durable(s,tag),proof)
     j.close();j=Journal(p,b,s.world,s.deployment,s.runtime,b'k'*32,b'n'*32);self.assertEqual(j.durable(s,tag),proof)
     with self.assertRaises(ValueError):j.prepare(host,replace(s,generation=2),tag)
    finally:j.close()
if __name__=='__main__':unittest.main()
