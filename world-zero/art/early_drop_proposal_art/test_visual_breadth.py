import os,unittest
from pathlib import Path
from audit_all_visuals import all_visuals
@unittest.skipUnless(os.getenv('ORIGINS_ART_CATALOG'),'exact Stage II required')
class VisualBreadth(unittest.TestCase):
    def test_full_proposal_visual_breadth_without_signed_changes(self):
        p=all_visuals(Path(os.environ['ORIGINS_ART_CATALOG']))
        self.assertEqual((24,26,13,11,6,7,0),(p['namedUniqueMaterials'],p['familyDropRows'],p['families'],p['newDraftVisuals'],p['retainedArchiveVisuals'],p['retainedDistinctSignedSharedVisuals'],p['signedCoverageChanges']))
        self.assertFalse(p['mountAuthorized'])
        water=[r for r in p['items'] if r['name']=='Water Essence']
        self.assertEqual(len(water),3);self.assertEqual(len({r['rgbaSha256'] for r in water}),1)
        self.assertTrue(all(r['mountAuthorized'] is False for r in p['items']))
if __name__=='__main__':unittest.main()
