from io import BytesIO
from pathlib import Path
from zipfile import ZipFile
import os,unittest
from build_integrated_alpha_candidate import build,EXPECTED,digest

class IntegratedCandidate(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        files=[os.environ.get(n) for n in ('ORIGINS_STANDARD_RUNTIME','ORIGINS_SCOPED_RUNTIME','ORIGINS_HISTORICAL_SHORE_COOK')]
        if not any(files):raise unittest.SkipTest('Requires exact three scoped input archives')
        if not all(files):raise ValueError('No partial input qualification')
        cls.inputs=tuple(Path(f).read_bytes() for f in files)
    def test_single_set_exact_no_conflicting_functions(self):
        packs,report=build(*self.inputs)
        self.assertEqual(len(packs),19)
        self.assertEqual({n:digest(packs[n]) for n in EXPECTED},EXPECTED)
        with ZipFile(BytesIO(self.inputs[1])) as old:
            for name,data in packs.items():
                if name not in EXPECTED:self.assertEqual(data,old.read('datapacks/'+name))
        self.assertFalse(report['nativeRuntimeActivated'] or report['authenticatedCombatVerified'] or report['nativeProfessionXpVerified'])
        self.assertEqual(report['exactPacks'],build(*self.inputs)[1]['exactPacks'])
    def test_stale_input_refused(self):
        for i in range(3):
            bad=list(self.inputs);bad[i]+=b'\n'
            with self.assertRaises(ValueError):build(*bad)
if __name__=='__main__':unittest.main()
