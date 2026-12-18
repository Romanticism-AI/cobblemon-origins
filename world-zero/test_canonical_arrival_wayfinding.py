import json
import os
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from zipfile import ZipFile

from canonical_arrival_wayfinding import TEXT, amended_choice, build, source_file


class FirstArrivalWayfinding(unittest.TestCase):
    def test_refuse_a_message_before_a_committed_choice(self):
        with self.assertRaisesRegex(ValueError,'committed arrival'):
            amended_choice('execute unless score @s owca_move matches 1 run return 0\nreturn 1\n',
                           'moltres')

    def test_refuse_unreviewed_override_without_writing(self):
        with TemporaryDirectory() as d:
            root=Path(d)
            src=root/'false.zip'
            out=root/'never.zip'
            src.write_bytes(b'unreviewed alternate')
            with self.assertRaisesRegex(ValueError,'exact canonical'):
                build(src,out)
            self.assertFalse(out.exists())

    @unittest.skipUnless(os.environ.get('ORIGINS_EXACT_ARRIVAL'),'exact dormant arrival pack required')
    def test_three_single_text_additions_and_no_respawn_or_gate_diff(self):
        base=Path(os.environ['ORIGINS_EXACT_ARRIVAL'])
        with TemporaryDirectory() as path:
            a=Path(path)/'a.zip'
            b=Path(path)/'b.zip'
            self.assertEqual(build(base,a),build(base,b))
            self.assertEqual(a.read_bytes(),b.read_bytes())
            with ZipFile(base) as prior,ZipFile(a) as newer:
                self.assertEqual(set(prior.namelist()),set(newer.namelist()))
                changes={n for n in prior.namelist() if prior.read(n)!=newer.read(n)}
                self.assertEqual(changes,{source_file(r) for r in TEXT})
                for realm,hint in TEXT.items():
                    f=source_file(realm)
                    old=prior.read(f).decode().splitlines()
                    new=newer.read(f).decode().splitlines()
                    self.assertEqual(old,new[:-2]+new[-1:])
                    self.assertEqual(new[-1],'return 1')
                    self.assertTrue(new[-2].startswith('tellraw @s '))
                    self.assertEqual(json.loads(new[-2].removeprefix('tellraw @s '))['text'],hint)


if __name__=='__main__':
    unittest.main()
