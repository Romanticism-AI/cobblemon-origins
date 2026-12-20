from pathlib import Path
from unittest import TestCase,main
from zipfile import ZipFile
import json
import os
from windfold_stilltarn import (BOX,LEVEL,PARENT,containment,geometry,load,sha,wet_chunk)
from offline_anvil import chunk_nbt
from fulgar_backwater_wet import read_wet,WATER

class TarnTest(TestCase):
    def test_raises_if_any_horizontal_or_bottom_fluid_face_empty(self):
        p={(0,80,0):'water'}
        d=dict.fromkeys(((-1,80,0),(1,80,0),(0,80,-1),(0,80,1),(0,79,0)),'minecraft:tuff')
        self.assertEqual(len(containment(d,p)),5)
        for q in d:
            with self.subTest(q=q),self.assertRaises(ValueError):containment({k:v for k,v in d.items() if k!=q},p)

    def test_exact_water_palette_no_tick_and_retained_dry_solids(self):
        a={(5,72,6):'minecraft:tuff',(4,75,4):'minecraft:spruce_leaves'}
        dry=chunk_nbt(153,-69,a,persistent_spruce=True,wetland_plants=True)
        raw=wet_chunk(dry,153,-69,{(5,73,6)})
        native,read=read_wet(raw,153,-69)
        self.assertEqual(read,a|{(5,73,6):WATER})
        self.assertEqual(native['fluid_ticks'],[])
        with self.assertRaises(ValueError):wet_chunk(dry,153,-69,{(5,72,6)})

    def test_exact_upland_tarn_shape_and_approach(self):
        p=os.environ.get('WINDFOLD_STILLTARN_PARENT')
        if not p:self.skipTest('Supply the exact Stormfern parent')
        self.assertEqual(sha(Path(p).read_bytes()),PARENT)
        with ZipFile(p) as z:
            r=json.loads(z.read('geometry-receipt.json'));route=r['composition']['windfoldGrove']['centerLineFeet']
            _,v=load((z,),BOX);d,w,proof=geometry(v[z],route[195])
        self.assertEqual((proof['footprintColumns'],proof['dryApproachSteps'],len(w)),(509,169,1550))
        self.assertEqual(max(y for x,y,z in w),LEVEL)
        self.assertTrue(d.keys().isdisjoint(w))

if __name__=='__main__':main()
