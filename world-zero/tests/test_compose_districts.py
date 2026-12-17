from copy import deepcopy
from hashlib import sha256
import json
from pathlib import Path
import re
import sys
from tempfile import TemporaryDirectory
import unittest
from zipfile import ZipFile

from test_export_minecraft import fixture
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import compose_districts as c

class ComposeTest(unittest.TestCase):
    def setUp(self):
        t=TemporaryDirectory();self.addCleanup(t.cleanup); self.dir=Path(t.name)
        geometry=fixture(20,17)
        raw=json.dumps(geometry).encode()
        (self.dir/'geometry.json').write_bytes(raw)
        self.input={'schema':'origins.world-zero.compose.v1','districts':[
            {'id':'articuno','realm':'articuno','status':'existing','origin':[0,0],'size':[320,432]},
            {'id':'zapdos_test','realm':'zapdos','status':'preview','origin':[-640,512],'size':[20,17],
             'geometry':'geometry.json','sha256':sha256(raw).hexdigest()},
            {'id':'moltres','realm':'moltres','status':'planned'},
        ]}
        manifest=self.dir/'compose.json';manifest.write_text(json.dumps(self.input))
        self.manifest=manifest
    def plan(self,s=None):return c.read_manifest(s or self.input,self.dir)
    def test_offset_bounds_and_never_activate(self):
        d=self.plan();report=c.report(d);v=report['districts'][1]
        self.assertEqual(v['world_preview_point'],(-632,65,519))
        self.assertEqual(v['world_sites']['gate']['x'],-637)
        self.assertEqual(v['world_sites']['gate']['z'],516)
        self.assertEqual(report['realms_activated'],[])
        self.assertEqual(v['world_bounds'],(-640,512,-621,528))
        f=c.compile_districts(d)
        self.assertFalse(any('/articuno/' in k or '/moltres/' in k for k in f))
        self.assertIn('data/origins_compose/function/admin/zapdos_test/install.mcfunction',f)
        allcommands=''.join(f.values())
        for k in ('spawnpoint','setworldspawn','teleport','owz_realm','gamemode'):
            self.assertNotIn(k,allcommands)
        self.assertIn('setblock -636 64 517 minecraft:air',allcommands)
    def test_preflight_all_mutable_layers_and_rejects_existing_ticket(self):
        d=self.plan();f=c.compile_districts(d)
        root='data/origins_compose/function/district/zapdos_test/'
        self.assertIn('forceload query -640 512',f[root+'preflight/0/open.mcfunction'])
        v=f[root+'preflight/0/chunk/0.mcfunction']
        self.assertIn('unless block -640 319 512 minecraft:air',v)
        self.assertIn('unless block -625 319 527 minecraft:air',v)
        self.assertIn('unless blocks -640 56 512 -625 56 527 -640 319 512 all',v)
        self.assertIn('unless blocks -640 66 512 -625 66 527 -640 319 512 all',v)
        self.assertNotIn('setblock',v)
        self.assertTrue(f[root+'reject/0.mcfunction'].strip().endswith('return 0'))
        self.assertIn('execute if entity @a',f[root+'base/0/chunk/0.mcfunction'])
    def test_invalid_layouts_fail_closed(self):
        for what in ('intersect','align','shrink','activate','digest','climb'):
            bad=deepcopy(self.input);a=bad['districts'][1]
            if what=='intersect':a['origin']=[304,416]
            if what=='align':a['origin']=[-639,512]
            if what=='shrink':bad['districts'][0]['size']=[146,432]
            if what=='activate':bad['districts'][2]['anchor']=[12,64,96]
            if what=='digest':a['sha256']='0'*64
            if what=='climb':a['geometry']='../geometry.json'
            with self.subTest(what=what):
                with self.assertRaises(ValueError):self.plan(bad)
    def test_local_built_fixture_only_with_explicit_discard(self):
        g=fixture(20,17); g['realms']={'zapdos':{'status':'built'}}
        raw=json.dumps(g).encode();(self.dir/'geometry.json').write_bytes(raw)
        self.input['districts'][1]['sha256']=sha256(raw).hexdigest()
        with self.assertRaisesRegex(ValueError,'explicit discard'):self.plan()
        self.input['districts'][1]['discard_local_fixture_realm']=True
        d=self.plan()
        self.assertTrue(c.report(d)['districts'][1]['discarded_realm_marker'])
        self.assertFalse(c.report(d)['districts'][1]['can_activate_realm'])

    def test_large_preview_windows_are_bounded(self):
        raw=json.dumps(fixture(320,144)).encode()
        (self.dir/'geometry.json').write_bytes(raw)
        a=self.input['districts'][1]
        a['size']=[320,144];a['sha256']=sha256(raw).hexdigest()
        chunks=c.compile_districts(self.plan())
        windows=set()
        for s in chunks.values():
            for m in re.finditer(r'forceload add (-?\d+) (-?\d+) (-?\d+) (-?\d+)',s):
                x,z,u,v=map(int,m.groups())
                windows.add((x,z,u,v))
                self.assertLessEqual((u//16-x//16+1)*(v//16-z//16+1),96)
        self.assertEqual(len(windows),3)
    def test_archive_deterministic_and_planned_allowlist(self):
        c.export(self.manifest,self.dir/'one')
        c.export(self.manifest,self.dir/'two')
        n='ORIGINS-District-Composition.zip'
        self.assertEqual((self.dir/'one'/n).read_bytes(),(self.dir/'two'/n).read_bytes())
        with ZipFile(self.dir/'one'/n) as z:
            self.assertIsNone(z.testzip())
            self.assertEqual(json.loads(z.read('pack.mcmeta'))['pack']['pack_format'],48)
            self.assertNotIn('data/minecraft/tags/function/tick.json',z.namelist())

if __name__=='__main__':unittest.main()
