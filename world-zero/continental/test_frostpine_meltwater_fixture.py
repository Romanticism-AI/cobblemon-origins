import os
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from frostpine_meltwater_fixture import BOWL, GATE, NS, WATER, build, proven, write
from audit_frostpine_meltwater import REHEARSAL_SHA, HOSTED_REHEARSAL_SHA


class PrivateHydrology(unittest.TestCase):
    def test_missing_proof_is_inert(self):
        f=build()
        self.assertEqual(set(f),{'load'})
        self.assertIn(f'#armed {GATE} 0',f['load'])

    @unittest.skipUnless(os.getenv('ORIGINS_EVIDENCE_ROOT') and os.getenv('ORIGINS_FROSTPINE_MELTWATER_REHEARSAL'),
                         'requires exact reviewed authored and Anvil fixtures')
    def test_exact_preflight_masks_and_five_exclusive_source_writes(self):
        root=Path(os.environ['ORIGINS_EVIDENCE_ROOT'])
        archive=Path(os.environ['ORIGINS_FROSTPINE_MELTWATER_REHEARSAL'])
        site=proven(root/'hunts',archive,root/'continent/Continental-Masks.json.gz')
        f=build(site)
        place=f['operator/place'].splitlines()
        self.assertEqual(place[:3],[
            'execute if entity @a run return 0',
            f'execute unless score #armed {GATE} matches 1 run return 0',
            f'execute unless function {NS}:guard/fresh run return 0',
        ])
        writes=[l for l in place if l.startswith('setblock')]
        self.assertEqual(writes,[f'setblock {x} {y} {z} {WATER} replace' for x,y,z in sorted(BOWL)])
        self.assertEqual(sum(body.count('setblock ') for body in f.values()),5)
        self.assertEqual(sum(body.count('operator/place') for body in f.values()),0)
        self.assertIn('unless function '+NS+':guard/substrate',f['guard/fresh'])
        self.assertIn('unless function '+NS+':guard/substrate',f['verify/wet'])
        self.assertEqual(f['guard/fresh'].count('minecraft:tuff'),5)
        self.assertEqual(f['guard/substrate'].count('minecraft:stone'),5)
        self.assertEqual(f['guard/substrate'].count('minecraft:tuff'),9)
        self.assertEqual(f['guard/substrate'].count('minecraft:air'),len(site['headroom']))
        self.assertEqual(f['verify/wet'].count(WATER),5)
        for verb in ('forceload','fill ','give ','kill ','summon ','clear ','item replace','loot ','teleport ','tp '):
            self.assertNotIn(verb,''.join(f.values()))
        with TemporaryDirectory() as tmp:
            out=Path(tmp)/'pack.zip'
            expected={REHEARSAL_SHA:'4f3541f9cb468ca03feddd251a1757272f251e5b03af0acbbf7b79733c3a5bdf',
                      HOSTED_REHEARSAL_SHA:'a73dbeac51acbd04810eda49860e1a80cc31a76b2fec14563864d053630721aa'}
            self.assertEqual(write(out,site),expected[site['pins']['rehearsal_sha256']])


if __name__=='__main__':
    unittest.main()
