"""Exercise pristine-rehearsal controls without starting Minecraft."""
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from rehearsal_doctor import WORLD, inspect, require_unopened, validate_whitelist


class FreshRehearsal(unittest.TestCase):
    def test_irrelevant_setup_files_do_not_mark_a_launch(self):
        with TemporaryDirectory() as directory:
            d=Path(directory)
            for name in ('server.jar','server.properties','whitelist.json'):
                (d/name).write_bytes(b'example')
            require_unopened(d)

    def test_reject_prepared_eula_and_native_boot_traces_before_reading_receipts(self):
        for relative in ('eula.txt','logs','ops.json','usercache.json',WORLD+'/session.lock',
                         WORLD+'/level.dat_old',WORLD+'/playerdata',WORLD+'/data/scoreboard.dat'):
            with self.subTest(relative=relative), TemporaryDirectory() as directory:
                d=Path(directory)
                artifact=d/relative
                artifact.parent.mkdir(parents=True,exist_ok=True)
                artifact.touch()
                with self.assertRaisesRegex(ValueError,'fresh, unopened rehearsal'):
                    inspect(d)
                artifact.unlink()
                require_unopened(d)

    def test_refuse_dangling_marker(self):
        with TemporaryDirectory() as directory:
            d=Path(directory)
            (d/'eula.txt').symlink_to('missing')
            with self.assertRaisesRegex(ValueError,'unopened rehearsal'):
                inspect(d)

    def test_whitelist_shape_does_not_mistake_junk_or_duplicates_for_configuration(self):
        alice={'name':'QAExample','uuid':'40832c60-955f-456a-a9dd-305560c7f0b1'}
        second={'name':'QAOther','uuid':'80832c60-955f-456a-a9dd-305560c7f0b1'}
        self.assertFalse(validate_whitelist([]))
        self.assertTrue(validate_whitelist([alice,second]))
        for entries in ({},[{}],[None],[alice|{'op':True}],
                        [alice|{'name':'Q A'}],[alice|{'uuid':'0'*32}],
                        [alice|{'uuid':9}],[alice,second|{'name':'qaexample'}],
                        [alice,alice|{'name':'QAThird'}]):
            with self.subTest(entries=entries), self.assertRaisesRegex(ValueError,'[Ww]hitelist'):
                validate_whitelist(entries)
