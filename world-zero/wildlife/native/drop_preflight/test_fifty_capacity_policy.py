import os,unittest,json,uuid
from pathlib import Path
from hashlib import sha256
from export_fifty_capacity_policy import export
from reward_outbox import DOMAIN,encoded
from fifty_scope import FiftyScope
class Tests(unittest.TestCase):
    def test_exact_native_153_index_policy(self):
        cat=os.getenv('ORIGINS_CANONICAL_CATALOG')
        if not cat:self.skipTest('exact Stage II source required')
        p=Path(__file__).resolve().parents[2]/'renewable_population'/'fifty_slots_candidate.json';a=export(Path(cat).read_bytes(),p);self.assertEqual(a,export(Path(cat).read_bytes(),p));self.assertEqual(sha256(a).hexdigest(),'8efbd27786c9f0100bb41f5ef56f0d82a4db04ca7287cacc556658b1ea5acc30');v=json.loads(a);self.assertEqual((len(v['families']),len(v['items']),len(v['slots'])),(90,153,50));self.assertFalse(v['nativeApproval']);s=FiftyScope(uuid.UUID(int=4),uuid.UUID(int=2));claim=sha256(encoded([DOMAIN,s.fields(),'frostpine-hollow/bed-01',1,'a'*64,v['lootPolicy']]).encode()).hexdigest();self.assertEqual(claim,'c58bc2a284c0ff59d985a9fe569efc9deecce0662241624d580c07af90ac7fd5')
if __name__=='__main__':unittest.main()
