import os
from pathlib import Path
from unittest import TestCase,skipUnless
from cite_rogue_l4_v3 import cite

RAW=os.getenv('ORIGINS_ROGUE_V3_NATIVE_RECEIPT')
class Citation(TestCase):
    def test_unknown_bytes_rejected(self):
        with self.assertRaises(ValueError):cite(b'{"passes": true}')

    @skipUnless(RAW,'needs the preserved exact native raw receipt')
    def test_allowlisted_public_receipt_reconciles_exact_native_source(self):
        import json
        result=cite(Path(RAW).read_bytes())
        out=json.dumps(result)
        for excluded in ('endpoint','username','playerUUID','QAArticuno','QAWhiteout2','rawLog','partialReads','-1174'):
            self.assertNotIn(excluded,out)
        self.assertTrue(result['passes'] and result['allDimensionsSaved'])
        self.assertFalse(result['defaultActivation'] or result['nativeBattleAttested'] or result['realWalkBetweenActivitiesAttested'])
        self.assertEqual(result['observedMovement']['short']['measuredBlocks'],.625)
        self.assertEqual(result['observedMovement']['long']['observedCooldownTicks'],89)
        self.assertEqual(result,json.loads((Path(__file__).parent/'evidence/Rogue-L4-Sidestep-V3-Public.json').read_text()))
