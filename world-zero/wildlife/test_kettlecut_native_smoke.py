"""Offline invariants; environment inputs optional for exact extraction tests."""
from hashlib import file_digest
import os
from pathlib import Path
import tempfile
import unittest

from kettlecut_native_smoke import cleanup, NINE, prepare, SITES


class Console:
    def __init__(self, count=0):
        self.history = []
        self.sent = []
        self.count = count

    def write(self, command):
        self.sent.append(command)

    def command(self, command, pattern):
        self.write(command)
        self.history.append(f'unit-only sample has {self.count} [oz_spawn_count]'.encode())


class TestKettlecutNativeSmoke(unittest.TestCase):
    def test_operator_disposal_stays_exact_and_checks_each_native_counter(self):
        c = Console()
        cleanup(c, SITES)
        killed = [cmd for cmd in c.sent if ' run kill ' in cmd]
        self.assertEqual(len(killed), 2)
        self.assertIn('positioned -1944.5 119 -1399.5', killed[0])
        self.assertIn('Species:"cobblemon:hoothoot",Level:4,PokemonData:["uncatchable"]', killed[0])
        self.assertIn('positioned -1901.5 128 -1374.5', killed[1])
        self.assertIn('Species:"cobblemon:bergmite",Level:6,PokemonData:["uncatchable"]', killed[1])
        self.assertEqual(sum(cmd.startswith('scoreboard players get') for cmd in c.sent), 6)
        self.assertEqual(c.sent[-1], 'gamerule doMobLoot true')
        self.assertTrue(all('distance=..2' in k for k in killed))

    def test_reject_partial_and_wrong_archive_before_writes(self):
        with tempfile.TemporaryDirectory(prefix='kettlecut-negative-') as tmp:
            root = Path(tmp)
            invalid = root / 'wrong.zip'
            invalid.write_bytes(b'bad')
            with self.assertRaisesRegex(ValueError, 'Both distinct'):
                prepare(root, invalid, {'spruce-lee': invalid})
            with self.assertRaisesRegex(ValueError, 'exact nine-field'):
                prepare(root, invalid, {key: invalid for key in SITES})
            self.assertFalse((root / 'fixture').exists())

    @unittest.skipUnless(os.environ.get('KETTLECUT_NINE'), 'set sealed inputs for portable test')
    def test_exact_macro_only_extraction(self):
        world = Path(os.environ['KETTLECUT_NINE'])
        packdir = Path(os.environ['KETTLECUT_OFF_DIR'])
        with world.open('rb') as src:
            self.assertEqual(file_digest(src, 'sha256').hexdigest(), NINE)
        with tempfile.TemporaryDirectory(prefix='kettlecut-stage-') as tmp:
            root = Path(tmp)
            (root / 'fixture/datapacks/command_fixture').mkdir(parents=True)
            proof, count = prepare(root, world, {key: packdir/f'{key}-OFF.zip' for key in SITES})
            self.assertEqual(count, 42)
            self.assertEqual([len(v['pins']) for v in proof.values()], [10, 10])
            self.assertEqual(sorted(f.name for f in (root/'fixture/datapacks').rglob('*') if f.is_file()),
                             ['native_spawn.mcfunction', 'native_spawn.mcfunction', 'pack.mcmeta'])


if __name__ == '__main__':
    unittest.main()
