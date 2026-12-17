import json
import os
from pathlib import Path
import re
from tempfile import TemporaryDirectory
import unittest
from zipfile import ZipFile

from audit_blackglass_alternate_lane import CANDIDATES, SUGGESTED_POOLS
from blackglass_copper_hosts import NODES
from canonical_blackglass import NS, build, write as write_legacy
from blackglass_alias_candidate import ALIAS_GATE, BASE_PROOF_SHA, SURVEY_SHA, HOSTED_SURVEY_SHA, proven, replacement, write


def record(spec):
    id_,host,stance,material=spec
    return dict(id=id_,host=host,standing_feet=stance,host_base=material,standing_floor=material)


class AliasCandidate(unittest.TestCase):
    def setUp(self):
        self.base=[record(n) for n in NODES]
        self.alt=[record(n) for n in CANDIDATES]
        self.legacy=build(self.base)
        self.commands=replacement(self.base,self.alt)

    def test_three_ledgers_and_existing_exact_commit(self):
        f=self.commands
        self.assertEqual({k for k in f if k.startswith('harvest/')},
                         {'harvest/'+n[0] for n in NODES})
        for action in ('harvest','release'):
            for k in [n[0] for n in NODES]:
                self.assertEqual(f[f'{action}/{k}'],self.legacy[f'{action}/{k}'])
        for alias,slot in SUGGESTED_POOLS.items():
            for objective in ('owner','lease','hits','last','delta','quality','due'):
                self.assertNotIn(f'#{alias} owxb_{objective}', '\n'.join(f.values()))
            hit=f['hit/'+alias]
            self.assertTrue(hit.startswith(f'execute unless {ALIAS_GATE} run return 0'))
            self.assertIn(f'function {NS}:ore/{alias}',hit)
            self.assertIn(f'function {NS}:harvest/{slot}',hit)
            for key in ('due','owner','hits','lease','quality'):
                self.assertIn(f'#{slot} owxb_{key}',hit)
            self.assertIn('owpa_gate',hit)
            node=f['node/'+alias]
            self.assertIn(f'function {NS}:hit/{alias}',node)
            self.assertIn('if items entity @s weapon.mainhand',node)
            self.assertIn('eligible/starter_slot_1',node)
            self.assertIn('owz_realm=3',node)
            self.assertIn(f'{NS}:ore/{alias}',f['tick'])
            self.assertIn(f'tag=owxb.{alias}',f['tick'])

    def test_display_is_post_commit_with_matching_shared_predicates(self):
        tick=self.commands['tick'].splitlines()
        last_resolve=max(i for i,x in enumerate(tick) if ':node/' in x)
        renders=[i for i,x in enumerate(tick) if ':display/' in x]
        self.assertEqual(len(renders),5)
        self.assertLess(last_resolve,min(renders))
        for alias,slot in SUGGESTED_POOLS.items():
            self.assertEqual(self.commands['display/'+alias],self.commands['display/'+slot])
            self.assertIn(f'#{slot} owxb_due matches 0',self.commands['display/'+slot])
            self.assertIn(f'#{slot} owxb_due matches 1..',self.commands['display/'+slot])
        for key,body in self.commands.items():
            if key.startswith('node/'):
                self.assertNotIn('run particle', body)

    def test_private_gates_and_non_resettable_cooldown(self):
        f=self.commands
        self.assertIn('set #armed owxb_alias 0',f['load'])
        self.assertNotIn('set #armed owxb_alias 1',f['load']+f['tick'])
        self.assertIn('execute if entity @a run return 0',f['operator/place_alias_hosts'])
        self.assertIn('unless score #armed owxb_gate matches 1',f['operator/arm_aliases'])
        self.assertNotIn('release/',f['operator/disarm_aliases'])
        self.assertNotIn('owxb_due',f['operator/disarm_aliases']+f['operator/arm_aliases'])
        for alias in SUGGESTED_POOLS:
            self.assertIn('minecraft:copper_ore keep',f['place/'+alias])
            self.assertIn(f'if function {NS}:ore/{alias}',f['tick'])

    def test_simultaneous_two_face_claim_single_commit_and_renewal(self):
        # Deterministic model of the exact generated command guards/order and
        # a synchronous successful inventory insertion. Not server/gameplay QA.
        for alias,slot in SUGGESTED_POOLS.items():
            f=self.commands
            hit=f['hit/'+alias]
            original=f['hit/'+slot]
            due=f'if score #{slot} owxb_due matches 1..'
            owner=f'unless score #{slot} owxb_owner = @s owrh_id'
            out=f'function {NS}:harvest/{slot}'
            for commands in (hit,original):
                self.assertLess(commands.index(due),commands.index(owner))
                self.assertLess(commands.index(owner),commands.index(out))
            commit=f['harvest/'+slot]
            cooldown=int(re.search(r'owxb_due (\d+)\n',commit)[1])
            wear=int(re.search(r'remove @s owrh_uses3 (\d+)\n',commit)[1])
            self.assertLess(commit.index('placed matches 1'),commit.index('remove @s owrh_uses3'))
            self.assertLess(commit.index('remove @s owrh_uses3'),commit.index('owxb_due ='))
            threshold=int(re.search(r'owxb_hits matches (\d+)',hit)[1])
            pool={'due':0,'owner':0,'strikes':0}
            uses={1:12,2:12}
            awards={1:0,2:0}
            def strike(face,player,now,space=True):
                self.assertIn(out,f['hit/'+face])
                if pool['due'] and now>=pool['due']:
                    pool['due']=0
                if pool['due'] or pool['owner'] not in (0,player):return
                if pool['strikes']==threshold:
                    if not space:return
                    awards[player]+=1
                    uses[player]-=wear
                    pool.update(due=now+cooldown,owner=0,strikes=0)
                    return
                pool.update(owner=player,strikes=pool['strikes']+1)
            strike(slot,1,10)
            strike(alias,2,10)
            self.assertEqual(pool['owner'],1)
            strike(slot,1,19)
            strike(alias,2,19)
            strike(slot,1,28,space=False)
            strike(alias,2,28)
            self.assertEqual((awards,uses),({1:0,2:0},{1:12,2:12}))
            strike(slot,1,30)
            strike(alias,2,30)
            strike(alias,2,29+cooldown)
            self.assertEqual((awards,uses),({1:1,2:0},{1:9,2:12}))
            strike(alias,2,30+cooldown)
            strike(slot,1,30+cooldown)
            self.assertEqual(pool['owner'],2)
            strike(alias,2,39+cooldown)
            strike(alias,2,48+cooldown)
            self.assertEqual((awards,uses),({1:1,2:1},{1:9,2:9}))

    @unittest.skipUnless(os.environ.get('ORIGINS_EVIDENCE_ROOT') and os.environ.get('ORIGINS_BLACKGLASS_ALIAS_SURVEY'),
                         'requires exact original and alternate Anvil survey')
    def test_exact_provenance_default_bytes_and_pack_metadata(self):
        root=Path(os.environ['ORIGINS_EVIDENCE_ROOT'])
        survey=Path(os.environ['ORIGINS_BLACKGLASS_ALIAS_SURVEY'])
        base,alt,survey_sha=proven(root,survey)
        with TemporaryDirectory() as tmp:
            out=Path(tmp)
            mutated=out/'bad.json'
            mutated.write_bytes(survey.read_bytes()+b' ')
            with self.assertRaisesRegex(ValueError,'survey differs'):proven(root,mutated)
            self.assertEqual(write_legacy(out/'legacy.zip',base),
                             '7ffdf71aa3db2bd0f6f849b23a0ee3ac8a9921b43a79f62a360b5330752ffe83')
            expected={SURVEY_SHA:'41cca0cfe10746a008a49f82f555a8e5d1afb56fdd288c58c57fe99ee6c26786',
                      HOSTED_SURVEY_SHA:'4ac79de3f20f603719782c9111dce39e4632059e96a4626e770268aab6a67e6b'}
            self.assertEqual(write(out/'candidate.zip',base,alt,survey_sha),expected[survey_sha])
            with ZipFile(out/'candidate.zip') as z:
                meta=json.loads(z.read('origins-blackglass-alias-candidate.json'))
                self.assertEqual((meta['physical_faces'],meta['productive_slots']),(5,3))
                self.assertEqual(meta['original_proof_sha256'],BASE_PROOF_SHA)
                self.assertEqual(meta['alternate_survey_sha256'],survey_sha)
                self.assertTrue(meta['replace_existing_pack_never_coinstall'])
                self.assertFalse(meta['server_tested'])


if __name__=='__main__':
    unittest.main()
