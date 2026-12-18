"""Offline exact geometry and emitted command contract tests (not a game run)."""
from pathlib import Path
from tempfile import TemporaryDirectory
import json
import os
import re
import unittest
from zipfile import ZipFile

import outwash_maintenance_survey as survey

HOST=Path(os.environ['OUTWASH_SURVEY_HOST'])
FIELD=Path(os.environ['OUTWASH_SURVEY_FIELD'])


class Survey(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.pack=survey.compile_pack(HOST,FIELD)
        cls.data=json.loads(cls.pack['origins-outwash-survey-evidence.json'])

    def fn(self,key):
        return self.pack[f'data/{survey.NS}/function/{key}.mcfunction'].decode()

    def test_exact_geometry(self):
        self.assertEqual(self.data['nativeRegion'],survey.NATIVE)
        self.assertEqual(self.data['signedEdges'],[60,59,180,384])
        self.assertEqual(self.data['courtFeet'],[-896,104,673])
        self.assertEqual(self.data['witnesses']['weir']['firstHit'],[-866,90,759])
        self.assertEqual(self.data['witnesses']['rim']['firstHit'],[-806,111,757])
        self.assertTrue(all(n['lookAwayFails'] for n in self.data['witnesses'].values()))
        self.assertTrue(all(a>40 for a in self.data['reciprocalDryGeometrySteps'].values()))
        with TemporaryDirectory() as tmp:
            wrong=Path(tmp)/'wrong.zip'
            wrong.write_bytes(FIELD.read_bytes()+b'0')
            with self.assertRaises(ValueError):survey.compile_pack(HOST,wrong)

    def test_default_off_and_stale(self):
        load=self.fn('load'); off=self.fn('operator/disarm');tick=self.fn('tick')
        self.assertIn('operator/disarm',load)
        self.assertIn('set #armed oows_ctl 0',off)
        self.assertNotRegex(off+self.fn('operator/arm')+self.fn('cancel')+self.fn('stale'),
                            r'scoreboard players (?:set|reset) [^ ]+ oows_done')
        self.assertIn('unless score #armed oows_ctl matches 1',tick.splitlines()[0])
        self.assertIn('unless score #armed owca_gate matches 1 run return run',tick)
        self.assertIn('unless score #armed owpa_gate matches 1 run return run',tick)
        for needle in ('unless dimension minecraft:overworld','oows_lstamp = @s oows_leave',
                       'oows_dstamp = @s oows_death','remove @s oows_age 1',
                       'oows_age matches ..0'):
            self.assertIn(needle,self.fn('lease'))
        for name in ('begin','submit','read/weir','read/rim','cancel'):
            self.assertIn('if score @s oows_done matches 1',self.fn(name).splitlines()[0])

    def test_bearing_blocks_profile_and_budget(self):
        for name,view in self.data['witnesses'].items():
            w=self.fn('witness/'+name); ray=self.fn('ray/'+name)
            for t in ('gamemode=adventure','nbt={DeathTime:0s,OnGround:1b}',survey.PROFILE,
                      'distance=..0.38','anchored eyes positioned ^ ^ ^0.20 anchored feet'):
                self.assertIn(t,w)
            self.assertEqual(sum('minecraft:air' in l for l in w.splitlines()),3)
            target=' '.join(map(str,view['block']))
            self.assertIn(f'loaded {target}',w)
            self.assertIn(f'block {target} minecraft:{view["material"]}',w)
            self.assertIn('unless loaded ~ ~ ~',ray)
            self.assertIn(f'if predicate {survey.NS}:{name}',ray)
            self.assertIn('unless block ~ ~ ~ minecraft:air unless block ~ ~ ~ minecraft:cave_air run return 0',ray)
            self.assertIn('oows_ctl matches ..48',ray)

    def test_order_optional_one_submit_and_no_rewards(self):
        weir,rim,submit=(self.fn(k) for k in ('read/weir','read/rim','submit'))
        # The only statements setting bits to 1 are the guarded witness actions.
        for name,bit,other,text in [('weir','low','high',weir),('rim','high','low',rim)]:
            lines=text.splitlines()
            write=f'scoreboard players set @s oows_{bit} 1'
            i=lines.index(write)
            self.assertTrue(any(f'unless function {survey.NS}:witness/{name}' in l for l in lines[:i]))
            self.assertFalse(any(f'oows_{other} matches' in l for l in lines[:i]))
        markers=['oows_done matches 1','oows_age matches 1..','oows_low matches 1',
                 'oows_high matches 1',f'{survey.NS}:witness/court','set @s oows_done 1']
        indices=[submit.index(s) for s in markers]
        self.assertEqual(indices,sorted(indices))
        self.assertEqual(sum(v.count(b'set @s oows_done 1') for v in self.pack.values()),1)
        forbidden=r'(?:^| run )(?:give|loot|experience|xp|tp|teleport|tag|summon|setblock|fill|clone|gamemode) '
        for n,c in self.pack.items():
            if n.endswith('.mcfunction'):
                self.assertIsNone(re.search(forbidden,c.decode(),re.M),n)

    def test_pack_byte_determinism(self):
        with TemporaryDirectory() as tmp:
            paths=[Path(tmp)/f'{k}.zip' for k in (1,2)]
            for p in paths:
                with ZipFile(p,'x') as z:
                    for n,d in sorted(self.pack.items()):survey.zip_item(z,n,d)
            self.assertEqual(paths[0].read_bytes(),paths[1].read_bytes())

if __name__=='__main__':
    unittest.main()
