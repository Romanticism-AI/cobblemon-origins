"""Static contract and safety tests. No JVM, socket, host or accepted EULA."""
import os
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from run_alpha_onboarding_headless import ARCHIVE, ALL, CLOSED, ENTRY, LOCAL, SKILLS, ONBOARD, audit


class AlphaOnboardingHeadless(unittest.TestCase):
    def test_gate_allowlist_is_disjoint_from_optional_scopes(self):
        baseline=set((*ENTRY,*LOCAL,*SKILLS,ONBOARD))
        self.assertTrue(baseline.isdisjoint(CLOSED))
        self.assertEqual(len(ALL),len(set(ALL)))
        self.assertEqual({h for h,o in LOCAL},{'#articuno','#zapdos','#moltres'})
        self.assertIn(('#armed','ocs_ctl'),CLOSED)
        self.assertIn(('#armed','owrg_gate'),CLOSED)
        self.assertIn(('#survey','owsuv_gate'),CLOSED)

    def test_unreviewed_archive_refused_before_reading_packs(self):
        self.assertEqual(len(ARCHIVE),64)
        with TemporaryDirectory() as t:
            archive=Path(t)/'not_the_rehearsal.zip'
            archive.write_bytes(b'not a rehearsal')
            with self.assertRaisesRegex(ValueError,'digest mismatch'):
                audit(archive)

    @unittest.skipUnless(os.environ.get('ORIGINS_EXACT_ALPHA_PREVIEW'),'requires the exact reviewed rehearsal')
    def test_exact_compiled_guard_and_venue_audit(self):
        chunks,footing=audit(Path(os.environ['ORIGINS_EXACT_ALPHA_PREVIEW']))
        self.assertEqual(len(chunks),22)
        self.assertEqual(len(footing),9)
        self.assertTrue(all(not ('@s' in clauses or 'run' in clauses) for clauses in footing.values()))


if __name__=='__main__':
    unittest.main()
