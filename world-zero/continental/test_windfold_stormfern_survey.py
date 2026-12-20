from pathlib import Path
from zipfile import ZipFile
from unittest import TestCase,main
import json
import os
from windfold_stormfern_survey import (BOX,ECO,PARENT,design,load,sha,sight,walking)

class Workfaces(TestCase):
    def test_ray_accepts_cutout_plant_but_not_rock(self):
        stand=(0,1,0);target=(4,1,0)
        w={target:'minecraft:fern',(2,2,0):'minecraft:fern'}
        self.assertIsNotNone(sight(w,stand,target))
        w[2,2,0]='minecraft:tuff'
        self.assertIsNone(sight(w,stand,target))

    def test_ordinary_one_step_honors_takeoff_head_clearance(self):
        w={(0,0,0):'minecraft:stone',(1,1,0):'minecraft:stone'}
        self.assertEqual(walking(w,(0,1,0),(1,2,0)),[(0,1,0),(1,2,0)])
        w[0,3,0]='minecraft:stone'
        with self.assertRaises(ValueError):walking(w,(0,1,0),(1,2,0))

    def test_exact_moss_workfaces_are_three_spaced_low_impact_proposals(self):
        p,e=(os.environ.get(k) for k in ('WINDFOLD_TREAD','WINDFOLD_ECO'))
        if not p or not e:self.skipTest('Exact parent archives missing')
        self.assertEqual((sha(Path(p).read_bytes()),sha(Path(e).read_bytes())),(PARENT,ECO))
        with ZipFile(p) as parent,ZipFile(e) as eco:
            _,w=load((parent,eco),BOX)
            t=json.loads(parent.read('geometry-receipt.json'))['composition']['windfoldGrove']['centerLineFeet']
            added,caps,proof=design(w[parent],w[eco],t)
        self.assertEqual((len(added),len(caps),proof['totalDryCircuitSteps']),(185,15,240))
        self.assertEqual(proof['branchSteps'],[16,40,39,31])
        self.assertEqual(tuple(r['eyeTargetDistance'] for r in proof['sites']),(4.159,5.128,4.002))
        self.assertTrue(all(r['status']=='proposed_off' and not r['dropsIssued'] for r in proof['sites']))

if __name__=='__main__':main()
