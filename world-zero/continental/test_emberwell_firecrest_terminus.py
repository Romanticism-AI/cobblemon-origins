from contextlib import redirect_stdout
from hashlib import sha256
from io import StringIO
import json
import os
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from zipfile import ZipFile

from emberwell_firecrest_terminus import build, EXACT, REGION


class EmberwellTerminalPlinth(unittest.TestCase):
    def test_votive_plinth_has_one_terminal_row_and_three_discrete_materials(self):
        self.assertEqual(len(EXACT),45)
        self.assertEqual({z for _,_,z in EXACT},{692})
        self.assertEqual({mat for mat in EXACT.values()},{'basalt','blackstone','polished_tuff'})

    def test_foreign_source_never_creates_a_world_or_output(self):
        with TemporaryDirectory() as d:
            root=Path(d)
            fake=root/'wrong.zip';fake.write_bytes(b'not the signed Emberwell court')
            out=root/'never'
            with self.assertRaisesRegex(ValueError,'exact Twelve or Broad'):
                build(fake,out)
            self.assertFalse(out.exists())

    @unittest.skipUnless(os.environ.get('ORIGINS_EMBERWELL_TERMINUS_BROAD'),'exact Broad geometry required')
    def test_rebuilds_exact_private_output_and_safe_pad(self):
        base=Path(os.environ['ORIGINS_EMBERWELL_TERMINUS_BROAD'])
        with TemporaryDirectory() as d,redirect_stdout(StringIO()):
            out=Path(d)/'study'
            build(base,out)
            pack=out/'Emberwell-Act-of-Arrival-OFF.zip'
            self.assertEqual(sha256(pack.read_bytes()).hexdigest(),
                             '04aa2808dd4ac985ab16a2f616a667ebe4778831154a0d2942edde9e2b2639d6')
            with ZipFile(pack) as z:
                self.assertEqual(set(z.namelist()),{REGION,'Emberwell-Terminus-Proof.json'})
                proof=json.loads(z.read('Emberwell-Terminus-Proof.json'))
                self.assertEqual(proof['identicalReachableDistances'],37202)
                self.assertIs(proof['firecrestHeadWingRaysUnchanged'],True)
                self.assertIs(proof['arrival5x5And100Air'],True)
                self.assertIs(proof['northExitRevealed'],False)
                self.assertIs(proof['gameServerStarted'],False)


if __name__=='__main__':
    unittest.main()
