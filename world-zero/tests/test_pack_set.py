import json
from pathlib import Path
import sys
from tempfile import TemporaryDirectory
from unittest import TestCase
from zipfile import ZipFile

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'qa'))
from check_pack_set import inspect


def pack(path, files):
    with ZipFile(path, 'w') as archive:
        archive.writestr('pack.mcmeta', json.dumps({'pack': {'pack_format': 48}}))
        for name, body in files.items():
            archive.writestr(name, body)
    return path


class PackSetTest(TestCase):
    def test_merged_tags_and_cross_pack_calls(self):
        with TemporaryDirectory() as tmp:
            root = Path(tmp)
            tick = 'data/minecraft/tags/function/tick.json'
            base = pack(root/'core.zip', {
                'data/core/function/tick.mcfunction': '',
                tick: '{"values":["core:tick"]}',
            })
            addon = pack(root/'trade.zip', {
                'data/trade/function/tick.mcfunction': 'execute as @a run function core:tick\n',
                tick: '{"values":["trade:tick",{"id":"optional:tick","required":false}]}',
            })
            self.assertEqual(inspect([base, addon]), (2, 1, 3))

    def test_missing_function_and_overrides_fail(self):
        with TemporaryDirectory() as tmp:
            root = Path(tmp)
            f = 'data/wz/function/enter.mcfunction'
            base = pack(root/'core.zip', {f: 'schedule function combat:start 1t\n'})
            with self.assertRaisesRegex(ValueError, 'combat:start'):
                inspect([base])
            override = pack(root/'bad.zip', {f: 'say overwrote core\n'})
            with self.assertRaisesRegex(ValueError, 'overrides'):
                inspect([base, override])
            replacing = pack(root/'replace.zip', {
                'data/minecraft/tags/function/tick.json': '{"replace":true,"values":[]}',
            })
            with self.assertRaisesRegex(ValueError, 'replacing function tag'):
                inspect([base, replacing])
