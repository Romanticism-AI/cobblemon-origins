"""Actual OFF final stage cannot inherit any older economy mutation/journal authority."""
import os,unittest,sys
from pathlib import Path
from tempfile import TemporaryDirectory
from dataclasses import replace
from hashlib import sha256
from zipfile import ZipFile
WORLD_ROOT=Path(__file__).resolve().parents[1]
for sub in (WORLD_ROOT,WORLD_ROOT/'platform',WORLD_ROOT/'continental'):
 sys.path.insert(0,str(sub))
import workshop_native_cas as w,native_gather_node_journal as n,field_use_native_cas as x,field_gather_wear as g
import test_field_use_native_cas as field,test_native_gather_node_journal as gather,test_workshop_native_cas as fixture
from iceglass_commercial_miner import Refused,verify_shelf_geometry,verify_current_geometry
FINAL='cb094dbb983a16ec2381f7ba904d0d0c5e4965dca66744402ec6c1d7f3d4ee4e'
STAGE='591330e68676e97ac9180e520cd548e8dcd0670d282e059b9e38258c5c44ed4a'
class FinalStageTransportTest(unittest.TestCase):
 @classmethod
 def setUpClass(cls):
  raw=os.getenv('ORIGINS_FINAL_PHYSICAL_GEOMETRY');stage=os.getenv('ORIGINS_FINAL_PHYSICAL_STAGE')
  if not raw or not stage:raise unittest.SkipTest('exact final geometry and staged archive required')
  cls.raw=Path(raw).read_bytes();cls.stage=Path(stage)
  if sha256(cls.raw).hexdigest()!=FINAL or sha256(cls.stage.read_bytes()).hexdigest()!=STAGE:raise AssertionError('wrong exact final sources')
  gather.NativeGather.setUpClass();cls.old=gather.NativeGather.book;cls.field=gather.NativeGather.field
 def test_final_geometry_never_adopts_old_commercial_or_workshop(self):
  for fn in (verify_shelf_geometry,verify_current_geometry):
   with self.assertRaises(Refused):fn(self.raw)
  graph=Path(os.environ['ORIGINS_WORKSHOP_GRAPH']).read_bytes()
  with ZipFile(self.stage) as z:pack=z.read('ORIGINS-Staged-Physical-33-OFF/datapacks/ORIGINS-Canonical-Workshops-OFF.zip')
  with self.assertRaises(Refused):w.Book(graph,pack,physical_geometry=self.raw)
  self.assertEqual(len(self.old.field.book.recipes),15)
 def test_corrected_final_gather_sources_require_separate_writer(self):
  with ZipFile(self.stage) as z:
   pre="ORIGINS-Staged-Physical-33-OFF/datapacks/";frost=z.read(pre+"ORIGINS-Canonical-Frostpine-OFF.zip");corrected=z.read(pre+"ORIGINS-Canonical-Blackglass-Copper-OFF.zip")
  with self.assertRaises(Refused):g.Book(self.field,frost,corrected)
 def test_final_actual_field_scope_cannot_reuse_old_proof(self):
  f=field.FieldUse();f.book=self.field;r,s,e=f.fixture('cistern_fitting',3,0)
  valid=x.plan(self.field,r,s,e);self.assertEqual(valid.request,r)
  with self.assertRaises(Refused):x.plan(self.field,r,replace(s,stage=FINAL),replace(e,stage=FINAL))
 def test_final_event_native_correct_identity_still_refused_before_journal(self):
  f=field.FieldUse();f.book=self.field;r,s,e=f.fixture('cistern_fitting',3,6);site=self.old.sites['basalt_shoulder'];host=gather.Host(s,site)
  with TemporaryDirectory() as tmp:
   path=Path(tmp)/'old-node';j=n.Journal(path,fixture.WORLD,self.old,create=True);before=path.read_bytes()
   h=host.hit(10,fixture.U(30));host.h=replace(h,stage=FINAL,event=n.native_event_id(FINAL,h.owner,h.marker,h.site,h.tick))
   with self.assertRaises(Refused):j.submit(host,fixture.OWNER,host.h.event)
   self.assertEqual(path.read_bytes(),before);self.assertEqual(host.calls,0);j.close()
if __name__=='__main__':unittest.main()
