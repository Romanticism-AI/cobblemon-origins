import json,os,unittest
from pathlib import Path
from check_stage33_guardian_witnesses import *
EXPECTED={
 'guardian_multi_arenas-full-v3-physical-commercial-stage33.json':'cd2d52ad92b1693426a4cf3f20204461dd5ab0f7e0d75ae4cde488f96b7ab12d',
 'reedglass-optional-pair-31db-stage33.json':'bf9b66ed3b5122c2945f2461b8383ab8bec8a286db79e36c9864eaaafcbb868b',
 'reedglass-canonical-solo-31db-stage33.json':'de02eab6d7ef39d49552aac3a0bfcef01fe82feaffbb6a40be8721f6580f1016',
 'level36-stock-solo-fallback-31db-stage33.json':'db3a992fc9eb2036a45e9414816ff66fde8cfda6f21e1c55b97b0bd18e0544c3',
 'stage33-guardian-witness-comparison.json':'4dd444a27d7f2fca1c92cfccc7abf8cb3c800fdb91a87b7ce90a9f52b5543cea'}
class Stage33(unittest.TestCase):
    def test_independent_retained_files(self):
        root=Path(__file__).parent
        for file,pin in EXPECTED.items():
            raw=(root/file).read_bytes();self.assertEqual(sha(raw),pin);p=json.loads(raw)
            self.assertFalse(p['approval']);self.assertFalse(p['activation']);self.assertFalse(p['operatorAuthority']);self.assertFalse(p['nativeInstalled'])
            self.assertEqual(p['mapGeometrySha256'],GEOMETRY);self.assertEqual(p['stageArchiveSha256'],STAGE);self.assertEqual(p['stagePacksetSha256'],PACKSET)
        c=json.loads((root/'stage33-guardian-witness-comparison.json').read_bytes())
        self.assertEqual(sum(r['preserved'] for r in c['rows']),3454);self.assertEqual(len(c['stageRegions']),55);self.assertEqual(len(c['stagePacks']),33)
        self.assertEqual(len(c['changedRegions']),14);self.assertEqual(c['stageRegionInventorySha256'],'62dbbc5d255c1c189db0247253c1babda0eed9568a5aaa3c8cc91222dfc8c0d9')
    @unittest.skipUnless(os.getenv('ORIGINS_STAGE33_GUARDIAN') and os.getenv('ORIGINS_SYMMETRIC_FULL_31DB'),'exact independent 31db/Stage33 archives not supplied')
    def test_actual_raw_archives(self):
        prior=Path(os.environ['ORIGINS_SYMMETRIC_FULL_31DB']);stage=Path(os.environ['ORIGINS_STAGE33_GUARDIAN']);c,out=separate(prior,stage)
        out['stage33-guardian-witness-comparison.json']=c
        self.assertEqual({k:sha(canonical(v)) for k,v in out.items()},EXPECTED)
        with self.assertRaises(ValueError):compare(prior,prior)
        with self.assertRaises(ValueError):compare(stage,stage)
if __name__=='__main__':unittest.main()
