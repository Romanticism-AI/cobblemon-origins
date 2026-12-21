import os,unittest
from pathlib import Path
import compose_current_regional_cook as m
from stormfern_usable_repair_reserve import read

class CurrentReview(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        keys=('REVIEW','CURRENT','STANDARD')
        if not all(os.getenv('ORIGINS_CURRENT_COOK_'+k) for k in keys):raise unittest.SkipTest('requires exact three inputs')
        cls.args=tuple(Path(os.environ['ORIGINS_CURRENT_COOK_'+k]).read_bytes() for k in keys)
        cls.result,cls.proof=m.build(*cls.args)

    def test_exact_output_and_latest_room_retained(self):
        self.assertEqual(m.c.sha(self.result),'def6adb9c6c41e7c9e140634b2f1d3ed16f85b102e5f2d9e5025f3d2812f8967')
        self.assertEqual(m.build(*self.args)[0],self.result);self.assertEqual(self.proof['members'][m.ROOM],m.NEW_ROOM)
        prior=read(self.args[0],m.REVIEW);after=read(self.result,m.c.sha(self.result));members=m.c.manifest(prior)
        self.assertEqual({k for k in members if prior[m.c.REVIEW+k]!=after[m.c.REVIEW+k]},{m.ROOM})
        self.assertIn(m.ROOM,self.proof['currentCanonicalExactRetained']);self.assertEqual(self.proof['roomAuthority']['samePhysicalPairWitnesses'],36)

    def test_all_substitutions_fail_closed(self):
        for i in range(3):
            args=list(self.args);args[i]+=b'\x00'
            with self.subTest(i=i),self.assertRaises(ValueError):m.build(*args)

if __name__=='__main__':unittest.main()
