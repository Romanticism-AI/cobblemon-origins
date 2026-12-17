"""Synthetic image checks only. Exercises verifier, not Minecraft rendering."""
import json
from pathlib import Path
import tempfile
import unittest

from PIL import Image

from check_capture import HEIGHT, POSES, WIDTH, inspect, sha


class CaptureContract(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.out = Path(temp.name)
        self.revision = 'a' * 40
        self.archive = 'b' * 64
        self.proof = {
            'schema': 'origins/client-visual-capture/1', 'revision': self.revision,
            'terrainArchiveSha256': self.archive, 'minecraft': '1.21.1',
            'worldMode': 'local-integrated-no-lan', 'activeHud': False, 'renderer': 'llvmpipe (fixture)',
            'frames': {},
        }
        for i, (file, pose) in enumerate(POSES.items()):
            image = Image.new('RGB', (64, 36))
            image.putdata([((x*19+y*4+i*70) % 255, (x*3+y*8) % 255, (x+i*17*y) % 255)
                           for y in range(36) for x in range(64)])
            image.resize((WIDTH, HEIGHT), Image.Resampling.NEAREST).save(self.out / file)
            self.proof['frames'][file] = {
                'camera': list(pose), 'width': WIDTH, 'height': HEIGHT, 'sixCalciteFloors': True,
                'twelveClearCells': True, 'readyAfterRenderedFrames': 10,
                'sha256': sha((self.out / file).read_bytes()),
            }

    def verify(self):
        (self.out / 'capture.json').write_text(json.dumps(self.proof))
        return inspect(self.out, self.revision, self.archive)

    def test_contract_pass_does_not_claim_native_auth_or_aesthetics(self):
        result = self.verify()
        self.assertTrue(result['receiptAndPixelChecksPassed'])
        self.assertFalse(result['authenticatedGameplayTested'])
        self.assertFalse(result['aestheticQualityApproved'])

    def test_mutated_png_rejected(self):
        with (self.out / 'gantry-west.png').open('ab') as f:
            f.write(b'mutation')
        with self.assertRaisesRegex(ValueError, 'digest'):
            self.verify()

    def test_blank_and_duplicate_frames_rejected_even_if_valid_png(self):
        p = self.out / 'gantry-west.png'
        Image.new('RGB', (WIDTH, HEIGHT), 'white').save(p)
        self.proof['frames'][p.name]['sha256'] = sha(p.read_bytes())
        with self.assertRaisesRegex(ValueError, 'empty'):
            self.verify()
        p.write_bytes((self.out / 'gantry-east.png').read_bytes())
        self.proof['frames'][p.name]['sha256'] = sha(p.read_bytes())
        with self.assertRaisesRegex(ValueError, 'same view'):
            self.verify()

    def test_wrong_pose_or_source_fails_even_if_pixels_are_valid(self):
        self.proof['frames']['gantry-east.png']['camera'][0] -= 1
        with self.assertRaisesRegex(ValueError, 'Unexpected Gantry'):
            self.verify()
        self.proof['terrainArchiveSha256'] = 'e' * 64
        with self.assertRaisesRegex(ValueError, 'Wrong source'):
            self.verify()


if __name__ == '__main__':
    unittest.main()
