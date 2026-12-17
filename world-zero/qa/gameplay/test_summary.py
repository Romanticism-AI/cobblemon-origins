import hashlib
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from summary import bind_receipts, summary


class ReportBindingTest(unittest.TestCase):
    def setUp(self):
        tmp = TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.archive = Path(tmp.name) / 'fixture.zip'
        self.archive.write_bytes(b'current fixture')
        self.digest = hashlib.sha256(b'current fixture').hexdigest()
        self.vanilla = dict(sourceZipSha256=self.digest, passes=True, cleanStop=True,
                            runtime='vanilla-java-1.21.1', transport='loopback-disposable-offline',
                            microsoftAuthenticated=False, cobblemonLoaded=False)
        self.fabric = dict(sourceZipSha256=self.digest, passes=True, zero_players=True,
                            canonical_gates_off=True, authentication_verified=False,
                            native_battle_verified=False, clear_verified=False, debrief_verified=False,
                            fabric_listener_registered=True, no_binding_or_receipts=True)

    def test_same_fixture_is_retained_without_broader_claims(self):
        v, f, findings, digest = bind_receipts(self.vanilla, self.fabric, self.archive)
        self.assertEqual((v, f, findings, digest), (self.vanilla, self.fabric, (), self.digest))
        self.assertIn('| Ambos ensayos usaron el mismo ZIP de origen | PASS |', summary(v, f))
        self.assertIn('| Autenticación Microsoft y batalla real de Cobblemon | No comprobado |',
                      summary(v, f))

    def test_even_matching_stale_receipts_do_not_certify_the_current_zip(self):
        stale = 'e' * 64
        v, f, findings, digest = bind_receipts(
            dict(self.vanilla, sourceZipSha256=stale), dict(self.fabric, sourceZipSha256=stale),
            self.archive)
        self.assertEqual((v, f, len(findings), digest), ({}, {}, 2, self.digest))
        self.assertNotIn('| PASS |', summary(v, f))

    def test_partial_real_failure_and_no_fabric_remain_usable(self):
        failed = dict(self.vanilla, passes=False, cleanStop=True)
        v, f, findings, _ = bind_receipts(failed, {}, self.archive)
        self.assertEqual((v, f, findings), (failed, {}, ()))
        self.assertIn('| Ensayo Vanilla de principio a fin | FAIL |', summary(v, f))

    def test_reject_scope_confusion_and_pass_without_witness(self):
        v, f, findings, _ = bind_receipts(dict(self.vanilla, cleanStop=False),
                                          dict(self.fabric, native_battle_verified=True),
                                          self.archive)
        self.assertEqual((v, f, len(findings)), ({}, {}, 2))

    def test_focused_pass_is_not_a_full_vanilla_session(self):
        actual = dict(self.vanilla, scope='alpha-roster-only')
        self.assertIn('| Ensayo Vanilla de principio a fin | No comprobado |', summary(actual, {}))
        self.assertIn('| Ensayo Vanilla de principio a fin | PASS |',
                      summary(dict(actual, scope='full-vanilla-core'), {}))

    def test_missing_fixture_cannot_certify_any_claim(self):
        v, f, findings, digest = bind_receipts(self.vanilla, self.fabric,
                                               self.archive.with_name('missing.zip'))
        self.assertEqual((v, f, len(findings), digest), ({}, {}, 1, None))
