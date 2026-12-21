from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase,main
from zipfile import ZipFile
import os
from verify_late_stage_installation import audit,WORLD
class Tests(TestCase):
    def test_exact_extraction_and_unsafe_changes(self):
        stage=os.getenv('ORIGINS_LATE_STAGE')
        if not stage:self.skipTest('exact stage archive required')
        stage=Path(stage)
        with TemporaryDirectory() as td:
            root=Path(td).resolve()/'world';root.mkdir()
            with ZipFile(stage) as z:
                for k in z.namelist():
                    if k.startswith(WORLD):
                        p=root/k.removeprefix(WORLD);p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes(z.read(k))
            proof=audit(stage,root);self.assertEqual(proof['exactFiles'],87);self.assertFalse(proof['runtimeApproval'])
            extra=root/'session.lock';extra.write_bytes(b'');self.assertRaises(ValueError,audit,stage,root);extra.unlink()
            f=next((root/'datapacks').iterdir());data=f.read_bytes();f.write_bytes(data+b'bad')
            self.assertRaises(ValueError,audit,stage,root);f.write_bytes(data)
            alias=Path(td)/'alias';os.link(f,alias);self.assertRaises(ValueError,audit,stage,root);alias.unlink()
            f.unlink();f.symlink_to(stage);self.assertRaises(ValueError,audit,stage,root)
    def test_wrong_stage_before_world(self):
        with TemporaryDirectory() as td:
            p=Path(td)/'wrong.zip';p.write_bytes(b'wrong')
            with self.assertRaises(ValueError):audit(p,Path(td).resolve())
if __name__=='__main__':main()
