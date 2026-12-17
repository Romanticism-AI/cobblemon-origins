"""Compiler tests only; native hits and timer differentials need the private fixture."""
import json
import os
from pathlib import Path
import tempfile
import unittest

from canonical_drills import build, verify
from hashlib import sha256
from hunter_aim_talent_trial import ROOT,candidate,export

class AimTalent(unittest.TestCase):
    def setUp(self):
        folder=Path(os.environ['ORIGINS_HUNTS'])
        self.proof=folder/'Frostpine-Hollow-Proof.json'
        self.job=folder/'Frostpine-Hollow-Sparse-Job.json'
        self.changed=candidate(self.proof,self.job)
        self.base=build(verify(self.proof,self.job),sha256(self.proof.read_bytes()).hexdigest())

    def fn(self,key):return self.changed[ROOT+key+'.mcfunction']

    def test_exclusive_numerical_tradeoff_only_on_scoped_resolution(self):
        role=self.fn('role/3')
        for anchor in ('owad_cool 180','owhat_pick matches 1 run scoreboard players set @s owad_power 5',
                       'owhat_pick matches 2 if score @s owad_hit matches 1 run scoreboard players set @s owad_cool 150',
                       'scoreboard players set @s owhat_pick 0'):
            self.assertIn(anchor,role)
        hit=self.fn('impact')
        extra=[row for row in hit.splitlines() if 'owad_power matches 5' in row]
        self.assertEqual(len(extra),1)
        self.assertIn('owzp_class matches 3',extra[0])
        self.assertIn('owhat_pick matches 1',extra[0])
        self.assertIn('minecraft:husk,tag=owad.frostpine_dummy',extra[0])
        self.assertLess(hit.index('owad_minimum matches 1..'),hit.index(extra[0]))

    def test_new_gate_defaults_off_and_never_credits_character(self):
        self.assertIn('#armed owhat_gate 0',self.fn('load'))
        self.assertIn('#armed owhat_gate 0',self.fn('operator/disarm'))
        for rule in ('origins_canonical_talents:eligible','owzp_class matches 3','owzp_lv matches 2..10',
                     '#baked owad_gate matches 1','origins_canonical_drills:session'):
            self.assertIn(rule,self.fn('hunter_talent/eligible'))
        for p in ('trace','cast','role/1','role/2','role/4','role/5','role/6'):
            self.assertEqual(self.fn(p),self.base[ROOT+p+'.mcfunction'])
        changes={name for name,v in self.base.items() if self.changed[name]!=v}
        self.assertEqual(changes,{ROOT+q+'.mcfunction' for q in ('load','operator/disarm','role/3','impact')})
        meta=json.loads(self.changed['origins-hunter-aim-talent-trial.json'])
        self.assertFalse(meta['default_armed'] or meta['native_tests_complete'])

    def test_deterministic_and_exact_source_required(self):
        with tempfile.TemporaryDirectory() as folder:
            root=Path(folder)
            for p in ('a','b'):export(root/p,self.proof,self.job)
            self.assertEqual((root/'a').read_bytes(),(root/'b').read_bytes())
            modified=root/'modified.json'
            modified.write_bytes(self.job.read_bytes()+b' ')
            with self.assertRaisesRegex(ValueError,'unexpected canonical'):
                candidate(self.proof,modified)
