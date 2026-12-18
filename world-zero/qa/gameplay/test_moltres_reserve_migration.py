from pathlib import Path
from tempfile import TemporaryDirectory
from hashlib import sha256
import importlib.util
import sys
import unittest

D=Path(__file__).resolve().parent
spec=importlib.util.spec_from_file_location('migration',D/'build_moltres_reserve_migration.py')
m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m)
SOURCE=Path(sys.argv.pop(1)); DOCTOR=Path(sys.argv.pop(1))
ART=Path(sys.argv.pop(1))
ARGS=(SOURCE,ART/'moltres-reserve-OFF.zip',ART/'native-receipt.json')

class Migration(unittest.TestCase):
    def test_repeat_and_keep_source(self):
        with TemporaryDirectory() as tmp:
            t=Path(tmp)
            proof=m.build(*ARGS,t/'again.zip',t/'receipt.json',DOCTOR)
            self.assertEqual((t/'again.zip').read_bytes(),(ART/'moltres-migration-candidate.zip').read_bytes())
            self.assertEqual(sha256(SOURCE.read_bytes()).hexdigest(),m.BASE)
            self.assertEqual(proof['region_count_byte_identical'],42)
            self.assertFalse(proof['candidate_runtime_launched'])
            with self.assertRaises(ValueError):m.build(*ARGS,t/'again.zip',t/'new.json',DOCTOR)

    def test_refuse_altered_inputs_without_artifacts(self):
        with TemporaryDirectory() as tmp:
            t=Path(tmp)
            for i in range(3):
                bad=t/f'bad{i}'
                bad.write_bytes(ARGS[i].read_bytes()+b'\x01')
                args=list(ARGS);args[i]=bad
                with self.assertRaises(ValueError):m.build(*args,t/'out.zip',t/'out.json',DOCTOR)
                self.assertFalse((t/'out.zip').exists())
                self.assertFalse((t/'out.json').exists())

if __name__=='__main__':unittest.main()
