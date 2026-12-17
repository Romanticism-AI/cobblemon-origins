"""Strict exact-payload and isolated dry/scouting geometry tests."""
from hashlib import sha256
from pathlib import Path
from tempfile import TemporaryDirectory
import json
import sys
import unittest
from zipfile import ZipFile

import galespine_lee_spall as spall

class LeeSpall(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.candidate,cls.audit=spall.plan(*INPUTS)
        with ZipFile(INPUTS[2]) as z:
            cls.baseline=z.read('ORIGINS-Private-Rehearsal/'+spall.REGION_NAME)

    def test_native_delta_strictly_additive_and_single_chunk(self):
        left,right=map(spall.records,(self.baseline,self.candidate))
        self.assertEqual(left.keys(),right.keys())
        index=spall.chunk_key(*spall.TARGET_CHUNK)
        self.assertEqual([i for i,v in left.items() if right[i]!=v],[index])
        self.assertEqual(self.baseline[4096:8192],self.candidate[4096:8192])
        source=spall.parse_chunk(spall.payload(left[index]),*spall.TARGET_CHUNK)
        new=spall.parse_chunk(spall.payload(right[index]),*spall.TARGET_CHUNK,extra_dry={spall.MOSS})
        self.assertTrue(all(new.get(q)==m for q,m in source.items()))
        self.assertEqual(len(new)-len(source),42)
        self.assertEqual(sum(m=='minecraft:moss_block' for m in new.values()),4)
        self.assertEqual(self.audit['literal_untouched_chunk_packets'],203)
        with self.assertRaisesRegex(ValueError,'Invalid dry palette'):
            spall.parse_chunk(spall.payload(right[index]),*spall.TARGET_CHUNK)
        with self.assertRaisesRegex(ValueError,'Unreviewed opt-in'):
            spall.parse_chunk(spall.payload(right[index]),*spall.TARGET_CHUNK,extra_dry={'oak_leaves'})

    def test_locally_grounded_ecotone_and_no_signed_lane_write(self):
        cells=[q[:3] for q in self.audit['added_blocks']]
        self.assertTrue(all(-640<=z<=-635 for _,_,z in cells))
        self.assertTrue(all(y<161 for _,y,_ in cells))
        self.assertTrue(all((x//16,z//16)==spall.TARGET_CHUNK for x,_,z in cells))
        self.assertEqual(self.audit['protected_habitat_count'],392)
        self.assertEqual(len({(q[0],q[2]) for q in cells}),25)
        self.assertFalse(self.audit['spawn_claim_or_reward'] or self.audit['default_world_modified'])
        self.assertEqual(self.audit['removed_or_replaced_original_blocks'],0)

    def test_original_scout_route_and_material_witnesses(self):
        route=self.audit['scout_route_exact']
        self.assertEqual(route[0],spall.ROAD)
        self.assertEqual(route[-1],spall.SCOUT)
        self.assertEqual(self.audit['scout_route_dry_steps_each_way'],23)
        hits=self.audit['visible_spall_from_scout']
        self.assertEqual(hits['calcite'],(2330,159,-637))
        self.assertEqual(hits[spall.MOSS],(2330,158,-636))
        self.assertEqual([v['block'] for v in self.audit['visible_candidate_ground']],[list(p) for p in spall.SEARCH])
        self.assertFalse(self.audit['runtime_client_verified'])

    def test_deterministic_candidate_and_pin_rejection(self):
        with TemporaryDirectory() as d:
            root=Path(d); a=root/'a.zip';b=root/'b.zip'
            spall.export(*INPUTS,a);spall.export(*INPUTS,b)
            self.assertEqual(sha256(a.read_bytes()).hexdigest(),sha256(b.read_bytes()).hexdigest())
            with ZipFile(a) as exported:
                self.assertEqual(set(exported.namelist()),{spall.REGION_NAME,'Galespine-Lee-Spall-Evidence.json'})
                audit=json.loads(exported.read('Galespine-Lee-Spall-Evidence.json'))
                self.assertEqual(sha256(exported.read(spall.REGION_NAME)).hexdigest(),audit['candidate_region_sha256'])
            altered=root/'wrong.json'
            altered.write_bytes(INPUTS[0].read_bytes()+b' ')
            with self.assertRaisesRegex(ValueError,'Unreviewed Galespine input'):
                spall.plan(altered,*INPUTS[1:])

if __name__=='__main__':
    INPUTS=tuple(map(Path,sys.argv[1:]))
    if len(INPUTS)!=3:
        raise SystemExit('usage: test_galespine_lee_spall.py JOB PROOF HOSTED_REHEARSAL')
    unittest.main(argv=sys.argv[:1],verbosity=2)
