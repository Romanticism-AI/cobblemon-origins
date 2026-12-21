import os,unittest
from pathlib import Path
import compose_v3_cinder_nook_review as m
from stormfern_usable_repair_reserve import read

class V3Bundle(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        names=('EXPANDED','CANONICAL','GEOMETRY','REVIEW','DIRECT','UNPLANTED','DELTA','ROUTES','PARSER')
        if not all(os.getenv('ORIGINS_V3_COOK_BUNDLE_'+n) for n in names):raise unittest.SkipTest('nine exact artifacts required')
        cls.args=tuple(Path(os.environ['ORIGINS_V3_COOK_BUNDLE_'+n]).read_bytes() for n in names)
        cls.result,cls.proof=m.build(*cls.args)

    def test_compact_package_is_review_only_and_deterministic(self):
        digest=m.current.c.sha(self.result);self.assertEqual(digest,'f9dcd73f42acf9dd68f4bfa36db8c46b4168bd74305ab66204511aa1218823b4')
        self.assertEqual(m.build(*self.args)[0],self.result);d=read(self.result,digest)
        self.assertEqual(d['GEOMETRY_REVIEW/ORIGINS-V3-Cinder-Nook-Geometry-OFF.zip'],self.args[2]);self.assertEqual(d['OPTIONAL_REVIEW/ORIGINS-Regional-Cinder-Nook-29-OFF.zip'],self.args[3])
        self.assertFalse(any('/datapacks/' in k or k.endswith('level.dat') for k in d));self.assertEqual(len(self.proof['source18CanonicalPacks']),18);self.assertEqual(len(self.proof['optional29Packs']),29)
        self.assertFalse(self.proof['optionalPackMountAuthorized']);self.assertFalse(self.proof['runtimeActivated']);self.assertFalse(self.proof['visualApproval'])

    def test_no_mismatched_component(self):
        for i in range(9):
            args=list(self.args);args[i]+=b'\0'
            with self.subTest(i=i),self.assertRaises(ValueError):m.build(*args)

if __name__=='__main__':unittest.main()
