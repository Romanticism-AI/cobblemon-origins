"""Offline binary placement tests; no client, auth, server, or save interaction."""
import hashlib
import json
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch
from zipfile import ZipFile
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'platform'))
import offline_anvil as a
import sparse_world as s

def make_inputs(folder):
    p=Path(folder)
    mask=p/'mask.json'
    mask.write_text(json.dumps({'schema':s.MASK_SCHEMA,'chunk_size':16,'realms':{
        'articuno':{'chunks':[{'cx':-65,'cz':-33,'rows':['0003']+['0000']*15}]},
        'zapdos':{'chunks':[{'cx':112,'cz':-110,'rows':['0001']+['0000']*15}]},
        'moltres':{'chunks':[{'cx':177,'cz':177,'rows':['0001']+['0000']*15}]}}}))
    digest=hashlib.sha256(mask.read_bytes()).hexdigest()
    def job(name,columns):
        i=p/(name+'.json')
        i.write_text(json.dumps({'schema':s.JOB_SCHEMA,'private_test':True,'job_id':name,'mask_sha256':digest,
                     'chunks':[{'realm':'articuno','cx':-65,'cz':-33,'columns':columns}]}))
        return i
    return mask,job

class AnvilTest(unittest.TestCase):
    def test_padded_long_non_power_of_two_and_long_boundary(self):
        original=[(i*19)%32 for i in range(4096)]
        words=a.padded_words(original,5)
        self.assertEqual(len(words),342)
        self.assertEqual(a.decode_words(a.tag_array(words)[4:],5,len(original)),original)
        self.assertEqual(a.decode_words(a.tag_array(a.padded_words([384]*256,9))[4:],9,256),[384]*256)

    def test_nbt_section_axis_palette_and_whole_section_constant(self):
        mats=sorted(s.DRY)
        cells={(x,-64,z):'minecraft:stone' for x in range(16) for z in range(16)}
        cells.update({(3,16+i,9):'minecraft:'+m for i,m in enumerate(mats)})
        cells.update({(x,y,15-z):'minecraft:tuff' for x in range(16) for y in range(64,80) for z in range(16)})
        self.assertEqual(a.parse_chunk(a.chunk_nbt(-65,-33,cells),-65,-33),cells)
        with self.assertRaisesRegex(ValueError,'identity'):
            a.parse_chunk(a.chunk_nbt(-65,-33,cells),0,-33)

    def test_region_indexing_and_detect_corrupt_sectors(self):
        cells={(1,-1,2):'minecraft:basalt',(15,318,15):'minecraft:packed_ice'}
        raw,scope=a.make_region(-3,-2,[(-65,-33,cells)])
        pos=(-65%32)+32*(-33%32)
        self.assertEqual(int.from_bytes(raw[pos*4:pos*4+3],'big'),2)
        a.verify_region(raw,-3,-2,scope)
        broken=bytearray(raw);broken[8196]=1
        with self.assertRaisesRegex(ValueError,'codec'):a.verify_region(broken,-3,-2,scope)

    def test_publication_overlap_never_creates_visible_output(self):
        with tempfile.TemporaryDirectory() as t:
            mask,job=make_inputs(t);root=Path(t)
            p=job('one',[[0,0,-64,-63,'tuff']]);q=job('two',[[0,0,49,50,'basalt']])
            out=root/'new.zip'
            with self.assertRaisesRegex(ValueError,'overlaps previous'):
                a.export(mask,[p,q],out)
            self.assertFalse(out.exists())
            self.assertFalse(any(x.name.startswith('.anvil-stage-') for x in root.iterdir()))
            with self.assertRaisesRegex(ValueError,'Repeated'):
                a.export(mask,[p,p],out)

    def test_deterministic_archive_receipt_no_save_and_no_overwrite(self):
        with tempfile.TemporaryDirectory() as t:
            mask,job=make_inputs(t);r=Path(t)
            p=job('one',[[0,0,-64,-63,'tuff']]);q=job('two',[[1,0,65,65,'basalt']])
            targets=[r/'a.zip',r/'b.zip']
            for output in targets:
                report=a.export(mask,[p,q],output)
                self.assertEqual((report['dry_columns'],report['dry_blocks'],report['terrain_chunks']),(2,3,1))
                self.assertTrue(report['region_readback_verified'])
            self.assertEqual(targets[0].read_bytes(),targets[1].read_bytes())
            with ZipFile(targets[0]) as z:
                self.assertEqual(set(z.namelist()),{'region/r.-3.-2.mca','geometry-receipt.json','README.txt'})
                info=json.loads(z.read('geometry-receipt.json'))
                name='region/r.-3.-2.mca'
                self.assertEqual(info['regions'][name]['sha256'],hashlib.sha256(z.read(name)).hexdigest())
            before=targets[0].read_bytes()
            with self.assertRaises(ValueError):a.export(mask,[p],targets[0])
            self.assertEqual(before,targets[0].read_bytes())


    def test_neutral_exact_schema_bounds_and_cross_scope_ownership(self):
        with tempfile.TemporaryDirectory() as t:
            mask,job=make_inputs(t);r=Path(t)
            realm_sha=hashlib.sha256(mask.read_bytes()).hexdigest()
            neutral_mask=r/'neutral-mask.json';neutral_job=r/'neutral-job.json'
            region_poly=((-1200,-600),(-800,-600),(-800,-400),(-1200,-400))
            def pair(bit,column,y=63):
                neutral_mask.write_text(json.dumps({'schema':a.NEUTRAL_MASK,'jurisdiction':'central',
                              'pinned_realm_mask_sha256':realm_sha,'chunk_size':16,
                              'chunks':[{'cx':-65,'cz':-33,'rows':[f'{bit:04x}']+['0000']*15}]}))
                neutral_sha=hashlib.sha256(neutral_mask.read_bytes()).hexdigest()
                neutral_job.write_text(json.dumps({'schema':a.NEUTRAL_JOB,'jurisdiction':'central','private_test':True,
                             'pinned_realm_mask_sha256':realm_sha,'neutral_mask_sha256':neutral_sha,
                             'chunks':[{'cx':-65,'cz':-33,'columns':[[column,0,y,y,'stone']]}]}))
                return neutral_mask,neutral_job
            paths=[job('articuno_limb',[[0,0,63,64,'tuff']])]
            with patch.object(a,'CENTRAL_BOUNDARIES',{realm_sha:region_poly}):
                valid=pair(4,2)
                result=a.export(mask,paths,r/'merged.zip',[valid])
                self.assertEqual((result['neutral_jobs'],result['dry_columns'],result['dry_blocks']),(1,2,3))
                with self.assertRaisesRegex(ValueError,'Duplicated|Repeated|overlap'):
                    a.export(mask,paths,r/'repeat.zip',[valid,valid])
                with self.assertRaisesRegex(ValueError,'realm-owned'):
                    a.export(mask,paths,r/'overlap.zip',[pair(1,0)])
                with self.assertRaisesRegex(ValueError,'exactly equal'):
                    a.export(mask,paths,r/'partial.zip',[pair(0xc,2)])
                with self.assertRaisesRegex(ValueError,'outside owned'):
                    a.export(mask,paths,r/'other.zip',[pair(4,3)])
                valid=pair(4,2)
                neutral_job.write_text(neutral_job.read_text().replace(realm_sha,'0'*64))
                with self.assertRaisesRegex(ValueError,'exact realm snapshot'):
                    a.export(mask,paths,r/'wrong-sha.zip',[valid])
            with patch.object(a,'CENTRAL_BOUNDARIES',{realm_sha:((0,0),(30,0),(30,30),(0,30))}):
                with self.assertRaisesRegex(ValueError,'outside the exact central'):
                    a.export(mask,paths,r/'outside.zip',[pair(4,2)])

    def test_directory_includes_only_exact_sparse_schema(self):
        with tempfile.TemporaryDirectory() as t:
            mask,job=make_inputs(t);root=Path(t)
            real=job('band',[[0,0,63,64,'tuff']])
            (root/'sample-proof.json').write_text(json.dumps({'schema':'some.other.schema'}))
            (root/'unchecked.zip').write_text('no archive is read')
            folder=root/'nested';folder.mkdir()
            (folder/'other.json').write_bytes(real.read_bytes())
            self.assertEqual(a.job_dirs([root,root]),[real])

if __name__=='__main__':unittest.main()
