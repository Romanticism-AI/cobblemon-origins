import os,unittest,tempfile,sys
from pathlib import Path
from zipfile import ZipFile
from verify_final_physical_installation import audit,read_exact,WORLD
from hashlib import sha256
class Tests(unittest.TestCase):
    def test_descriptor_file_refusal(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/'f';p.write_bytes(b'x');h=sha256(b'x').hexdigest();read_exact(p,h)
            with self.assertRaises(ValueError):read_exact(p,'a'*64)
            q=Path(d)/'symlink';q.symlink_to(p)
            with self.assertRaises(ValueError):read_exact(q,h)
            q.unlink();os.link(p,q)
            with self.assertRaises(ValueError):read_exact(p,h)
    def test_exact_stage_extraction_and_mutations(self):
        s=os.getenv('ORIGINS_STAGE33_ARCHIVE')
        if not s:self.skipTest('exact stage33 archive required')
        stage=Path(s)
        with tempfile.TemporaryDirectory() as d,ZipFile(stage) as z:
            root=Path(d)/'world';root.mkdir();(root/'region').mkdir();(root/'datapacks').mkdir()
            for k in z.namelist():
                if k.startswith(WORLD):(root/k.removeprefix(WORLD)).write_bytes(z.read(k))
            r=audit(stage,root);self.assertEqual(r['exactFiles'],89);self.assertFalse(r['runtimeApproval'])
            extra=root/'session.lock';extra.write_bytes(b'x')
            with self.assertRaises(ValueError):audit(stage,root)
            extra.unlink();p=root/'level.dat';old=p.read_bytes();p.write_bytes(old+b'x')
            with self.assertRaises(ValueError):audit(stage,root)
if __name__=='__main__':unittest.main()
