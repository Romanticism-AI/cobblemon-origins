from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase
from zipfile import ZipFile
import json
import os

from compose_private_twelve_fields import PACKS,TEN,compose


class TwelveFields(TestCase):
    def setUp(self):
        keys=('ORIGINS_TEN_TERRAIN','ORIGINS_FIREDRAIN_TERRAIN','ORIGINS_WINNOW_TERRAIN')
        if not all(os.getenv(k) for k in keys):
            self.skipTest('exact retained terrain inputs required')
        self.ten,self.fire,self.winnow=[Path(os.environ[k]) for k in keys]

    def test_exclusive_replacement_and_stable_native_counts(self):
        with TemporaryDirectory() as name:
            d=Path(name)
            outputs=[d/'first.zip',d/'second.zip']
            for o in outputs:
                p=compose(self.ten,[self.fire,self.winnow],o)
                self.assertEqual((p['base'],p['unchangedRegions'],p['savedColumns'],p['dryBlocks'],p['chunks']),
                                 (TEN,40,835406,5786765,5109))
                self.assertFalse(p['runtimeActivated'] or p['combinedNativeGameplayVerified'])
                self.assertEqual(p['archive'],'83bac63c1ef83307fc5d6268bb92b8e5b118d04ddede1c541717db3fc8cbe856')
            self.assertEqual(outputs[0].read_bytes(),outputs[1].read_bytes())
            with ZipFile(self.ten) as a, ZipFile(outputs[0]) as b:
                r1=json.loads(a.read('geometry-receipt.json'))['regions']
                r2=json.loads(b.read('geometry-receipt.json'))['regions']
                self.assertEqual({k for k in r1 if r1[k]!=r2[k]},{p[1] for p in PACKS})
                self.assertEqual(len(r2),42)

    def test_refuse_swapped_and_partial_lineage_before_any_output(self):
        with TemporaryDirectory() as name:
            out=Path(name)/'unexpected.zip'
            for candidates in ([self.winnow,self.fire],[self.fire],[self.fire,self.fire]):
                with self.assertRaises(ValueError):compose(self.ten,candidates,out)
                self.assertFalse(out.exists())
