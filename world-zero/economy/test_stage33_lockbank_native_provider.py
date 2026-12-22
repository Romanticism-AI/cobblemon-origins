from stage33_lockbank_native_provider import *
import os,unittest
class Test(unittest.TestCase):
 def test_no_legacy_or_item_authority(self):
  p=os.getenv('ORIGINS_STAGE33_LOCKBANK_LEGACY')
  if not p:self.skipTest('exact historical Lockbank member required')
  raw=Path(p).read_bytes();pack,proof=build(raw);self.assertEqual(h(pack),'53af1df2de6c00f7a58a43f54f3c2522ce0c12c64e9c1ee9870f30cd8857250b');self.assertEqual(build(raw)[0],pack)
  with ZipFile(BytesIO(pack)) as z:
   self.assertEqual(len(z.namelist()),7);tick=z.read(P+'tick.mcfunction');load=z.read(P+'load.mcfunction')
   self.assertNotIn(b'#build',tick);self.assertNotIn(b'owzc',tick);self.assertIn(b'#armed owln_gate 0',load);self.assertIn(b'#native_host owln_host 0',load)
   self.assertFalse(any(b'give @s' in z.read(n) or b'item replace' in z.read(n) for n in z.namelist() if n.endswith('.mcfunction')))
 def test_wrong_source_refuses(self):
  with self.assertRaises(ValueError):build(b'')
if __name__=='__main__':unittest.main()
