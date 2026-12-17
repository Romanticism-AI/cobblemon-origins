from hashlib import sha256
from tempfile import TemporaryDirectory
from pathlib import Path
import unittest
from unittest.mock import patch

import run_reedglass_headless as runner


class BootstrapCacheTest(unittest.TestCase):
    def setUp(self):
        temp=TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        root=Path(temp.name)
        self.original=root/'substrate'
        self.output=root/'fresh'
        self.output.mkdir()
        self.source=self.original/'.fabric/server'
        self.source.mkdir(parents=True)
        self.jar_bytes={'server.jar':b'disposable server fixture','loader.jar':b'launcher fixture'}
        self.pins={file:sha256(data).hexdigest() for file,data in self.jar_bytes.items()}

    def test_absent_uses_the_normal_installer_path(self):
        with patch.object(runner,'BOOTSTRAP_CACHE',self.pins):
            self.assertFalse(runner.stage_bootstrap_cache(self.original,self.output))
        self.assertFalse((self.output/'.fabric').exists())

    def test_only_the_exact_pair_is_materialized(self):
        for name,data in self.jar_bytes.items():
            (self.source/name).write_bytes(data)
        (self.source/'other-cache').write_bytes(b'not a launch dependency')
        with patch.object(runner,'BOOTSTRAP_CACHE',self.pins):
            self.assertTrue(runner.stage_bootstrap_cache(self.original,self.output))
        loaded=self.output/'.fabric/server'
        self.assertEqual({item.name:item.read_bytes() for item in loaded.iterdir()},self.jar_bytes)

    def test_partial_mismatched_pair_never_stages(self):
        (self.source/'server.jar').write_bytes(self.jar_bytes['server.jar'])
        with patch.object(runner,'BOOTSTRAP_CACHE',self.pins):
            with self.assertRaisesRegex(ValueError,'Incomplete'):
                runner.stage_bootstrap_cache(self.original,self.output)
            (self.source/'loader.jar').write_bytes(b'edited')
            with self.assertRaises(ValueError):
                runner.stage_bootstrap_cache(self.original,self.output)
        self.assertFalse((self.output/'.fabric').exists())

    def test_cache_redirection_refused(self):
        (self.source/'server.jar').symlink_to(self.output/'other')
        with patch.object(runner,'BOOTSTRAP_CACHE',self.pins):
            with self.assertRaisesRegex(ValueError,'Incomplete'):
                runner.stage_bootstrap_cache(self.original,self.output)
