from pathlib import Path
from tempfile import TemporaryDirectory
from zipfile import ZipFile
import os,unittest
from reconstruct_drop import reconstruct,ARCHIVE
from merge import merge,MANIFEST,ATLAS
KEYS=('ORIGINS_CATALOG','ORIGINS_STOCK_CLIENT','ORIGINS_COMBINED223','ORIGINS_BASIC_WEAR_RES','ORIGINS_BASIC_WEAR_DATA','ORIGINS_PILOT_WEAR')
@unittest.skipUnless(all(os.getenv(k)for k in KEYS),'exact independent inputs required')
class Review(unittest.TestCase):
 def test_exact_drop_recovery_whole_pack_and_no_collisions(self):
  c,client,a,br,bd,p=(Path(os.environ[k]) for k in KEYS)
  with TemporaryDirectory() as td:
   t=Path(td);d=t/'drop.zip';self.assertEqual(reconstruct(c,client,d),ARCHIVE);x=t/'a.zip';y=t/'b.zip';z=t/'full.zip';data=t/'data.zip';proc=merge(a,d,x);self.assertEqual(proc,merge(a,d,y));self.assertEqual(x.read_bytes(),y.read_bytes());full=merge(a,d,z,br,bd,p,data);self.assertEqual(full['selectedInventoryRoutes'],376);self.assertEqual(full['globallyDisjointThresholdCount'],762);self.assertEqual(full['uvAudit']['explicitNondegenerateUVFaces'],13716);self.assertEqual(full['wearableReview']['patternCandidates'],11);self.assertFalse(full['mounted'])
   with ZipFile(a) as sig,ZipFile(d) as drops,ZipFile(x) as items,ZipFile(z) as allart:
    for source in (sig,drops):
     for n in source.namelist():
      if n!='pack.mcmeta':self.assertEqual(source.read(n),items.read(n),n);self.assertEqual(source.read(n),allart.read(n),n)
    for n in items.namelist():
     if n not in ('pack.mcmeta',MANIFEST):self.assertEqual(items.read(n),allart.read(n),n)
    self.assertIn(ATLAS,allart.namelist());self.assertNotIn(ATLAS,items.namelist())
   bad=t/'bad';bad.write_bytes(b'bad')
   with self.assertRaisesRegex(ValueError,'exact review pack'):merge(a,bad,t/'bad.zip')
if __name__=='__main__':unittest.main()
