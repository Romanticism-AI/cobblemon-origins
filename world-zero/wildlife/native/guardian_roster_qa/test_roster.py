import json
import os
from pathlib import Path
import shutil
import tempfile
import unittest
from zipfile import ZipFile

from build import PINS,WZ,roster
CACHE=Path(os.environ['ORIGINS_GUARDIAN_TEST_CACHE'])
COBBLE=CACHE/'mods/Cobblemon-fabric-1.8.4+1.21.1.jar'
ARTIFACT=Path(os.environ['ORIGINS_GUARDIAN_TEST_ARTIFACT'])

class GuardianRosterTests(unittest.TestCase):
    def test_real_native_species_nine_and_no_approval(self):
        r=roster(WZ,COBBLE)
        self.assertEqual(len(r['dungeons']),9)
        self.assertFalse(r['activation'])
        self.assertFalse(r['nativeRuntimeProven'])
        self.assertTrue(all(d['status']=='proposed' for d in r['dungeons']))
        self.assertEqual({d['id'] for d in r['dungeons'] if d['guardianFeet'] is None},{'iceglass','whiteout'})
        observers=[d for d in r['dungeons'] if d['existingCanonicalObserver']]
        self.assertEqual([(d['id'],d['guardianFeet']) for d in observers],[('reedglass',[1499,69,673])])
    def test_refuse_changed_registry_placement_and_cobblemon(self):
        with tempfile.TemporaryDirectory() as directory:
            root=Path(directory)
            for n in PINS:
                (root/n).parent.mkdir(exist_ok=True,parents=True)
                shutil.copyfile(WZ/n,root/n)
            for n in PINS:
                p=root/n
                raw=p.read_bytes()
                p.write_bytes(raw+b'\n')
                with self.assertRaisesRegex(ValueError,'wrong pinned input'): roster(root,COBBLE)
                p.write_bytes(raw)
            (root/'fake.jar').write_bytes(b'wrong')
            with self.assertRaisesRegex(ValueError,'wrong pinned input'): roster(root,root/'fake.jar')
    def test_off_jar_exact_manifests_and_no_authority_linkage(self):
        with ZipFile(ARTIFACT) as z:
            self.assertEqual(set(z.namelist()),{'fabric.mod.json','origins-guardian-proposals.tsv',
                'origins-guardian-proposal-evidence.json','origins/guardianroster/GuardianRosterBoot.class'})
            manifest=json.loads(z.read('fabric.mod.json'))
            self.assertEqual(manifest['environment'],'server')
            self.assertEqual(json.loads(z.read('origins-guardian-proposal-evidence.json')),roster(WZ,COBBLE))
            self.assertEqual(len(z.read('origins-guardian-proposals.tsv').splitlines()),9)
            code=z.read('origins/guardianroster/GuardianRosterBoot.class')
            for expected in ('PokemonProperties','origins.native.guardian.rosterProbe','getOwnerUUID','getEntity'):
                self.assertIn(expected.encode(),code)
            for forbidden in ('method_8649','sendOut','startBattle','giveItem','spawnEntity',
                              'origins.reedglass_solo_clear','forceload'):
                self.assertNotIn(forbidden.encode(),code)
