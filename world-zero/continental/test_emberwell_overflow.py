from hashlib import sha256
import json
import os
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase
from zipfile import ZipFile

from emberwell_overflow import A,B,EAST,WEST,LOW,LEDGE,REGION,WORLD,core,export,line,read


class EmberwellOverflow(TestCase):
    def test_irregular_loop_signed_paths(self):
        mask=core()
        self.assertGreater(len(mask),14500)
        xx=[x for x,z in mask]; zz=[z for x,z in mask]
        self.assertLess(len(mask)/((max(xx)-min(xx)+1)*(max(zz)-min(zz)+1)),.75)
        a,b=map(line,(LOW,LEDGE))
        self.assertEqual((a[0],a[-1],b[0],b[-1]),(A,B,A,B))
        self.assertFalse({r[::2] for r in a[6:-6]}&{r[::2] for r in b[6:-6]})

    def test_changed_source_cannot_produce_a_candidate(self):
        with TemporaryDirectory() as folder:
            folder=Path(folder)
            wrong=folder/'wrong.zip'
            with ZipFile(wrong,'x') as z:z.writestr(WORLD+'/'+REGION,b'not an authorized region')
            with self.assertRaisesRegex(ValueError,'source bytes differ'):
                export(wrong,folder/'mask-not-read',folder/'never-create')
            self.assertFalse((folder/'never-create').exists())

    def test_original_native_blocks_and_two_old_contacts_remain(self):
        a=os.environ.get('ORIGINS_OUTWASH_DRY_PARENT')
        b=os.environ.get('ORIGINS_OUTWASH_CANDIDATE')
        if not a or not b:self.skipTest('provide exact private terrain inputs')
        with ZipFile(a) as f:before=f.read(WORLD+'/'+REGION)
        with ZipFile(b) as f:
            out=f.read(REGION);proof=json.loads(f.read('Cistern-Outwash-Proof.json'))
        self.assertEqual(sha256(out).hexdigest(),proof['candidateRegion'])
        before_packets,old=read(before)
        after_packets,new=read(out)
        self.assertTrue(all(new.get(k)==v for k,v in old.items()))
        self.assertEqual(len(new)-len(old),92677)
        self.assertEqual(sum(after_packets[k]==v for k,v in before_packets.items()),124)
        self.assertEqual(proof['trailLengths'],[60,59,180,384])
        self.assertEqual(proof['originalFootContacts'],[list(EAST),list(WEST)])
        for x,y,z in (EAST,WEST):
            self.assertEqual(old[x,y-1,z],new[x,y-1,z])
            self.assertTrue(all((x,y+i,z) not in new for i in range(3)))
