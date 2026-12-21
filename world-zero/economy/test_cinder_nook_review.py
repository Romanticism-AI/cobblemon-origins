import json,os,unittest
from pathlib import Path
import compose_cinder_nook_review as c
import author_cinder_nook_footprint as f
from stormfern_usable_repair_reserve import read
from test_regional_cook_linked_commands import Interpreter
from regional_cook_conservation_model import RULES

class CinderNook(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        names=('BASE','EXPANSION','REVIEW','SAFE','MAP')
        if not all(os.getenv('ORIGINS_NOOK_'+n) for n in names):raise unittest.SkipTest('exact relocation artifacts required')
        cls.paths=tuple(Path(os.environ['ORIGINS_NOOK_'+n]) for n in names)
        cls.review,cls.proof=c.build(*(p.read_bytes() for p in cls.paths[:2]))

    def test_exact_coordinate_only_compiler_and_current_peer_bytes(self):
        self.assertEqual(self.review,self.paths[2].read_bytes());self.assertEqual(c.e.h(self.review),f.REVIEW)
        raw=self.paths[1].read_bytes();meta=json.loads(read(raw,c.NEW)[c.META]);evidence=meta['sourceEvidence']
        self.assertEqual(c.e.compile_expansion(evidence,relocated=True),raw)
        with self.assertRaises(ValueError):c.e.compile_expansion(evidence)
        old=read(self.paths[0].read_bytes(),c.BASE);new=read(self.review,f.REVIEW);previous=c.c.c.manifest(old)
        original=old[c.c.c.REVIEW+c.MEMBER];source=json.loads(read(original,c.OLD)[c.META])['sourceEvidence']
        self.assertEqual(c.e.compile_expansion(source),original)
        with self.assertRaises(ValueError):c.e.compile_expansion(source,relocated=True)
        self.assertEqual({k for k in previous if old[c.c.c.REVIEW+k]!=new[c.c.c.REVIEW+k]},{c.MEMBER})
        self.assertTrue(self.proof['cinderNookRelocation']['allLeaseAndPaidFunctionsByteIdentical'])

    def test_exact_native_geometry_and_degree_one_isomorphism(self):
        raw,proof=f.build(self.paths[3].read_bytes(),self.review)
        self.assertEqual(raw,self.paths[4].read_bytes());self.assertEqual(c.e.h(raw),'da082914d2df388e4997d63293037c849df42f477a9ed57218cf052b1850acc7')
        self.assertEqual(proof['totalCookSites'],7);self.assertTrue(proof['oldCinderRoadRemainsAir']);self.assertEqual(len(proof['nativeGraphIsomorphism']['nativeIncidentEdgesOld']),1)
        self.assertTrue(proof['nativeGraphIsomorphism']['allOtherVerticesAndAdjacencyPreserved']);self.assertFalse(proof['runtimeActivated'])

    def test_relocated_actual_fixed_guard_delta(self):
        import audit_regional_cook_footprint_guard_delta as a
        baseline=os.getenv('ORIGINS_NOOK_V1')
        if not baseline:self.skipTest('exact original V1 required')
        proof=a.audit(self.paths[2],Path(baseline),self.paths[4]);self.assertEqual(proof['status'],{'exact':1440,'intentional':42})
        self.assertEqual(proof['changedOccurrences'],56);self.assertEqual(proof['unrelatedConditionsAltered'],0)

    def test_actual_relocated_site_reciprocal_lease_stock_and_paid_xp(self):
        x=Interpreter(self.review);r=RULES[3];b=c.e.BASES[3];s='cinder_road';old='ember_original';k='#cse_'+s
        x.hit(3,old,17,100);x.hit(3,s,17,101);self.assertEqual(x.get(k,c.e.OWNER),0)
        x.hit(3,s,44,102);self.assertEqual(x.get(k,c.e.OWNER),44)
        x.hit(3,old,17,108);x.hit(3,s,44,110);x.hit(3,old,17,116);x.hit(3,s,44,118)
        self.assertEqual(x.stock[17,3,3],1);self.assertEqual(x.stock[44,3,3],1);self.assertEqual(x.get(k,c.e.READY),958)
        x.hit(3,s,17,119);self.assertEqual(x.get(k,c.e.OWNER),0)
        x.hit(3,s,17,958);x.hit(3,old,17,959);self.assertEqual(x.get('#site',b.OWNER),0)
        x.hit(3,s,17,966);x.place=False;x.hit(3,s,17,974);self.assertEqual(x.stock[17,3,3],1);self.assertEqual(x.get(k,c.e.READY),0)
        x.place=True;x.hit(3,s,17,975);self.assertEqual(x.stock[17,3,3],2)
        x.hit(3,s,17,1815);x.hit(3,s,17,1823);x.hit(3,s,17,1831);self.assertEqual(x.stock[17,3,3],r.cost)
        x.cook(3,17,3,1832);x.cook(3,17,3,1833)
        self.assertEqual(x.stock[17,3,3],0);self.assertEqual(x.outputs[17,3,3],1);self.assertEqual(x.get(17,b.XP),r.xp[-1]+r.bonus)

if __name__=='__main__':unittest.main()
