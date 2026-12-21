"""Exact prior/new stage metadata and optional artifact; no activation."""
from pathlib import Path
from zipfile import ZipFile
from unittest import TestCase,main
import os,json
import build_staged_workshop_input_world as b

class Contract(TestCase):
    def test_exact_parent_metadata(self):
        p=os.getenv('ORIGINS_LATE_STAGE')
        if not p:self.skipTest('exact earlier staged 31 input required')
        with ZipFile(p) as z:
            proof=json.loads(z.read('STAGED-Review-Proof.json'));names=sorted(proof['packs'])
            raw=z.read(b.late.WORLD+'level.dat');new=sorted(names+[b.INPUT_NAME])
            level,spawn=b.metadata(raw,names,new)
            _,old=b.parse_level(raw);_,current=b.parse_level(level)
            self.assertEqual(current,{**old,'DataPacks':{'Enabled':['vanilla'],'Disabled':['file/'+k for k in new]},'LevelName':b.TITLE})
            self.assertRaises(ValueError,b.metadata,raw,names,new[:-1])
            self.assertRaises(ValueError,b.metadata,level,names,new)
    def test_repeat_exact_stage(self):
        a=os.getenv('ORIGINS_WORKSHOP_STAGE');b0=os.getenv('ORIGINS_WORKSHOP_STAGE_REPEAT')
        if not a or not b0:self.skipTest('exact repeated 32 stages required')
        self.assertEqual(Path(a).read_bytes(),Path(b0).read_bytes())
        with ZipFile(a) as z:
            p=json.loads(z.read('STAGED-Review-Proof.json'))
            self.assertEqual((len(p['regions']),len(p['packs']),p['craftRequestChoices'],p['fieldRequestChoices']),(55,32,15,9))
            self.assertTrue(p['prior31PackBytesExact']);self.assertFalse(p['newMutationAuthority'])
if __name__=='__main__':main()
