import os
from hashlib import sha256
from io import BytesIO
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase
from zipfile import ZipFile

from gathering_practice_candidate import LANES, SOURCE, WORLD, export, fenced, replace


def zipped(mapping):
    stream = BytesIO()
    with ZipFile(stream, 'w') as z:
        for key, value in mapping.items():
            z.writestr(key, value)
    return stream.getvalue()


class PracticeCandidateTests(TestCase):
    def setUp(self):
        self.fixture = os.environ.get('ORIGINS_REVIEWED_GATHERING_REHEARSAL')

    def test_unknown_input_has_no_writes(self):
        with TemporaryDirectory() as temp:
            base = Path(temp) / 'unreviewed.zip'
            base.write_bytes(b'not reviewed')
            output = Path(temp) / 'must-not-exist'
            with self.assertRaisesRegex(ValueError, 'exact reviewed hosted'):
                export(base, output)
            self.assertFalse(output.exists())

    def test_reviewed_bytes_only_change_the_three_paid_paths_and_off_loader(self):
        if not self.fixture:
            self.skipTest('provide the exact reviewed archive for native generated-byte audit')
        input_path = Path(self.fixture)
        bits = input_path.read_bytes()
        self.assertEqual(sha256(bits).hexdigest(), SOURCE)
        source = fenced(bits)
        with TemporaryDirectory() as temp:
            output = Path(temp) / 'candidate'
            observed = export(input_path, output)
            self.assertEqual(observed, export(input_path, Path(temp) / 'repeat'))
            self.assertEqual(input_path.read_bytes(), bits)
            for lane in LANES:
                with self.subTest(lane=lane.profession):
                    base = fenced(source[WORLD + lane.filename])
                    candidate = fenced((output / lane.filename).read_bytes())
                    differing = {k for k, v in base.items() if candidate[k] != v}
                    ns = f'data/origins_canonical_{lane.provider}/function/'
                    self.assertEqual(len(differing), 4)
                    self.assertIn(ns + 'load.mcfunction', differing)
                    success = differing - {ns + 'load.mcfunction'}
                    self.assertTrue(all(k.startswith(ns + lane.final + '/') for k in success))
                    self.assertEqual({k for k, v in candidate.items() if f'add @s {lane.score} '.encode() in v},
                                     success)
                    for key in success:
                        hook = (lane.guard + '\n').encode()
                        self.assertEqual(candidate[key].count(hook), 1)
                        self.assertEqual(candidate[key].replace(hook, b''), base[key])
                        self.assertLess(candidate[key].index(f'{lane.receipt} matches 1 run return'.encode()),
                                        candidate[key].index(hook))
                    self.assertTrue(candidate[ns + 'load.mcfunction'].endswith(
                        f'scoreboard players set #armed {lane.gate} 0\n'.encode()))
                    # Removing the slot delivery decision cannot silently compile.
                    key = next(iter(success))
                    base[key] = base[key].replace(f'{lane.receipt} matches 1'.encode(),
                                                  f'{lane.receipt} matches 0'.encode())
                    with self.assertRaisesRegex(ValueError, 'exact delivery rejection'):
                        replace(zipped(base), lane)
