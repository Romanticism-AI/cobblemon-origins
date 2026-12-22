import os,sys,tempfile,unittest
from pathlib import Path
from unittest.mock import patch
from verify_stage33_return_geometry import *
from stage33_return_routes import valid_marks

class NineReturnGeometry(unittest.TestCase):
    def test_catalog_and_material_refusals(self):
        self.assertEqual(CATALOG_SHA,'b756aa39e423e4eaa695a7debaaa9dbe7f6fee4ca7159d83651e25cbec413105')
        self.assertEqual(digest(Path(__file__).with_name('stage33-native-return-geometry.json').read_bytes()),GEOMETRY_PROOF_SHA)
        self.assertEqual(len(ROUTES),9)
        self.assertEqual(sum(len(x[1]) for x in ROUTES.values()),30)
        for site in ('moraine','cinderline','iceglass','blackglass'):
            _,pads=ROUTES[site]
            blocks={(x,y-1,z):m for x,y,z,m in pads}
            path=inspect(site,blocks)
            self.assertEqual(len(path),2)
            last=pads[-1][:3]
            with self.assertRaisesRegex(ValueError,'changed exact return pad'):
                inspect(site,blocks|{last:'basalt'})
            with self.assertRaisesRegex(ValueError,'changed exact return pad'):
                inspect(site,{**blocks,(last[0],last[1]-1,last[2]):'wrong'})
    def test_continuity_lower_bound(self):
        self.assertTrue(valid_marks('moraine',[2**32,2**32+1],2**32,2**32+1))
        self.assertFalse(valid_marks('moraine',[1,1],1,1))
        self.assertFalse(valid_marks('reedglass',[1,2],1,2))
        self.assertTrue(valid_marks('reedglass',[1,15],1,15))
        self.assertFalse(valid_marks('reedglass',[1,15],2,15))
        self.assertFalse(valid_marks('reedglass',[1,15],1,16))
        self.assertFalse(valid_marks('whiteout',[1,2],1,2))
        self.assertFalse(valid_marks('moraine',[True,2],0,2))
    @unittest.skipUnless(all(os.getenv(k) for k in ('ORIGINS_STAGE33_RETURN_GEOMETRY','ORIGINS_STAGE33_ASHEN_PROOF','ORIGINS_STAGE33_ASHEN_JOB')),'exact native geometry/authoring inputs not staged')
    def test_exact_native_geometry(self):
        result=verify(Path(os.environ['ORIGINS_STAGE33_RETURN_GEOMETRY']),ashen_proof=Path(os.environ['ORIGINS_STAGE33_ASHEN_PROOF']),ashen_job=Path(os.environ['ORIGINS_STAGE33_ASHEN_JOB']))
        self.assertEqual(sum(r['checkedNativeCells'] for r in result['rows']),90)
        self.assertEqual({r['site']:r['reciprocalDryEdges'] for r in result['rows']},EDGES)
        self.assertFalse(result['activation'])
        self.assertEqual((json.dumps(result,sort_keys=True,separators=(',',':')).encode()+b'\n'),Path(__file__).with_name('stage33-native-return-geometry.json').read_bytes())
if __name__=='__main__':unittest.main()
