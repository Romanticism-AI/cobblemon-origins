import unittest
from unittest.mock import patch
from tempfile import TemporaryDirectory
from pathlib import Path
from zipfile import ZipFile
from reconcile_landscape_history import reconcile,BASE,HISTORY,COMBINED
from reconcile_landscape_history import plan,reconcile_region,decoded,chunk_nbt,records,chunk_key,SECTOR
from galespine_lee_spall import write_region


def fixture(voxels):
    raw=bytes(2*SECTOR)
    chunks={}
    for (x,y,z),m in voxels.items():
        chunks.setdefault((x//16,z//16),{})[x%16,y,z%16]='minecraft:'+m
    for (cx,cz),cells in sorted(chunks.items()):
        raw=write_region(raw,records(raw),chunk_key(cx,cz),chunk_nbt(cx,cz,cells,persistent_spruce=True,wetland_plants=True))
    return raw


class HistoricalMerge(unittest.TestCase):
    def setUp(self):
        self.base={(0,70,0):'stone',(2,70,0):'stone',(17,70,0):'stone'}
        self.history=self.base|{(1,70,0):'tuff',(17,71,0):'spruce_leaves'}
        self.candidate=self.base|{(2,71,0):'fern',(3,70,0):'moss_block'}

    def test_disjoint_columns_within_same_chunk_preserve_history(self):
        a,b,c=map(fixture,(self.base,self.history,self.candidate))
        out,ncols,nchunks,conflicts=reconcile_region(a,b,c,0,0)
        self.assertEqual((ncols,nchunks,conflicts),(2,1,[]))
        self.assertEqual(decoded(out,0,0,plants=True)[1],self.history|self.candidate)
        self.assertEqual(records(out)[1],records(b)[1])

    def test_different_edits_same_column_fail_even_with_disjoint_y(self):
        a,b=map(fixture,(self.base,self.history))
        c=fixture(self.base|{(1,72,0):'stone'})
        out,_,_,conflicts=reconcile_region(a,b,c,0,0)
        self.assertEqual(out,b)
        self.assertEqual(conflicts,[(1,0)])

    def test_exact_same_change_retains_byte_identity(self):
        a,b=map(fixture,(self.base,self.history))
        self.assertEqual(reconcile_region(a,b,b,0,0),(b,0,0,[]))

    def test_unchanged_candidate_region_keeps_history(self):
        a,b=map(fixture,(self.base,self.history))
        self.assertEqual(reconcile_region(a,b,a,0,0),(b,0,0,[]))

    def test_changed_candidate_deletes_only_target_column(self):
        candidate=dict(self.base);del candidate[2,70,0]
        a,b,c=map(fixture,(self.base,self.history,candidate))
        out,_,_,conflicts=reconcile_region(a,b,c,0,0)
        expect=dict(self.history);del expect[2,70,0]
        self.assertEqual(conflicts,[])
        self.assertEqual(decoded(out,0,0,plants=True)[1],expect)

    def test_full_conflict_refuses_archive_and_unchanged_regions_are_retained(self):
        a,b,c=map(fixture,(self.base,self.history,self.candidate))
        names=['region/r.0.0.mca','region/r.1.0.mca']
        # Isolate archive orchestration with known actual generated MCA bytes.
        # Second region is an empty but well-formed native region.
        empty=bytes(2*SECTOR)
        sources={BASE:{names[0]:a,names[1]:empty},HISTORY:{names[0]:b,names[1]:empty},COMBINED:{names[0]:c,names[1]:empty}}
        with TemporaryDirectory() as work,patch('reconcile_landscape_history.regions',side_effect=lambda p,pin:sources[pin]),patch('reconcile_landscape_history.candidate_pin',return_value=COMBINED):
            out=Path(work)/'merged.zip'
            result=reconcile(None,None,None,out)
            self.assertTrue(result['written'])
            with ZipFile(out) as z:
                self.assertEqual(z.read(names[1]),empty)
                self.assertEqual(decoded(z.read(names[0]),0,0,plants=True)[1],self.history|self.candidate)
            # Existing outputs cannot be replaced.
            exact=out.read_bytes()
            with self.assertRaises(ValueError):reconcile(None,None,None,out)
            self.assertEqual(exact,out.read_bytes())
            sources[COMBINED][names[0]]=fixture(self.base|{(1,72,0):'stone'})
            second=Path(work)/'blocked.zip'
            refused=reconcile(None,None,None,second)
            self.assertFalse(refused['written'])
            self.assertEqual(refused['conflicts'][names[0]]['count'],1)
            self.assertFalse(second.exists())
    def test_base_unchanged_history_can_use_exact_candidate(self):
        a,c=map(fixture,(self.base,self.candidate))
        out,_,_,conflicts=reconcile_region(a,a,c,0,0)
        self.assertEqual(out,c)
        self.assertEqual(conflicts,[])


if __name__=='__main__':unittest.main()
