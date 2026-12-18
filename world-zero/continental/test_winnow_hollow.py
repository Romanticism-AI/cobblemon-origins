import json
import os
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from zipfile import ZipFile

from winnow_hollow import build, REGION


class WinnowHollowTest(unittest.TestCase):
    def test_foreign_archive_rejected_before_output(self):
        with TemporaryDirectory() as folder:
            base=Path(folder)
            wrong=base/'not-ten-fields.zip'
            with ZipFile(wrong,'w') as archive:
                archive.writestr(REGION,b'not the pinned older terrain')
            with self.assertRaisesRegex(ValueError,'source bytes differ'):
                build(wrong,base/'unused-mask',base/'candidate')
            self.assertFalse((base/'candidate').exists())

    @unittest.skipUnless(os.environ.get('ORIGINS_TEN_FIELDS') and os.environ.get('ORIGINS_MASKS'),
                         'exact private Articuno input not supplied')
    def test_exact_grounded_candidate_without_activation(self):
        with TemporaryDirectory() as folder:
            target=Path(folder)/'out'
            build(Path(os.environ['ORIGINS_TEN_FIELDS']),Path(os.environ['ORIGINS_MASKS']),target)
            with ZipFile(target/'Winnow-Hollow-Private.zip') as archive:
                self.assertEqual(set(archive.namelist()),{REGION,'Winnow-Hollow-Proof.json'})
                proof=json.loads(archive.read('Winnow-Hollow-Proof.json'))
            self.assertEqual(proof['candidateRegion'],
                             '6c87c59c07cba03d37febba0b3e7c5104bac99472c3bccb768ba11d068d08154')
            self.assertEqual((proof['newColumns'],proof['connectedDryColumns']),(3620,3533))
            self.assertEqual(proof['oldOccupiedColumnsChanged'],0)
            self.assertEqual(proof['existingRoadSteps'],[36,35,31])
            self.assertEqual(proof['circuitEdges'],[193,271])
            self.assertEqual(len(proof['oldContactFeetWithConservedDistances']),3)
            self.assertEqual(proof['worldRuntimeOrNodesAdded'],False)


if __name__=='__main__':
    unittest.main()
