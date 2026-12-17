"""Archive parser checks only; never launch or manufacture screenshot evidence."""
from hashlib import sha256
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase
from zipfile import ZipFile

from stage_visual_save import SCOPE, WORLD, stage


class Stage(TestCase):
    def setUp(self):
        tmp=TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root=Path(tmp.name)
        self.zip=self.root/'creative.zip'
        self.run=self.root/'run'

    def fixture(self, extra=None):
        with ZipFile(self.zip,'w') as z:
            z.writestr(SCOPE+'level.dat', b'archive test only')
            z.writestr(SCOPE+'region/r.-2.1.mca', b'archive test only')
            if extra is not None:
                z.writestr(extra,b'forbidden')
        return sha256(self.zip.read_bytes()).hexdigest()

    def test_fresh_world_and_verified_marker(self):
        digest=self.fixture()
        target=stage(self.zip,self.run,'1'*40,digest)
        self.assertEqual(target, self.run/'saves'/WORLD)
        self.assertTrue((target/'region'/'r.-2.1.mca').is_file())
        self.assertIn(digest,(self.run/'origins-visual-source.properties').read_text())
        with self.assertRaises(FileExistsError):
            stage(self.zip,self.run,'1'*40,digest)

    def test_digest_and_archive_traversal_or_player_state_refused(self):
        self.fixture()
        with self.assertRaises(ValueError):
            stage(self.zip,self.run,'1'*40,'2'*64)
        self.assertFalse(self.run.exists())
        for extra in (SCOPE+'../outside', SCOPE+'playerdata/p.dat', '../root',
                      SCOPE+'special.jar', SCOPE+'datapacks/game.zip'):
            with self.subTest(extra=extra):
                digest=self.fixture(extra)
                with self.assertRaises(ValueError):
                    stage(self.zip,self.run,'1'*40,digest)
                self.assertFalse(self.run.exists())
