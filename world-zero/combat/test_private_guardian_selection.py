from pathlib import Path
from io import BytesIO
from zipfile import ZipFile
import os
import tempfile
import unittest
from unittest.mock import patch
import private_guardian_selection as trial

EXACT=os.environ.get('GUARDIAN_SIX_EXACT')

class SixClassTrial(unittest.TestCase):
    def test_wrong_fixture_precedes_prepare(self):
        with tempfile.TemporaryDirectory() as t:
            p=Path(t)
            fake=p/'fake.zip'
            fake.write_bytes(b'wrong even if syntactically valid')
            out=p/'origins-guardian-six-private-no'
            with patch.object(trial.subprocess,'run') as proc:
                with self.assertRaisesRegex(ValueError,'outside the exact'):
                    trial.stage(fake,out,fake)
                proc.assert_not_called()
            self.assertFalse(out.exists())

    @unittest.skipUnless(EXACT,'exact six-region archive not supplied')
    def test_candidate_deterministic_off_and_no_canonical_override(self):
        raw=Path(EXACT).read_bytes()
        a=trial.pack_bytes(raw)
        self.assertEqual(a,trial.pack_bytes(raw))
        with ZipFile(BytesIO(a)) as pack, ZipFile(BytesIO(raw)) as fixture:
            canonical=fixture.read(trial.CLASS_PATH)
            self.assertEqual(trial.CLASS,trial.digest(canonical))
            with ZipFile(BytesIO(canonical)) as base:
                for i in range(1,6):
                    path=f'data/origins_canonical_class/function/adopt/{i}.mcfunction'
                    self.assertIn(path,base.namelist())
                    self.assertNotIn(path,pack.namelist())
                self.assertEqual(sum(n.startswith('data/origins_canonical_class/') for n in pack.namelist()),0)
            def f(name): return pack.read(f'data/{trial.NS}/function/{name}.mcfunction').decode()
            self.assertIn('set #armed owgs_gate 0',f('load'))
            self.assertIn('set #scope owgs_gate 0',f('load'))
            self.assertIn(trial.LEASE,f('operator/arm'))
            self.assertIn(trial.LEASE,f('scope'))
            self.assertIn('owz_realm=1',f('scope'))
            self.assertIn('origins_canonical_class:court',f('scope'))
            self.assertNotIn('owpa_pick',f('tick'))
            for field in trial.PROFILE:
                self.assertIn(f'{field} matches 1..',f('fresh'))
                self.assertIn(f'{field} matches ..-1',f('fresh'))
            bounded=f('adopt')
            self.assertIn('owgs_select matches 6',bounded)
            self.assertIn('set @s owzp_class 6',bounded)
            self.assertIn('set @s owzp_lv 1',bounded)
            self.assertIn('set @s owzp_xp 0',bounded)
            self.assertIn('set @s owzp_pt 0',bounded)
            self.assertNotIn('owpa_request',bounded)

    @unittest.skipUnless(EXACT,'exact six-region archive not supplied')
    def test_wrong_optional_or_nonfresh_destination_refuses(self):
        source=Path(EXACT)
        with tempfile.TemporaryDirectory() as t:
            p=Path(t)
            tmp=p/'origins-guardian-six-private-wrong'
            with patch.object(trial.subprocess,'run') as proc:
                with self.assertRaisesRegex(ValueError,'outside the exact'):
                    trial.stage(source,tmp,source,source)
                proc.assert_not_called()
            self.assertFalse(tmp.exists())
            tmp.mkdir()
            (tmp/'untouched').write_text('saved')
            with patch.object(trial.subprocess,'run') as proc:
                with self.assertRaisesRegex(ValueError,'fresh named'):
                    trial.stage(source,tmp,source)
                proc.assert_not_called()
            self.assertEqual((tmp/'untouched').read_text(),'saved')
