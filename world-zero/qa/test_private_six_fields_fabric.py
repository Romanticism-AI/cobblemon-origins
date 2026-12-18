"""Dry fixture positives and exact cross-scope/reforged-metadata negatives."""
import json
import os
from pathlib import Path
import shutil
import tempfile
import unittest
from zipfile import ZipFile
from stage_private_five_fields_fabric import WORLD
from stage_private_six_fields_fabric import REGION, MARKER, stage
from run_private_five_fields_fabric import compare_stage
from run_private_six_fields_fabric import SIX_SCOPE

D=os.getenv('ORIGINS_FABRIC_EVIDENCE_ROOT')
CACHE=os.getenv('ORIGINS_FIVE_FIELDS_FABRIC_CACHE')
FIVE=os.getenv('ORIGINS_FIVE_GEOMETRY')

@unittest.skipUnless(D and CACHE and FIVE,'exact private Fabric fixture assets required')
class SixFabric(unittest.TestCase):
    def test_separate_world_scope(self):
        base=Path(D).resolve();cache=Path(CACHE).resolve()
        s=base/'six-fields-fabric/staged-dry';f=base/'five-fields-fabric/staged-dry'
        a=compare_stage(s,cache,SIX_SCOPE);b=compare_stage(f,cache)
        self.assertEqual((len(a['changedRegions']),a['unchangedRegions'],len(a['canonicalPacks'])),(5,37,18))
        self.assertEqual(a['canonicalPacks'],b['canonicalPacks'])
        self.assertEqual(a['worldIdentity'],b['worldIdentity'])
        self.assertEqual(len(a['signedWitnesses']),22)
        self.assertEqual(set(a['signedWitnesses'])-set(b['signedWitnesses']),{
            'outwash_old_east_road','outwash_old_west_road','outwash_split_weir_footing',
            'outwash_split_weir_sill','outwash_split_weir_copper','outwash_split_weir_calcite'})
        self.assertTrue(all(a['signedWitnesses'][k]==v for k,v in b['signedWitnesses'].items()))
        with self.assertRaisesRegex(ValueError,'wrong sealed Fabric staging scope'):
            compare_stage(f,cache,SIX_SCOPE)
        with self.assertRaisesRegex(ValueError,'wrong sealed Fabric staging scope'):
            compare_stage(s,cache)
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp).resolve()/'six'
            with self.assertRaisesRegex(ValueError,'exact source digest mismatch'):
                stage(base/'reviewed-six/ORIGINS-Private-Reviewed-Six-Rehearsal.zip',Path(FIVE),
                      base/'cistern-outwash-combined/Six-Fields-Proof.json',cache,Path('unused'),root)
            self.assertFalse(root.exists())
            shutil.copytree(s,root)
            with ZipFile(FIVE) as old:
                (root/WORLD/REGION).write_bytes(old.read(REGION))
            with self.assertRaisesRegex(ValueError,'pre-launch native region digest mismatch'):
                compare_stage(root,cache,SIX_SCOPE)
            self.assertFalse(any((root/x).exists() for x in ('eula.txt','logs',WORLD+'/session.lock')))

if __name__=='__main__':
    unittest.main()
