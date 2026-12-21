"""Release review remains fail-closed even for genuine late geometry or edited receipts."""
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase,main
from unittest.mock import patch
import json,os
import current_regional_release_gate as gate

class Contract(TestCase):
    def test_gate_inventory_is_explicit(self):
        self.assertEqual(len(gate.NEXT),11)
        self.assertTrue(set(gate.REQUIRED)<set(gate.NEXT))
        self.assertIn('rooted_dungeon_battles',gate.NEXT)
        self.assertIn('coherent_campaign_traversal',gate.NEXT)

    def test_missing_and_wrong_stage_refused(self):
        with TemporaryDirectory() as d:
            path=Path(d)/'wrong.zip';path.write_bytes(b'unrelated fixture')
            with self.assertRaisesRegex(ValueError,'wrong exact reviewed bytes'):gate.report(path)
            with self.assertRaisesRegex(ValueError,'expected regular file'):gate.report(path.with_name('missing'))

    def test_edited_receipt_refused_before_stage(self):
        with TemporaryDirectory() as d:
            base=Path(d);p=base/'qa/evidence';p.mkdir(parents=True)
            name,_=gate.EVIDENCE['routes'];(p/name).write_text(json.dumps({'preservedSignedDistances':42,'nativePlayed':True}))
            with self.assertRaisesRegex(ValueError,'wrong exact reviewed bytes'):gate.report(base/'missing',root=base)

    def test_exact_real_archive_when_available(self):
        archive=os.environ.get('ORIGINS_CURRENT_REGIONAL_STAGE')
        if not archive:self.skipTest('exact staged archive not supplied')
        result=gate.report(Path(archive))
        self.assertFalse(result['ready'])
        self.assertEqual(result['target']['exactDisabledPackFiles'],29)
        self.assertEqual(len(result['unmet']),11)
        self.assertTrue(all(v['status']=='UNMET' for v in result['unmet'].values()))
        self.assertEqual(len(result['unmet']['rooted_dungeon_battles']['nineMilestones']),9)

if __name__=='__main__':main()
