from hashlib import sha256
from pathlib import Path
from tempfile import TemporaryDirectory
import os
from unittest import TestCase

from canonical_drills import build,verify
from private_talent_triad import additions,merge,export,warrior,hunter,mage,ROOT,IDENTITIES


class TalentTriadQA(TestCase):
    def test_shared_edit_does_not_accept_old_rule_replacement(self):
        self.assertEqual(dict(additions('g\nh\n','g\nprivate\nh\n')),{1:['private']})
        for bad in ('h\ng\n','target shift\nh\n','g\n'):
            with self.assertRaisesRegex(ValueError,'canonical rule'):
                additions('g\nh\n',bad)

    def test_exact_private_merge_preserves_target_role_and_canonical_gates(self):
        old=os.environ.get('ORIGINS_HUNTS')
        if not old:self.skipTest('requires exact baked Frostpine proof and source')
        proof,job=[Path(old)/('Frostpine-Hollow-'+s+'.json') for s in ('Proof','Sparse-Job')]
        base=build(verify(proof,job),sha256(proof.read_bytes()).hexdigest())
        specialists={'Warrior':warrior(proof,job),'Hunter':hunter(proof,job),'Mage':mage(proof,job)}
        merged=merge(base,specialists)
        for role,(path,section,gate,choice) in IDENTITIES.items():
            self.assertEqual(merged[ROOT+path+'.mcfunction'],specialists[role][ROOT+path+'.mcfunction'])
            self.assertIn(f'scoreboard players set #armed {gate} 0',merged[ROOT+'load.mcfunction'])
            self.assertIn(f'scoreboard players set #armed {gate} 0',merged[ROOT+'operator/disarm.mcfunction'])
            self.assertIn('function origins_canonical_talents:eligible',merged[ROOT+section+'/eligible.mcfunction'])
        impact=merged[ROOT+'impact.mcfunction']
        five=[line for line in impact.splitlines() if 'owad_power matches 5' in line]
        self.assertEqual(len(five),2)
        self.assertTrue(any('owhat_pick matches 1 if score @s owzp_class matches 3' in rule for rule in five))
        self.assertTrue(any('owmft_pick matches 2 if score @s owzp_class matches 4' in rule for rule in five))
        self.assertTrue(all('minecraft:husk,tag=owad.frostpine_dummy' in ln for ln in five))
        self.assertEqual(merged[ROOT+'trace.mcfunction'],base[ROOT+'trace.mcfunction'])
        mutated={k:v.copy() for k,v in specialists.items()}
        mutated['Mage'][ROOT+'role/3.mcfunction']+='return 1\n'
        with self.assertRaisesRegex(ValueError,'another class'):
            merge(base,mutated)
        with TemporaryDirectory() as d:
            names=[Path(d)/(k+'.zip') for k in ('test','repeat')]
            for name in names:export(name,proof,job)
            self.assertEqual(names[0].read_bytes(),names[1].read_bytes())
