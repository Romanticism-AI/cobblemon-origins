import os,unittest,json
from pathlib import Path
from hashlib import sha256
from hmac import digest
from stage33_basic_rank_authority import rank_for,DOMAIN
from stage33_owner_fence import canonical,Refused
class Tests(unittest.TestCase):
    def test_thresholds(self):
        self.assertEqual([rank_for(i) for i in range(1,11)],[1,1,1,2,2,2,3,3,3,3])
        for v in (0,11,True,1.0):self.assertRaises(Refused,rank_for,v)
    def test_cross_language(self):
        p=os.getenv('ORIGINS_BASIC_RANK_JAVA_GOLDEN')
        if not p:self.skipTest('exact native Java rank wire not supplied')
        lines=Path(p).read_text().splitlines();raw=next(x.split('Basic rank golden=',1)[1] for x in lines if 'Basic rank golden=' in x).encode('ascii');tag=next(x.split('Basic rank tag=',1)[1] for x in lines if 'Basic rank tag=' in x)
        v=json.loads(raw);self.assertEqual(raw,canonical(v));self.assertEqual(digest(b'r'*32,DOMAIN+raw,'sha256').hex(),tag);self.assertEqual((v['professionXp'],v['professionLevel'],v['rank']),(80,4,2))
if __name__=='__main__':unittest.main()
