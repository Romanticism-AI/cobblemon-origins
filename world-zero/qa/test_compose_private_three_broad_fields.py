from pathlib import Path
import tempfile
import unittest

from compose_private_three_broad_fields import FIELDS, diff_chunk, read, exact_proof, BASE


class ThreeBroadExact(unittest.TestCase):
    def test_unchanged_source_and_explicit_territorial_ownership(self):
        old={(0,1,0):'stone'}
        new={**old,(1,1,0):'tuff',(1,2,0):'andesite'}
        allowed={(2,-3):(2,)+(0,)*15}
        self.assertEqual(diff_chunk(old,new,2,-3,allowed),(1,2))
        for altered,ownership in (({**new,(0,2,0):'tuff'},allowed),({**new,(0,1,0):'tuff'},allowed),
                                  ({(1,1,0):'tuff'},allowed),(new,{}),(new,{(2,-3):(4,)+(0,)*15})):
            with self.subTest(altered=altered,ownership=ownership),self.assertRaises(ValueError):
                diff_chunk(old,altered,2,-3,ownership)

    def test_top_level_receipt_claim_is_not_an_artifact_pin(self):
        with tempfile.TemporaryDirectory() as d:
            purported=Path(d)/FIELDS[1].proof
            purported.write_text('{"terrain":"'+BASE+'","candidateRegion":"'+FIELDS[1].new+'"}')
            with self.assertRaisesRegex(ValueError,'unreviewed top-level SHA-256'):
                read(purported,FIELDS[1].artifact,'proof-only')
            link=Path(d)/'link'
            link.symlink_to(purported)
            with self.assertRaisesRegex(ValueError,'regular explicit reviewed file'):
                read(link,FIELDS[1].artifact,'symlink')

    def test_fulgar_water_or_runtime_is_not_the_dry_proof(self):
        f=FIELDS[1]
        p=dict(terrain=BASE,oldRegion=f.old,candidateRegion=f.new,newColumns=f.columns,newDryBlocks=f.voxels,
               oldOccupiedColumnsEdited=0,noDefault=True,gameStarted=False,registered=False,nativeWaterApplied=False)
        exact_proof(p,f)
        for name,value in (('nativeWaterApplied',True),('registered',True),('oldOccupiedColumnsEdited',1),
                           ('terrain','foreign'),('newDryBlocks',f.voxels+1)):
            with self.subTest(name=name), self.assertRaises(ValueError):
                exact_proof({**p,name:value},f)
