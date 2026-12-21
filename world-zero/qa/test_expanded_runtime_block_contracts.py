from argparse import Namespace
from io import BytesIO
from pathlib import Path
from tempfile import TemporaryDirectory
from zipfile import ZipFile
import json,unittest
from audit_expanded_runtime_block_contracts import extract,truth,TAG,TAGFILE,PASSABLE

def packed(entries):
    buf=BytesIO()
    with ZipFile(buf,'w') as z:
        for k,v in entries.items():z.writestr(k,v)
    return buf.getvalue()

class FixedContractTest(unittest.TestCase):
    def test_truth_distinguishes_unknown(self):
        for kind,expect in [('if',True),('unless',False)]:
            self.assertEqual(truth(kind,'minecraft:tuff','minecraft:tuff'),expect)
            self.assertEqual(truth(kind,'minecraft:tuff','minecraft:air'),not expect)
            self.assertEqual(truth(kind,TAG,'minecraft:cave_air'),expect)
            self.assertIsNone(truth(kind,'minecraft:air',None))
            self.assertIsNone(truth(kind,TAG,None))
    def fixture(self,extra=''):
        cmds='execute if block 1 2 3 minecraft:tuff unless block -1 9 3 #origins_iceglass_optics:passable run return 0\nexecute if block ~ ~-1 ~ minecraft:air run return 1\n'+extra
        tag=json.dumps({'values':sorted(PASSABLE)})
        return {f'datapacks/p{i}.zip':packed({**({'data/x/function/check.mcfunction':cmds,TAGFILE:tag} if i==0 else {'pack.mcmeta':'{}'})}) for i in range(18)}
    def test_exact_absolute_and_relative(self):
        with TemporaryDirectory() as d:
            p=Path(d)/'r.zip';p.write_bytes(packed(self.fixture()))
            fixed,relative=extract(p)
            self.assertEqual(len(fixed),2)
            self.assertEqual(len(relative),1)
            self.assertIn(('unless',(-1,9,3),TAG),fixed)
    def test_unreviewed_tag_or_absolute_state_rejected(self):
        with TemporaryDirectory() as d:
            p=Path(d)/'r.zip';p.write_bytes(packed(self.fixture('execute if block 1 2 3 #minecraft:logs run return 0\n')))
            with self.assertRaisesRegex(ValueError,'unsupported absolute'):extract(p)
            p.write_bytes(packed(self.fixture('execute if block 1 2 3 minecraft:oak_log[axis=y] run return 0\n')))
            with self.assertRaisesRegex(ValueError,'unsupported absolute'):extract(p)

if __name__=='__main__':unittest.main()
