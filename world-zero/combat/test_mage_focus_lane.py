"""Exact source ray and packed habitat byte witnesses; no JVM or actor simulation."""
import hashlib
import os
from pathlib import Path
import sys
import unittest
from zipfile import ZipFile

from canonical_drills import AIR, FLOOR, LANE, trace, verify, witnesses
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'continental'))
from audit_frostpine_meltwater import HOSTED_REHEARSAL_SHA,decode_archive

ROOT=os.environ.get('ORIGINS_EXACT_HUNTS')
ZIP=os.environ.get('ORIGINS_EXACT_865E')
MEDIUM=(-1296,105,-457)
NEAR=(-1296,105,-453)
WALL=(-1296,105,-452)


@unittest.skipUnless(ROOT and ZIP,'requires exact reviewed dry Anvil and authored job')
class MageFocusLane(unittest.TestCase):
    def test_planned_range_boundary_on_exact_exported_lane(self):
        folder=Path(ROOT)
        blocks=verify(folder/'Frostpine-Hollow-Proof.json',folder/'Frostpine-Hollow-Sparse-Job.json')
        self.assertEqual([len(trace(blocks,start=MEDIUM,max_steps=n)) for n in (13,18,22)],[0,0,20])
        self.assertEqual(len(trace(blocks,start=NEAR,max_steps=13)),12)
        for p in (MEDIUM,NEAR):
            self.assertTrue(all(a<=n<=b for a,n,b in zip(LANE[:3],p,LANE[3:])))
            self.assertIn(blocks[p[0],p[1]-1,p[2]],FLOOR)
        self.assertIn(WALL,trace(blocks,start=MEDIUM,max_steps=22))
        self.assertNotIn(WALL,witnesses(blocks))
        self.assertFalse(trace(blocks|{WALL:'stone'},start=MEDIUM,max_steps=22))
        path=Path(ZIP)
        self.assertEqual(hashlib.sha256(path.read_bytes()).hexdigest(),HOSTED_REHEARSAL_SHA)
        with ZipFile(path) as z:
            read=decode_archive(z)
            check=[*trace(blocks,start=MEDIUM,max_steps=22),*trace(blocks,start=NEAR,max_steps=13)]
            for x,y,t in check:
                self.assertEqual(read((x,y,t)),'minecraft:'+blocks.get((x,y,t),'air'))
                self.assertIn(blocks.get((x,y,t),'air'),AIR)


if __name__=='__main__':unittest.main()
