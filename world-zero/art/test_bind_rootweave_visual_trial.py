from pathlib import Path
from tempfile import TemporaryDirectory
from zipfile import ZipFile
import json,os,unittest

from bind_canonical_workshop_art import carrier,model,select,tex
from bind_rootweave_visual_trial import build,CMD,REF,FALLBACK

EVIDENCE=Path(__file__).resolve().parents[1]/'qa/gameplay/evidence/Stormlee-TierII-V2-Public.json'

class RootweaveVisual(unittest.TestCase):
    def test_refuse_bad_source_without_creating_pack(self):
        with TemporaryDirectory() as p:
            root=Path(p)
            fake=root/'fake.zip';fake.write_bytes(b'wrong input')
            with self.assertRaisesRegex(ValueError,'previous tested'):
                build(fake,EVIDENCE,root/'does-not-exist')
            self.assertFalse((root/'does-not-exist').exists())

    @unittest.skipUnless(os.environ.get('ORIGINS_ART_ROOTWEAVE_BASE'),'exact unmounted reviewed pack not supplied')
    def test_one_selector_no_issuance_old_shears_preserved(self):
        with TemporaryDirectory() as p:
            root=Path(p);old=Path(os.environ['ORIGINS_ART_ROOTWEAVE_BASE'])
            evidence=build(old,EVIDENCE,root/'new')
            self.assertEqual(evidence,build(old,EVIDENCE,root/'repeat'))
            self.assertFalse(evidence['mounted'] or evidence['runtimeBehaviorEnabled'])
            name='ORIGINS-Rootweave-Optional-Workshop-1.21.1.zip'
            self.assertEqual((root/'new'/name).read_bytes(),(root/'repeat'/name).read_bytes())
            with ZipFile(old) as before,ZipFile(root/'new'/name) as after:
                self.assertEqual(set(after.namelist())-set(before.namelist()),{model(REF),tex(REF)})
                self.assertEqual({n for n in before.namelist() if before.read(n)!=after.read(n)},{carrier('shears')})
                art=json.loads(after.read(carrier('shears')))
                self.assertEqual([select(art,n) for n in (0,423230,CMD-1,CMD,CMD+1)],
                               [None,'origins_regional:item/stormkeeper_shears',FALLBACK,REF,FALLBACK])

if __name__=='__main__':
    unittest.main()
