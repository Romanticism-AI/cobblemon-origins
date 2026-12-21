import os,unittest
from pathlib import Path
from io import BytesIO
from zipfile import ZipFile
from offline_anvil import chunk_nbt,parse_chunk,decode_words,NBT
import author_regional_cook_footprints as m
import audit_regional_cook_footprint_guard_delta as guard
from verify_regional_cook_footprint_routes import CANDIDATE,SAFE

class CookCodec(unittest.TestCase):
    def test_optin_mushroom_nonblocking_podzol_explicit(self):
        cells={(0,64,0):'minecraft:podzol',(0,65,0):'minecraft:brown_mushroom'}
        with self.assertRaises(ValueError):chunk_nbt(0,0,cells)
        raw=chunk_nbt(0,0,cells,cook_plants=True)
        with self.assertRaises(ValueError):parse_chunk(raw,0,0)
        self.assertEqual(parse_chunk(raw,0,0,cook_plants=True),cells)
        n=NBT(raw).root();states=n['sections'][0]['block_states']['palette'];podzol=next(x for x in states if x['Name']=='minecraft:podzol');self.assertEqual(podzol['Properties'],{'snowy':'false'})
        self.assertEqual(decode_words(n['Heightmaps']['WORLD_SURFACE'],9,256)[0],130)
        for k in ('MOTION_BLOCKING','MOTION_BLOCKING_NO_LEAVES','OCEAN_FLOOR'):self.assertEqual(decode_words(n['Heightmaps'][k],9,256)[0],129)
        with self.assertRaises(ValueError):parse_chunk(raw.replace(b'false',b'wrong'),0,0,cook_plants=True)

    def test_old_default_bytes_unchanged_with_empty_optin(self):
        cells={(2,30,2):'minecraft:stone'}
        self.assertEqual(chunk_nbt(0,0,cells),chunk_nbt(0,0,cells,cook_plants=True))

class ExactFootprints(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        names=('SOURCE','PROGRESSION','REVIEW','CANDIDATE')
        if not all(os.getenv('ORIGINS_COOK_FOOTPRINT_'+n) for n in names):raise unittest.SkipTest('requires exact physical candidate and predecessors')
        cls.paths=tuple(Path(os.environ['ORIGINS_COOK_FOOTPRINT_'+n]) for n in names)
        cls.raw,cls.proof=m.build(*(p.read_bytes() for p in cls.paths[:3]))

    def test_exact_additive_physical_output(self):
        self.assertEqual(m.expansion.h(self.raw),CANDIDATE);self.assertEqual(self.raw,self.paths[3].read_bytes());self.assertEqual(self.proof['addedDryBlocks'],14)
        self.assertEqual(self.proof['oldOccupiedBlocksChanged'],0);self.assertEqual(len(self.proof['touchedChunks']),7);self.assertEqual(self.proof['unchangedRegions'],52)
        self.assertEqual(self.proof['localRoutes']['2']['protectedDistancePairsUnchanged'],49);self.assertEqual(self.proof['localRoutes']['3']['protectedDistancePairsUnchanged'],64)
        self.assertFalse(self.proof['mountAuthorized'])

    def test_actual_expected_guard_changes_only(self):
        proof=guard.audit(self.paths[2],self.paths[0],self.paths[3]);self.assertEqual(proof['status'],{'exact':1440,'intentional':42});self.assertEqual(proof['changedOccurrences'],56)
        self.assertEqual(proof['unrelatedConditionsAltered'],0);self.assertFalse(proof['runtimeActivated'])

    def test_safe_subset_separate_and_unarmed(self):
        safe=os.getenv('ORIGINS_COOK_FOOTPRINT_SAFE')
        if not safe:self.skipTest('exact safe subset archive required')
        raw,proof=m.build(*(p.read_bytes() for p in self.paths[:3]),safe_subset=True)
        self.assertEqual(m.expansion.h(raw),SAFE);self.assertEqual(raw,Path(safe).read_bytes());self.assertEqual(proof['blockedSites'],['cinder_road'])
        self.assertEqual(proof['addedDryBlocks'],12);self.assertFalse(proof['allSevenRuntimeArmGeometrySatisfied'])
        observed=guard.audit(self.paths[2],self.paths[0],Path(safe));self.assertEqual(observed['status'],{'exact':1446,'intentional':36})

    def test_changed_source_fails_before_voxel_edit(self):
        with self.assertRaises(ValueError):m.build(self.paths[0].read_bytes()+b'\x00',self.paths[1].read_bytes(),self.paths[2].read_bytes())

if __name__=='__main__':unittest.main()
