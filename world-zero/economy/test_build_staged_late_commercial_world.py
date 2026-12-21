"""Independent staged metadata and source refusal, no server startup."""
from pathlib import Path
from zipfile import ZipFile
from unittest import TestCase,main
import os,json
import build_staged_late_commercial_world as b

class Contract(TestCase):
    def test_witness_scope_no_alias(self):
        self.assertNotEqual(b.GEO,b.PARENT_GEO)
        self.assertEqual(len(b.CHANGED),5)
        self.assertNotEqual(b.QUAL,b.COMMERCIAL)
        with self.assertRaises(ValueError):b.metadata(b'not a level.dat',[])
    def test_exact_earlier_stage_if_supplied(self):
        p=os.environ.get('ORIGINS_LATE_PARENT')
        if not p:self.skipTest('exact earlier staged artifact not supplied')
        with ZipFile(p) as z:
            raw=z.read(b.PARENT_WORLD+'level.dat')
            names=sorted((*b.prior.ORDERED_PACKS,b.QUAL_NAME,b.COMMERCIAL_NAME))
            level,spawn=b.metadata(raw,names)
            _,before=b.prior.parse_level(raw);_,after=b.prior.parse_level(level)
            self.assertEqual(after['DataPacks'],{'Enabled':['vanilla'],'Disabled':['file/'+k for k in names]})
            self.assertEqual(after,{**before,'DataPacks':after['DataPacks'],'LevelName':b.TITLE})
            with self.assertRaises(ValueError):b.metadata(raw,names[:-1])
            with self.assertRaises(ValueError):b.metadata(raw,list(reversed(names)))
            with self.assertRaises(ValueError):b.metadata(level,names)
    def test_repeat_exact_staged_if_supplied(self):
        p=os.environ.get('ORIGINS_LATE_STAGE');q=os.environ.get('ORIGINS_LATE_STAGE_REPEAT')
        if not p or not q:self.skipTest('exact rebuilt artifacts not supplied')
        self.assertEqual(Path(p).read_bytes(),Path(q).read_bytes())
        with ZipFile(p) as z:
            proof=json.loads(z.read('STAGED-Review-Proof.json'))
            self.assertEqual((len(proof['regions']),len(proof['packs']),len(proof['orderedDisabled'])),(55,31,31))
            self.assertTrue(proof['earlier29PackBytesExact'])
            self.assertFalse(proof['serverStarted'])
            self.assertFalse(proof['mountAuthorized'])

if __name__=='__main__':main()
