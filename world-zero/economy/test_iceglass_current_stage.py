"""Current commercial site lineage is exact. No native real issuer fixture."""
from dataclasses import replace
from io import BytesIO
from pathlib import Path
from tempfile import TemporaryDirectory
from zipfile import ZipFile
import os,unittest
import iceglass_commercial_miner as m
import iceglass_current_stage as stage
import iceglass_physical_shelf_stage as shelf
from iceglass_commercial_workface import compile_pack
from test_iceglass_commercial_miner import Host,uid
from test_iceglass_native_commit import NativeDouble
import iceglass_native_commit as commit
class CurrentNativeDouble(NativeDouble):
    def commit_once_on_server_thread(self,p):
        super().commit_once_on_server_thread(p);self.saved=replace(self.saved,geometry=m.SHELF_GEOMETRY)

class Current(unittest.TestCase):
 @classmethod
 def setUpClass(cls):
    p=os.getenv('ORIGINS_ICEGLASS_CURRENT_GEOMETRY')
    if not p:raise unittest.SkipTest('exact 02c native geometry required')
    cls.raw=Path(p).read_bytes()
    q=os.getenv("ORIGINS_ICEGLASS_PHYSICAL_SHELF");s=os.getenv("ORIGINS_ICEGLASS_QUAL_SOURCE")
    if not q or not s:raise unittest.SkipTest("exact physical shelf and original qualification pack required")
    cls.physical=Path(q).read_bytes();cls.qual=Path(s).read_bytes()
 def test_current_pack_only_metadata_changed(self):
    current=stage.compile_current(self.raw);self.assertEqual(stage.h(current),'dba0d370687940628abbf74daaad4775307c3e57a5428f20d2f8fedf43a4575b')
    with ZipFile(BytesIO(compile_pack())) as a,ZipFile(BytesIO(current)) as b:
        self.assertEqual(a.namelist(),b.namelist());self.assertEqual([n for n in a.namelist() if a.read(n)!=b.read(n)],[stage.META])
    with self.assertRaises(m.Refused):stage.compile_current(b'not actual 02c')
 def test_physical_qualification_corrected_shape_no_grant(self):
    q,c,e=shelf.compile_shelf(self.physical,self.qual);self.assertEqual(e["exactPhysicalStates"],44);self.assertEqual(e["loadedGuardsCorrected"],11)
    self.assertEqual(e["qualification"],"90dc9e5bc8470a6878ead43d05e8a08739629d8edb2190bf2ddc1d647d1d4605");self.assertEqual(e["commercial"],"889cf7b41ff257d345987e5b48a8d8da131efeb90becf7ded21e005b0964a968")
    with ZipFile(BytesIO(q)) as z:
        self.assertEqual(z.read(shelf.NS+"operator/place.mcfunction"),b"return 0\n")
        shape=z.read(shelf.NS+"shape.mcfunction");self.assertIn(b"minecraft:smithing_table",shape);self.assertNotIn(b"if block",shape)
    with self.assertRaises(m.Refused):shelf.compile_shelf(self.raw,self.qual)
 def test_current_journal_does_not_alias_history_or_accept_training(self):
    with TemporaryDirectory() as d:
        p=Path(d)/'ledger.sqlite';owner,world,marker=uid(),uid(),uid();host=CurrentNativeDouble(owner,world,marker)
        with self.assertRaises(m.Refused):m.Journal(p,world,create=True,current_geometry=self.raw)
        J=m.Journal(p,world,create=True,current_geometry=self.physical)
        with self.assertRaises(m.Refused):J.issue(host,owner,uid(),0)
        host.s=replace(host.s,geometry=m.SHELF_GEOMETRY,region=m.SHELF_REGION);prior=host.p
        host.p=replace(prior,level=5,xp=10)
        with self.assertRaises(m.Refused):J.issue(host,owner,uid(),0)
        host.p=prior;order=J.issue(host,owner,uid(),0);self.assertEqual(order.before,order.after)
        host.finish(order);host.r=replace(host.r,tool=replace(host.r.tool,identity='origins_forge_training'))
        with self.assertRaises(m.Refused):J.settle(host,owner)
        host.accept(order)
        with self.assertRaises(m.Refused):J.settle(host,owner)
        # Native double supplies exact synthetic same-file proof; no real player.
        commit.invoke(J,host,owner);self.assertIn(m.SHELF_GEOMETRY,J.current_receipt(order.nonce));J.close()
        with self.assertRaises(m.Refused):m.Journal(p,world)
        J=m.Journal(p,world,current_geometry=self.physical)
        with self.assertRaises(m.Refused):J.issue(host,owner,uid(),1)
        J.close()
