from hashlib import sha256
import os
from pathlib import Path
import tempfile
import unittest

from leegrass_stormfern import BRANCH, HOST, STANCE, verify
from canonical_stormfern import bind, build, write


class SharedBank(unittest.TestCase):
    @unittest.skipUnless(os.environ.get('ORIGINS_AUDIT_WORKSPACE'),'set exact fixture root')
    def test_default_stability_and_shared_slot_not_fourth_pool(self):
        w=Path(os.environ['ORIGINS_AUDIT_WORKSPACE'])
        fixtures=w/'origins-stage33-fixtures'
        site,proof=verify(fixtures/'ten-fields/ORIGINS-Ten-Fields-Terrain.zip',
                          fixtures/'leegrass-try1/Leegrass-Common-Private.zip',
                          fixtures/'reviewed-six/ORIGINS-Private-Reviewed-Six-Rehearsal.zip')
        self.assertEqual(proof['dryEdgesFromStormlee'],236)
        self.assertEqual(proof['hostAndStanceMinimumProtectedMargins'],[6,6])
        self.assertEqual(proof['host'],HOST)
        self.assertEqual(proof['feet'],STANCE)
        self.assertEqual(len(proof['exactVoxels']),9)
        canonical=bind(w/'origins-canonical-approved-trial')
        base=build(*canonical)
        variant=build(*canonical,early=site)
        self.assertEqual(BRANCH[0],STANCE)
        self.assertEqual(set(base)-set(variant),set())
        self.assertNotIn('#early',''.join(base.values()))
        for key in ('shape/bank','shape/clay','shape/shelf','plant/overworld','service/apply',
                    'wear','finish/shelf','finish/clay','deliver/1','deliver/2','deliver/3'):
            self.assertEqual(variant[key],base[key],key)
        self.assertNotIn('#sf_leegrass',''.join(variant.values()))
        for key,origin in [('bank',1),('leegrass',2)]:
            self.assertIn(f'#sf_bank owxsf_origin matches {origin}',variant['finish/'+key])
            self.assertIn(f'#sf_bank owxsf_origin matches {origin}',variant['hit/'+key])
            self.assertIn('scoreboard players add #sf_bank owxsf_ready 500',variant['finish/'+key])
            self.assertNotIn('owxsf_ready 0',variant['release/'+key])
        self.assertIn('score #early owxsf_early matches 1',variant['hit/leegrass'])
        self.assertIn('set #early owxsf_early 0',variant['load'])
        self.assertIn('if score #sf_bank owxsf_origin matches 2',variant['operator/disarm_leegrass'])
        self.assertIn('if entity @a run return 0',variant['plant/leegrass'])
        self.assertIn('if block 778 72 419 minecraft:air run setblock 778 72 419 minecraft:dirt keep',variant['plant/leegrass'])
        self.assertNotIn('plant/leegrass',variant['tick']+variant['load'])
        self.assertEqual([f'function origins_canonical_stormfern:deliver/{n}' in variant['finish/leegrass']
                          for n in range(1,4)],[True,False,False])
        with tempfile.TemporaryDirectory() as t:
            target=Path(t)/'stock.zip'
            write(target,*canonical)
            self.assertEqual(sha256(target.read_bytes()).hexdigest(),
                             '544e058ca4ddcbe87607955d4eeb533695bd57440cb7912f5f1eaa45f681232b')


if __name__=='__main__':
    unittest.main()
