import copy
import hashlib
import json
from pathlib import Path
import re
import sys
import tempfile
import unittest
from zipfile import ZipFile
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import sparse_world as sw

def part(cx,cz,rows):
    return dict(cx=cx,cz=cz,rows=[f'{v:04x}' for v in rows])

def case():
    return {'schema':sw.MASK_SCHEMA,'chunk_size':16,'realms':{
        'articuno':{'chunks':[part(-101,121,[3,0,1]+[0]*13)]},
        'zapdos':{'chunks':[part(-101,121,[4,0,0]+[0]*13)]},
        'moltres':{'chunks':[part(137,-126,[0]*15+[0x8000])]}}}

def job(sha,cols=None):
    return {'schema':sw.JOB_SCHEMA,'private_test':True,'job_id':'atlas_test','mask_sha256':sha,
            'chunks':[{'realm':'articuno','cx':-101,'cz':121,
                       'columns':cols if cols is not None else [[0,0,50,51,'stone'],[1,0,50,50,'stone']]}]}

class SparseTest(unittest.TestCase):
    def test_irregular_metrics_negative_coordinates_and_bit_zero(self):
        m=sw.parse_masks(case())
        self.assertEqual(sw.metrics(m['articuno'])['block_bounds'],[-1616,1936,-1615,1938])
        self.assertEqual(sw.metrics(m['articuno'])['unfilled_columns_in_bounds'],3)
        self.assertEqual(sw.metrics(m['moltres'])['block_bounds'],[2207,-2001,2207,-2001])
        _,data=sw.parse_job(job('ok'),'ok',m)
        self.assertEqual(len(data[0].cells),3)
        f=sw.compile_files('atlas_test',data)
        v=f['data/origins_compose/function/sparse/atlas_test/place/0/chunk/0.mcfunction']
        self.assertIn('fill -1616 50 1936 -1615 50 1936 minecraft:stone',v)
        self.assertNotIn('-1614',v)

    def test_fail_closed_masks_and_jobs(self):
        bad=case()
        bad['realms']['zapdos']['chunks'][0]['rows'][0]='0006'
        with self.assertRaisesRegex(ValueError,'overlap'):sw.parse_masks(bad)
        masks=sw.parse_masks(case())
        for ops in ([[2,0,50,50,'stone']],[[0,0,50,319,'stone']],[[0,0,50,50,'water']],
                    [[0,0,50,50,'sand']],[[0,0,50,50,'air']],[[0,0,50,50,'stone'],[0,0,50,51,'tuff']]):
            with self.subTest(ops=ops),self.assertRaises(ValueError):sw.parse_job(job('ok',ops),'ok',masks)
        with self.assertRaises(ValueError):sw.parse_job(job('wrong'),'ok',masks)
        with self.assertRaises(ValueError):sw.parse_job({**job('ok'),'private_test':False},'ok',masks)
        with self.assertRaises(ValueError):sw.strict(b'{"a":1,"a":2}')

    def test_all_existing_core_exclusions(self):
        for cx,cz in ((0,0),(19,49),(-64,48),(-45,95),(64,48),(72,88)):
            d=case();d['realms']['articuno']['chunks']=[part(cx,cz,[3]+[0]*15)]
            j=job('ok');j['chunks'][0].update(cx=cx,cz=cz)
            with self.assertRaisesRegex(ValueError,'excluded authored core'):
                sw.parse_job(j,'ok',sw.parse_masks(d))

    def test_all_preflight_before_placement_and_windows_not_bounding_box(self):
        chunks=tuple(sw.Chunk('articuno',-1000+i*20,910,{(0,50,0):'minecraft:stone'}) for i in range(18))
        files=sw.compile_files('atlas_test',chunks)
        def txt(path):return files['data/origins_compose/function/sparse/atlas_test/'+path+'.mcfunction']
        first=txt('preflight/0/open')
        self.assertEqual(first.count('run forceload add '),16)
        self.assertEqual(txt('preflight/1/open').count('run forceload add '),2)
        self.assertNotIn('/place/',txt('preflight/0/chunk/15'))
        self.assertIn('/place/0/open',txt('preflight/1/chunk/1'))
        self.assertIn('unless block -16000 319 14560 minecraft:air',txt('preflight/0/chunk/0'))
        self.assertNotIn('setblock',''.join(x for k,x in files.items() if 'preflight' in k))
        self.assertNotIn('install',txt('load'))
        self.assertIn('#lock owzm_stage 1',txt('install'))
        self.assertIn('#lock owzm_stage 0',txt('done'))
        self.assertNotIn('owz_realm',''.join(files.values()))
        for v in files.values():
            for dep in re.findall(r'\bfunction origins_compose:sparse/atlas_test/([a-z0-9_/]+)',v):txt(dep)

    def test_metrics_only_ratio_and_deterministic_archive(self):
        with tempfile.TemporaryDirectory() as folder:
            directory=Path(folder)
            mask=directory/'mask.json';mask.write_text(json.dumps(case()))
            plan=directory/'plan.json';plan.write_text(json.dumps(job(hashlib.sha256(mask.read_bytes()).hexdigest())))
            self.assertEqual(sw.run(mask)['realm_area_spread_columns'],2)
            with self.assertRaisesRegex(ValueError,'balance ratio'):sw.run(mask,minimum_ratio=.95)
            paths=[directory/'a',directory/'b']
            for p in paths:sw.run(mask,plan,p)
            a,b=(p/'ORIGINS-Sparse-Terrain-Job.zip' for p in paths)
            self.assertEqual(a.read_bytes(),b.read_bytes())
            with ZipFile(a) as z:self.assertNotIn('data/minecraft/tags/function/tick.json',z.namelist())

if __name__=='__main__':unittest.main()
