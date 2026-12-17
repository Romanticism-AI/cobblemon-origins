import json
import os
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from build_reviewed_terrain_pair import LOCAL, proof_pair


class ReviewedPair(unittest.TestCase):
    def test_selects_exactly_two_realms_and_never_galespine(self):
        self.assertEqual({p[1] for p in LOCAL.values()},{'articuno','moltres'})
        self.assertEqual(sum(len(p[2]()) for p in LOCAL.values()),4332)
        self.assertEqual(sum(p[4] for p in LOCAL.values()),5)

    @unittest.skipUnless(os.getenv('ORIGINS_REVIEWED_PAIR') and os.getenv('ORIGINS_REVIEWED_PAIR_BASE'),
                         'requires the exact combined native build and canonical hosted rehearsal')
    def test_independent_composite_admission_and_whole_region_decode_proof(self):
        root=Path(os.environ['ORIGINS_REVIEWED_PAIR'])
        hosted=Path(os.environ['ORIGINS_REVIEWED_PAIR_BASE'])
        geometry=root/'Geometry.zip'
        proof=root/'Region-Preview-Verification.json'
        save=root/'rehearsal.zip'
        if not geometry.is_file():
            geometry=root/'ORIGINS-Private-Reviewed-Terrain-Pair-Geometry.zip'
            save=root/'ORIGINS-Private-Reviewed-Terrain-Pair-Rehearsal.zip'
        result=proof_pair(hosted,geometry,proof,save)
        self.assertTrue(result['unchangedCanonicalPathWitnesses'])
        self.assertEqual(result['unchangedRegionFiles'],40)
        self.assertEqual(result['canonicalRuntimePacksUnchanged'],18)
        self.assertEqual(result['removedOrReplacedBlocks'],0)
        self.assertFalse(result['gameplayServerStarted'])
        with TemporaryDirectory() as tmp:
            rejected=Path(tmp)/'proof.json'
            data=json.loads(proof.read_text())
            data['native_minecraft_decode']=False
            rejected.write_text(json.dumps(data))
            with self.assertRaisesRegex(ValueError,'official Anvil'):
                proof_pair(hosted,geometry,rejected,save)


if __name__=='__main__':
    unittest.main()
