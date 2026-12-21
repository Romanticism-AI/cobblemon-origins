import json,os,tempfile,unittest
from pathlib import Path
from zipfile import ZipFile
from verify_31db_stage_packset_installation import STAGES,read,installed,sha
ROOT=Path(__file__).parent
DIGEST={'31':'37f1216218834065caac7540c9370413df6ddbf91f6acbd0a1d9d487591016f3',
        '32':'b339064d260ac8c82e20cc78676d0cd14c1e145114230ab2429959208abaa6d3'}
class StagePackset(unittest.TestCase):
    def test_exact_separate_preflight(self):
        records={}
        for stage,pin in DIGEST.items():
            raw=(ROOT/f'31db-stage{stage}-packset-preflight.json').read_bytes()
            self.assertEqual(pin,sha(raw));p=json.loads(raw);records[stage]=p
            self.assertEqual(STAGES[stage]['archive'],p['stageArchiveSha256'])
            self.assertEqual(STAGES[stage]['packset'],p['packsetSha256'])
            self.assertEqual(STAGES[stage]['count'],len(p['packs']))
            self.assertFalse(p['signed']);self.assertFalse(p['operatorAuthority']);self.assertFalse(p['activation'])
        a,b=records.values()
        self.assertEqual(a['regions'],b['regions']);self.assertEqual(a['regionInventorySha256'],b['regionInventorySha256'])
        self.assertNotEqual(a['packsetSha256'],b['packsetSha256']);self.assertNotEqual(a['levelDatSha256'],b['levelDatSha256'])
        self.assertTrue(all(a['packs'][k]==b['packs'][k] for k in a['packs']))
        self.assertEqual({'ORIGINS-Native-Workshop-Input-OFF.zip'},set(b['packs'])-set(a['packs']))
    def test_raw_installed_stage(self):
        paths={s:os.getenv('ORIGINS_LATE_STAGE'+s) for s in ('31','32')}
        if not all(paths.values()):self.skipTest('both exact explicit stage archives required')
        paths={s:Path(v) for s,v in paths.items()}
        for stage,p in paths.items():
            other='32' if stage=='31' else '31'
            self.assertEqual(json.loads((ROOT/f'31db-stage{stage}-packset-preflight.json').read_bytes()),read(stage,p))
            with self.assertRaises(ValueError):read(stage,paths[other])
            with tempfile.TemporaryDirectory() as tmp:
                root=Path(tmp).resolve();prefix=STAGES[stage]['prefix']
                with ZipFile(p) as z:
                    for n in z.namelist():
                        if n.startswith(prefix):
                            f=root/n[len(prefix):];f.parent.mkdir(parents=True,exist_ok=True);f.write_bytes(z.read(n))
                result=installed(stage,p,root)
                self.assertTrue(result['exactInstalledBytes']);self.assertFalse(result['signed'])
                extra=root/'datapacks/alien.zip';extra.write_bytes(b'not a pack')
                with self.assertRaises(ValueError):installed(stage,p,root)
                extra.unlink()
                level=root/'level.dat';saved=level.read_bytes()
                with ZipFile(paths[other]) as z:level.write_bytes(z.read(STAGES[other]['prefix']+'level.dat'))
                with self.assertRaises(ValueError):installed(stage,p,root)
                level.write_bytes(saved)
                first=next((root/'datapacks').iterdir());before=first.read_bytes();first.write_bytes(b'changed')
                with self.assertRaises(ValueError):installed(stage,p,root)
                first.write_bytes(before)
                self.assertTrue(installed(stage,p,root)['exactInstalledBytes'])
if __name__=='__main__':unittest.main()
