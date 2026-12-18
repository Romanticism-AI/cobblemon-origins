import hashlib
import os
import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

import native_spawn_smoke as smoke


class RecordingConsole:
    def __init__(self):
        self.steps = []

    def write(self, command):
        self.steps.append((command, None))

    def command(self, command, expected):
        self.steps.append((command, expected))


class NativeSmokeContract(unittest.TestCase):
    def test_readback_checks_unique_typed_return_not_generic_success(self):
        console = RecordingConsole()
        smoke.fixture(console)
        steps = console.steps
        self.assertEqual([expected for name, expected in steps if name == 'list'], [
            rb'There are 0 of a max of 20 players online: ?'] * 2)
        counters = [expected for name, expected in steps if name.startswith('scoreboard players get')]
        self.assertEqual(counters, [
            rb'#before has 0 \[oz_spawn_count\]', rb'#total has 1 \[oz_spawn_count\]',
            rb'#canonical has 1 \[oz_spawn_count\]', rb'#wrong_species has 0 \[oz_spawn_count\]'])
        self.assertEqual(sum('run function ' in name for name, _ in steps), 1)
        self.assertTrue(any('PokemonData:["uncatchable"]' in name for name, _ in steps))
        self.assertTrue(any('cobblemon:numel' in name for name, _ in steps))
        self.assertFalse(any(part in name for name, _ in steps for part in
                             ('/arm', '/tick', 'give ', 'loot ', 'damage ', 'battle', 'owhe_gate')))

    def test_rushwater_probes_exact_level_and_wrong_species(self):
        console = RecordingConsole()
        smoke.fixture(console, rushwater=True)
        text = '\n'.join(command for command,_ in console.steps)
        self.assertIn('origins_rushwater_pilot:native_spawn {species:"spearow"}', text)
        self.assertIn('Pokemon:{Level:2,Species:"cobblemon:spearow"', text)
        self.assertIn('Pokemon:{Species:"cobblemon:swinub"', text)
        self.assertEqual(text.count('run function '), 1)
        self.assertEqual(text.count('list'), 2)
        with tempfile.TemporaryDirectory() as d:
            bad = Path(d)/'not-exact.zip'
            bad.write_bytes(b'tampered')
            with self.assertRaisesRegex(ValueError, 'digest mismatch'):
                smoke.rushwater_macro(bad)

    @unittest.skipUnless(os.getenv('ORIGINS_RUSHWATER_OFF_PACK'),'exact Rushwater OFF ZIP not staged')
    def test_exact_rushwater_macro_extraction(self):
        path, macro = smoke.rushwater_macro(Path(os.environ['ORIGINS_RUSHWATER_OFF_PACK']))
        self.assertTrue(path.endswith('origins_rushwater_pilot/function/native_spawn.mcfunction'))
        self.assertEqual(macro,b'$spawnpokemon $(species) level=2 uncatchable\n')

    def test_stages_only_locked_mods_and_exact_nonregistered_macro(self):
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            base, target = root/'base', root/'target'
            for part in ('mods', 'libraries', '.fabric/server', 'config', 'original_world'):
                (base/part).mkdir(parents=True)
            (base/'mods/sidecar.jar').write_text('do not copy')
            (base/'eula.txt').write_text('do not copy')
            (base/'mods/locked.jar').write_text('locked test jar')
            record = {'file': 'mods/locked.jar', 'sha256': hashlib.sha256(b'locked test jar').hexdigest()}
            lock = root/'lock'
            lock.write_text(json.dumps({'artifacts': [record]}))
            with patch.object(smoke, 'LOCK', lock):
                smoke.stage(base, target)
                (base/'mods/locked.jar').write_text('tampered')
                with self.assertRaisesRegex(ValueError, 'Digest mismatch'):
                    smoke.stage(base, root/'bad')
                (base/'mods/locked.jar').write_text('locked test jar')
                for part in ('libraries', '.fabric/server'):
                    (base/part).rmdir()
                smoke.stage(base, root/'clean-hosted')
                (base/'libraries').symlink_to(root/'tmp-untrusted')
                with self.assertRaisesRegex(ValueError, 'Untrusted cache'):
                    smoke.stage(base, root/'symlink')
            self.assertEqual(list((target/'mods').iterdir()), [target/'mods/locked.jar'])
            for omitted in ('eula.txt', 'config', 'original_world'):
                self.assertFalse((target/omitted).exists())
            macro = next(target.rglob('*.mcfunction'))
            self.assertEqual(macro.read_text(), '$spawnpokemon $(species) level=3 uncatchable\n')
            self.assertEqual([p.name for p in (target/'fixture').rglob('*') if p.is_file()],
                             ['pack.mcmeta', 'native_spawn.mcfunction'])
            properties = (target/'server.properties').read_text()
            for opt in ('server-ip=127.0.0.1', 'server-port=0', 'online-mode=true', 'enforce-whitelist=true'):
                self.assertIn(opt+'\n', properties)
            self.assertEqual((target/'whitelist.json').read_text(), '[]\n')


if __name__ == '__main__':
    unittest.main()
