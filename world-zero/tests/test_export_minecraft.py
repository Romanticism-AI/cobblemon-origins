from copy import deepcopy
import importlib.util
import json
from pathlib import Path
import re
import sys
import tempfile
import unittest
from zipfile import ZipFile

MODULE=Path(__file__).resolve().parents[1]/'export_minecraft.py'
sys.path.insert(0,str(MODULE.parent))
spec=importlib.util.spec_from_file_location('export_minecraft',MODULE)
wz=importlib.util.module_from_spec(spec)
sys.modules[spec.name]=wz
spec.loader.exec_module(wz)

def fixture(width=20,depth=17):
    terrain=[[[64,'grass_block',None] if x!=6 else [60,'sand',63] for x in range(width)] for z in range(depth)]
    return {'width':width,'depth':depth,'base_y':56,'terrain':terrain,
            'blocks':[[2,66,3,'spruce_planks'],[2,65,3,'lantern[hanging=true]'],
                      [4,64,5,'tuff'],[4,64,5,'air'],[5,65,8,'reeds']],
            'sites':{'gate':{'name':'Puerta del valle','x':3,'z':4,'kind':'view','radius':8}},
            'return_deck':[[6,64,4,'spruce_planks']],'spawn':[8,7],'spawn_y':65}

def replay_geometry(records):
    placed={}
    prefixes=['build/','liquid/','overlay/','detail/']
    for prefix in prefixes:
        for k in sorted(records):
            if not re.search(r'/'+prefix+r'\d+\.mcfunction$',k):
                continue
            for line in records[k].splitlines():
                line=line.removeprefix('execute in minecraft:overworld run ')
                words=line.split()
                if words[0]=='setblock':
                    placed[tuple(map(int,words[1:4]))]=words[4]
                if words[0]=='fill':
                    x1,y1,z1,x2,y2,z2=map(int,words[1:7])
                    assert (x1//16,z1//16)==(x2//16,z2//16)
                    assert (x2-x1+1)*(y2-y1+1)*(z2-z1+1)<=32768
                    for x in range(x1,x2+1):
                        for y in range(y1,y2+1):
                            for z in range(z1,z2+1):
                                placed[x,y,z]=words[7]
    return placed

class FormatTest(unittest.TestCase):
    def test_actual_command_geometry_and_gate(self):
        plan=wz.read_plan(fixture())
        files,meta=wz.compile_pack(plan)
        self.assertEqual(meta['chunk_count'],4)
        self.assertEqual(meta['spawn'],(8,65,7))
        self.assertEqual(meta['overlay_blocks'],4)
        cells=replay_geometry(files)
        self.assertEqual(cells[1,61,1],'minecraft:stone')
        self.assertEqual(cells[1,62,1],'minecraft:dirt')
        self.assertEqual(cells[1,64,1],'minecraft:grass_block')
        self.assertEqual(cells[6,63,2],'minecraft:water')
        self.assertEqual(cells[4,64,5],'minecraft:air')
        self.assertEqual(cells[2,65,3],'minecraft:lantern[hanging=true]')
        self.assertEqual(cells[5,65,8],'minecraft:sugar_cane')
        self.assertNotIn((6,64,4),cells)
        self.assertEqual(cells[19,64,16],'minecraft:grass_block')
        files2,_=wz.compile_pack(wz.read_plan(fixture(),include_return_deck=True))
        self.assertEqual(replay_geometry(files2)[6,64,4],'minecraft:spruce_planks')
        preflight=files['data/origins_zero/function/build/preflight.mcfunction']
        for x,z in [(0,0),(19,0),(0,16),(19,16)]:
            self.assertIn(f'unless block {x} 56 {z} minecraft:air',preflight)
        self.assertIn('execute if entity @a run return run function origins_zero:build/reject/0',preflight)
        self.assertNotIn('admin/build',files['data/origins_zero/function/load.mcfunction'])
        self.assertIn('probe_errors',files['data/origins_zero/function/build/finish.mcfunction'])
        self.assertIn('unless block',files['data/origins_zero/function/build/probe/0.mcfunction'])
        self.assertIn('owz.site_gate',files['data/origins_zero/function/tick.mcfunction'])
        self.assertIn('site/gate/hook',files['data/origins_zero/function/site/gate/enter.mcfunction'])
        self.assertIn('scoreboard players set #build owz_state 2',files['data/origins_zero/function/build/finish.mcfunction'])
    def test_sanctuary_and_adjoining_basin_stay_within_window_budget(self):
        plan = wz.read_plan(fixture(320, 432))
        files, meta = wz.compile_pack(plan)
        self.assertEqual(meta['terrain_columns'], 138240)
        self.assertEqual(meta['chunk_count'], 540)
        self.assertEqual(meta['load_windows'], 5)
        self.assertLessEqual(meta['max_forceload_chunks'], wz.LOAD_BUDGET)
        self.assertIn('forceload add 0 384 319 431',
                      files['data/origins_zero/function/window/build/4.mcfunction'])
        self.assertIn('forceload remove 0 384 319 431',
                      files['data/origins_zero/function/build/539.mcfunction'])
        with self.assertRaises(ValueError):
            wz.read_plan(fixture(320, 801))

    def test_upper_pass_does_not_grow_force_load_windows(self):
        obj = fixture(320, 608)
        obj['sites']['gate']['feet_y'] = 67
        plan = wz.read_plan(obj)
        files, meta = wz.compile_pack(plan)
        self.assertEqual(meta['terrain_columns'], 194560)
        self.assertEqual(meta['chunk_count'], 760)
        self.assertEqual(meta['load_windows'], 7)
        self.assertLessEqual(meta['max_forceload_chunks'], wz.LOAD_BUDGET)
        self.assertIn('positioned 3 67 4', files['data/origins_zero/function/tick.mcfunction'])

    def test_malformed_geometry_rejected(self):
        for malformed in ('wet','obstructed','outside','injection','wrong_shape','bool'):
            with self.subTest(malformed=malformed):
                obj=fixture()
                if malformed=='wet': obj['spawn']=[6,7];obj['spawn_y']=61
                if malformed=='obstructed': obj['blocks'].append([8,66,7,'stone'])
                if malformed=='outside': obj['blocks'].append([20,65,7,'stone'])
                if malformed=='injection': obj['blocks'].append([3,65,7,'stone\nsay nope'])
                if malformed=='wrong_shape': obj['terrain'][0].pop()
                if malformed=='bool': obj['base_y']=True
                with self.assertRaises(ValueError): wz.read_plan(obj)
    def test_zip_envelope_deterministic(self):
        with tempfile.TemporaryDirectory() as directory:
            root=Path(directory)
            src=root/'slice.json'
            src.write_text(json.dumps(fixture(144,128)),encoding='utf-8')
            name,report=wz.export(src,root/'one')
            wz.export(src,root/'two')
            self.assertEqual((root/'one'/name).read_bytes(),(root/'two'/name).read_bytes())
            with ZipFile(root/'one'/name) as package:
                self.assertIsNone(package.testzip())
                self.assertEqual(json.loads(package.read('pack.mcmeta'))['pack']['pack_format'],48)
                self.assertIn('data/minecraft/tags/function/load.json',package.namelist())
                self.assertNotIn('data/origins/function/tick.mcfunction',package.namelist())
            self.assertEqual(report['chunk_count'],72)
            self.assertEqual(report['terrain_columns'],18432)
if __name__=='__main__':
    unittest.main()
