"""Separate actual detached native marker saves and synthetic signed qualification strikes."""
from pathlib import Path
from uuid import UUID
from tempfile import TemporaryDirectory
from hmac import digest
from dataclasses import replace
import os,unittest,json
from corrected_frostiron_qualification import *
from corrected_resource_marker_journal import Book as MarkerBook,Journal as MarkerJournal,Seat,saved,seal,NATIVE
from corrected_food_source import Book as FoodBook
from corrected_starter_harvest_source import Book as StarterBook
from corrected_owner_fence import LANES
from test_corrected_resource_markers import Host as MarkerHost
from test_corrected_starter_acquisition import FH
U=lambda n:str(UUID(int=n))
class Host:
 def exact_native_qualification_hit(self,*a):return True
class Test(unittest.TestCase):
 def test_four_native_markers_nine_sample_hits_restart(self):
  if not os.getenv('ORIGINS_COMMERCIAL_MARKERS_GOLDEN'):self.skipTest('actual detached commercial marker native proof required')
  terrain=Path(os.environ['ORIGINS_CORRECTED_WOODLAND']).read_bytes();providers=Path(os.environ['ORIGINS_CORRECTED_PROVIDER_CONTAINER']).read_bytes();b=Book(terrain,providers);mb=MarkerBook(FoodBook(b.stage,terrain,providers),StarterBook(b.stage,terrain,providers),b);mh=MarkerHost();host=Host()
  rows=[json.loads(x.split('CORRECTED_RESOURCE_MARKER_GOLDEN ',1)[1]) for x in Path(os.environ['ORIGINS_COMMERCIAL_MARKERS_GOLDEN']).read_text().splitlines() if 'CORRECTED_RESOURCE_MARKER_GOLDEN ' in x];self.assertEqual(len(rows),4)
  with TemporaryDirectory() as d:
   keys={k:bytes([i+1])*32 for i,k in enumerate(sorted(LANES))};fh=FH();f=CorrectedOwnerFenceJournal(Path(d)/'f',U(1),U(2),b.stage,b.geometry,b.packset,keys,b'v'*32,fh);mj=MarkerJournal(Path(d)/'m',mb,U(1),U(2),'a'*64,b'm'*32,b'n'*32,create=True);seats={}
   for row in rows:
    doc=json.loads(row['seat']);doc.pop('schema');seat=Seat(**doc);tag=seal(seat,b'm'*32);mj.prepare(mh,seat,tag);mj.claim(mh,seat,tag,100);mj.observe(mh,seat,tag,101);proof=mj.recover(mh,seat,tag,row['raw'].encode(),bytes.fromhex(row['tag']));self.assertEqual(mj.resolve(seat.kind,seat.site,seat.marker,proof),seat);seats[seat.site]=(seat,proof)
   j=Journal(Path(d)/'q',b,f,b'q'*32,marker_journal=mj,create=True)
   for i,face in enumerate(FACES):
    seat,proof=seats[face]
    for tick in (1000+i*100,1006+i*100,1012+i*100):
     q=Hit(U(3),U(1),U(2),U(4),U(999),seat.marker,proof,face,tick,0,6,'a'*64,'b'*64);q=replace(q,event=event(b,q));raw=canonical(fields(b,q));w=Wire(raw,digest(b'q'*32,(HIT+'\0').encode()+raw,'sha256'));p=j.observe(host,q,w)
    self.assertTrue(p)
    with self.assertRaises(ValueError):j.observe(host,q,w)
   qual=j.qualifications(U(3));self.assertEqual(len(set(qual)),3);self.assertEqual(j.qualifications(U(4)),())
   j.close();j=Journal(Path(d)/'q',b,f,b'q'*32,marker_journal=mj);self.assertEqual(j.qualifications(U(3)),qual)
   j.close();mj.close();f.close()
if __name__=='__main__':unittest.main()
