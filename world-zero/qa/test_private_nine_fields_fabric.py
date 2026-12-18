"""Check readiness and fail-closed geometry substitutions without any game process."""
import json
import os
from pathlib import Path
import tempfile
import unittest
from zipfile import ZipFile

from run_private_five_fields_fabric import compare_stage, witness_commands
from run_private_nine_fields_fabric import inspect_stage
from run_private_six_fields_fabric import SIX_SCOPE
from stage_private_nine_fields_fabric import MARKER, REGIONS, SIGNED, SLAG, STRUCTURE, stage
from stage_private_five_fields_fabric import POLICY, WORLD

E=os.getenv('ORIGINS_NINE_ENV')

@unittest.skipUnless(E,'requires paths to the exact scoped private fixture')
class NineFields(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.paths={k:Path(v).resolve() for k,v in json.loads(E).items()}

    def test_existing_scope_and_actual_witness_commands(self):
        p=self.paths
        current=inspect_stage(p['stage'],p['cache'])
        old=compare_stage(p['old_stage'],p['cache'],SIX_SCOPE)
        self.assertEqual(len(current['changedRegions']),8)
        self.assertEqual(current['unchangedRegions'],34)
        self.assertEqual(set(current['changedRegions']),set(REGIONS))
        self.assertEqual(len(current['canonicalPacks']),18)
        self.assertEqual(current['canonicalPacks'],old['canonicalPacks'])
        self.assertEqual(current['worldIdentity'],old['worldIdentity'])
        self.assertEqual(current['networkPolicy'],POLICY)
        self.assertTrue(current['emptyWhitelist'])
        self.assertFalse(current['optionalPacks'])
        self.assertTrue(all(current['signedWitnesses'][k]==v for k,v in old['signedWitnesses'].items()))
        self.assertEqual(set(current['signedWitnesses'])-set(old['signedWitnesses']),{k for k,*_ in SIGNED+STRUCTURE})
        commands=witness_commands(current['signedWitnesses'])
        self.assertEqual(len(commands),40)
        for key,(x,y,z),m in SIGNED:
            chunk, cmd=commands[key]
            self.assertEqual(chunk,(x//16,z//16))
            self.assertIn(f'if loaded {x} {y} {z} if block {x} {y-1} {z} minecraft:{m}',cmd)
            self.assertTrue(all(f'if block {x} {y+h} {z} minecraft:air' in cmd for h in range(3)))
        for key,(x,y,z),m in STRUCTURE:
            self.assertEqual(commands[key],((x//16,z//16),f'if loaded {x} {y} {z} if block {x} {y} {z} minecraft:{m}'))
        with self.assertRaisesRegex(ValueError,'wrong sealed Fabric staging scope'):
            compare_stage(p['stage'],p['cache'],SIX_SCOPE)
        with self.assertRaisesRegex(ValueError,'wrong sealed Fabric staging scope'):
            inspect_stage(p['old_stage'],p['cache'])

    def test_wrong_real_archives_and_geometry_restore(self):
        p=self.paths
        with tempfile.TemporaryDirectory(prefix='origins-nine-neg-') as t:
            root=Path(t)/'not-created'
            for k in ('old_geometry','eight_geometry','wrong_variant'):
                with self.subTest(k=k), self.assertRaisesRegex(ValueError,'exact source digest mismatch'):
                    stage(p['archive'],p[k],p['proof'],p['cache'],p['config'],root)
                self.assertFalse(root.exists())
        changed=p['stage']/WORLD/SLAG
        replacement=changed.read_bytes()
        with ZipFile(p['eight_geometry']) as old:
            try:
                changed.write_bytes(old.read(SLAG))
                with self.assertRaisesRegex(ValueError,'pre-launch native region digest mismatch'):
                    inspect_stage(p['stage'],p['cache'])
                self.assertFalse(any((p['stage']/n).exists() for n in ('logs','eula.txt',WORLD+'/session.lock')))
            finally:
                changed.write_bytes(replacement)
        self.assertFalse(inspect_stage(p['stage'],p['cache'])['serverStarted'])
        self.assertTrue((p['stage']/MARKER).is_file())

if __name__=='__main__':
    unittest.main()
