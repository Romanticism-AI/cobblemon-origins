import json,os,tempfile,unittest
from pathlib import Path
from continental_hunt import compile_inputs, read_habitat_proof, STAGE
from wildlife_bridge import NS

class ExactHunts(unittest.TestCase):
    def build(self, override=None):
        return compile_inputs(override or Path(os.environ['ORIGINS_CATALOG']),
                              Path(os.environ['ORIGINS_ROUTES']),Path(os.environ['ORIGINS_HUNTS']))
    def test_authored_habitats(self):
        report, trial = self.build()
        a,b,c=report['sites']
        self.assertEqual([(s['registry_family'],s['pokemon_id'],s['behavior']) for s in (a,b,c)],
            [('F028','cobblemon:swinub','defensive'),('F059','cobblemon:spearow','aggressive'),
             ('F078','cobblemon:numel','defensive')])
        self.assertTrue(all(s['candidate_feet'] for s in (a,b,c)))
        self.assertIs(report['live_verified'],False)
        all_commands='\n'.join(trial.values())
        self.assertNotIn('spearow',all_commands)
        self.assertNotIn('numel',all_commands)
        self.assertIn('cobblemon:swinub',all_commands)
    def test_trial_is_disabled_and_warning_only(self):
        report, trial = self.build()
        f=lambda n:trial[f'data/{NS}/function/{n}.mcfunction']
        for fname in ('tick','provoke','spawn','leash'):self.assertIn(STAGE,f(fname))
        self.assertEqual(report['articuno_trial_feet'],(-1295,105,-447))
        self.assertIn('at @s',f('tick_world'))
        self.assertIn('-1294.5 105 -446.5',f('tick_world'))
        self.assertIn('owz_realm=1,owz_entry_safe=..0',f('tick_world'))
        self.assertIn('scoreboard players set #private owzw_spawn 900',f('spawn'))
        self.assertIn('owzw_warn matches 40..',f('player'))
        self.assertIn('return 0',f('pressure'))
        self.assertIn('BattleId',f('leash'))
        self.assertIn('owzw_on 0',f('load'))
        all_commands='\n'.join(trial.values())
        for banned in ('owzw_on 1','damage @s ','forceload add','give @s ','effect give'):
            self.assertNotIn(banned,all_commands)
    def test_provenance_can_be_relocated_but_habitat_cannot(self):
        source=Path(os.environ['ORIGINS_HUNTS'])/'Frostpine-Hollow-Proof.json'
        proof=json.loads(source.read_bytes())
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/source.name
            proof['additional_guard_sha256']={'another/ci/workdir': 'audit-provenance'}
            p.write_text(json.dumps(proof))
            read_habitat_proof(p,'bed_candidates','articuno','not-a-hardcoded-file-hash')
            proof['bed_candidates'][0][0]+=1
            p.write_text(json.dumps(proof))
            with self.assertRaisesRegex(ValueError,'unreviewed input'):
                read_habitat_proof(p,'bed_candidates','articuno','not-a-hardcoded-file-hash')

    def test_unreviewed_catalog_fails_closed(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/'catalog.json';p.write_text('{}')
            with self.assertRaisesRegex(ValueError,'unreviewed input'):self.build(p)

if __name__=='__main__':unittest.main()
