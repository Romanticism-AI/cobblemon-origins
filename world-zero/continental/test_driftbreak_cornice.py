import json
import os
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from zipfile import ZipFile

from driftbreak_cornice import build, first_hit, REGION


class DriftbreakCorniceTest(unittest.TestCase):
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
            with ZipFile(target/'Driftbreak-Cornice-Private.zip') as archive:
                self.assertEqual(set(archive.namelist()),{REGION,'Driftbreak-Cornice-Proof.json'})
                proof=json.loads(archive.read('Driftbreak-Cornice-Proof.json'))
            self.assertEqual(proof['candidateRegion'],
                             '97c8314f79427010b8c7740dd164d6792c3f4d6c09236f93ae8979598a58c347')
            self.assertEqual((proof['newColumns'],proof['connectedDryColumns']),(3848,3810))
            self.assertEqual(proof['oldOccupiedColumnsChanged'],0)
            self.assertEqual(proof['existingRoadSteps'],[48,46,96])
            self.assertEqual(proof['circuitEdges'],[248,304])
            self.assertEqual(len(proof['oldContactFeetWithConservedDistances']),3)
            self.assertEqual(proof['cameras']['driftcut']['solidFirstHit'],[-1173,164,-2532])
            self.assertEqual(proof['cameras']['cornice']['material'],'calcite')
            self.assertEqual(proof['openRefugeSideWitness'],[-1171,160,-2530])
            self.assertEqual(proof['worldRuntimeOrNodesAdded'],False)


if __name__=='__main__':
    unittest.main()
