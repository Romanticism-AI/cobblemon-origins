import json
import os
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from zipfile import ZipFile

from coldroot_drift_fan import build, first_hit, REGION


class ColdrootDriftFanTest(unittest.TestCase):
    def test_continuous_corner_ray(self):
        blocks={(1,0,0):'tuff',(1,0,1):'calcite'}
        self.assertEqual(first_hit(blocks,(.5,.5,.5),(2.5,.5,2.5)),(1,0,1))
        self.assertEqual(first_hit(blocks,(.5,.5,.5),(2.5,.5,2.498)),(1,0,0))
        self.assertIsNone(first_hit(blocks,(.5,.5,.5),(.5,.5,2.5)))

    def test_foreign_archive_rejected_before_output(self):
        with TemporaryDirectory() as folder:
            base=Path(folder)
            wrong=base/'not-ten-fields.zip'
            with ZipFile(wrong,'w') as archive:
                archive.writestr(REGION,b'not the pinned older terrain')
            with self.assertRaisesRegex(ValueError,'source bytes differ'):
                build(wrong,base/'unused-mask',base/'candidate')
            self.assertFalse((base/'candidate').exists())

    @unittest.skipUnless(os.environ.get('ORIGINS_TWELVE_FIELDS') and os.environ.get('ORIGINS_MASKS'),
                         'exact private Articuno input not supplied')
    def test_exact_grounded_candidate_without_activation(self):
        with TemporaryDirectory() as folder:
            target=Path(folder)/'out'
            build(Path(os.environ['ORIGINS_TWELVE_FIELDS']),Path(os.environ['ORIGINS_MASKS']),target)
            with ZipFile(target/'Coldroot-Drift-Fan-Private.zip') as archive:
                self.assertEqual(set(archive.namelist()),{REGION,'Coldroot-Drift-Fan-Proof.json'})
                proof=json.loads(archive.read('Coldroot-Drift-Fan-Proof.json'))
            self.assertEqual(proof['candidateRegion'],
                             'b20ef21c3a5b2536f3db949dce04d0853858c485d4053ca7cdc21b3d31d52a76')
            self.assertEqual((proof['newColumns'],proof['connectedDryColumns']),(16856,16665))
            self.assertEqual(proof['oldOccupiedColumnsChanged'],0)
            self.assertEqual(proof['existingRoadSteps'],[22,86,51])
            self.assertEqual(proof['circuitEdges'],[381,573])
            self.assertEqual(proof["maximumCrossSectionColumns"],166)
            self.assertEqual(proof["offScopeHabitatSiting"]["timber lee"]["reachableCompatibleDryCellsInLocal16"],597)
            self.assertEqual(proof["offScopeHabitatSiting"]["exposed stone"]["reachableCompatibleDryCellsInLocal16"],740)
            self.assertEqual(proof['worldRuntimeOrNodesAdded'],False)


if __name__=='__main__':
    unittest.main()
