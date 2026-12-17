"""Ensure independently authored jobs can coexist without overwriting a single column."""
import json
from pathlib import Path
from tempfile import TemporaryDirectory
import sys
import unittest

sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from build_macro_corridors import inspect_jobs


class MacroAudit(unittest.TestCase):
    def setUp(self):
        tmp=TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root=Path(tmp.name)

    def pair(self, directory, tag, columns, mask='same'):
        root=self.root/directory
        root.mkdir()
        descriptor=root/'job.json'
        descriptor.write_text(json.dumps(dict(job_id=tag,mask_sha256=mask,chunks=[
            dict(cx=-2,cz=-7,realm='articuno',columns=columns)])))
        archive=root/'test.zip'
        archive.write_bytes(tag.encode())
        (root/'sparse-report.json').write_text(json.dumps(dict(job_id=tag, mask_sha256=mask,
            authored_block_count=2,explicit_install_function=f'origins:sparse/{tag}',
            max_temporary_chunks_per_window=1)))
        return descriptor,archive

    def test_same_chunk_disjoint_spans_and_column_counts(self):
        one=self.pair('first','a',[[2,3,70,70,'stone'],[2,3,71,71,'tuff']])
        two=self.pair('second','b',[[3,4,70,71,'stone']])
        out=inspect_jobs('same',[one,two])
        self.assertEqual([1,1],[x['columns'] for x in out])

    def test_overlap_even_at_different_altitude(self):
        one=self.pair('first','a',[[2,3,70,71,'stone']])
        two=self.pair('second','b',[[2,3,75,76,'tuff']])
        with self.assertRaisesRegex(ValueError,'overwrites'):
            inspect_jobs('same',[one,two])

    def test_duplicate_job_name_and_wrong_mask(self):
        one=self.pair('first','a',[[2,3,70,71,'stone']])
        two=self.pair('second','a',[[3,4,75,76,'tuff']])
        three=self.pair('third','b',[[4,5,75,76,'tuff']],mask='other')
        for bad in (two,three):
            with self.assertRaisesRegex(ValueError,'Wrong mask or repeated'):
                inspect_jobs('same',[one,bad])
