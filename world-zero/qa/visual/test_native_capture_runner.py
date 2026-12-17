"""Executor and refusal tests. No fixtures in this test can be visual evidence."""
from hashlib import sha256
from pathlib import Path
import subprocess
from tempfile import TemporaryDirectory
from unittest import TestCase, mock
from zipfile import ZipFile

import run_native_capture as capture
from stage_visual_save import SCOPE


class Runner(TestCase):
    def setUp(self):
        tmp=TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root=Path(tmp.name)
        self.archive=self.root/'test-archive.zip'
        self.output=self.root/'fixture-output'
        self.gradle=self.root/'mock-gradle'
        self.gradle.touch(mode=0o700)
        with ZipFile(self.archive,'w') as z:
            z.writestr(SCOPE+'level.dat',b'not a Minecraft world, fixture only')
            z.writestr(SCOPE+'region/r.-2.1.mca',b'parser fixture only')
        self.digest=sha256(self.archive.read_bytes()).hexdigest()

    def test_plan_and_refusal_without_explicit_host_confirmation(self):
        self.assertFalse(capture.plan()['nativeLaunchPerformed'])
        with self.assertRaisesRegex(ValueError,'requires an explicit'):
            capture.run(self.archive,self.output,'1'*40,self.digest,self.gradle,90,confirmation=None)
        self.assertFalse(self.output.exists())

    def test_mock_success_without_real_frames_is_not_a_visual_receipt(self):
        calls=[]
        def fake(args,*,cwd,env,log,seconds):
            calls.append((args,cwd,env,seconds))
            if '--version' in args:
                log.write_text('Gradle 8.12\n')
            else:
                log.write_text('mock only; no Minecraft process')
                candidate=cwd.parent/'glx.txt'
                candidate.write_text('OpenGL renderer string: llvmpipe (mock; no display)\n')
                assert (cwd/'run'/'saves'/'ORIGINS-Visual-QA'/'level.dat').is_file()
                (cwd/'run'/'capture-results').mkdir()
            return 0
        with mock.patch('run_native_capture.shutil.which',return_value='/test/mock-tool'),              mock.patch.dict('os.environ',{'GITHUB_TOKEN':'fixture-secret','JAVA_TOOL_OPTIONS':'-Dattacker=true'}):
            with self.assertRaisesRegex(ValueError,'capture.json'):
                capture.run(self.archive,self.output,'1'*40,self.digest,self.gradle,90,
                            confirmation=capture.CONFIRMATION,runner=fake)
        self.assertEqual(len(calls),2)
        self.assertIn(capture.SCREEN,calls[1][0])
        self.assertEqual(calls[1][-1],90)
        self.assertEqual(calls[1][2]['GALLIUM_DRIVER'],'llvmpipe')
        self.assertNotIn('GITHUB_TOKEN',calls[1][2])
        self.assertNotIn('JAVA_TOOL_OPTIONS',calls[1][2])
        self.assertFalse(list(self.output.rglob('capture-audit.json')))

    def test_real_process_timeout_without_minecraft(self):
        log=self.root/'timeout.log'
        with self.assertRaises(subprocess.TimeoutExpired):
            capture.bounded_process(['/bin/sh','-c','sleep 30'],cwd=self.root,
                                    env={'PATH':'/usr/bin:/bin'},log=log,seconds=.06)
        self.assertTrue(log.is_file())
