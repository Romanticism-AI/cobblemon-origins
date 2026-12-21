import hashlib
import hmac
from pathlib import Path
import tempfile
import unittest
from symmetric_guardian_reservation import DraftIssuer,FORMAT,ARENA
from scheduler import Scheduler,catalog,Proof,PHASES,SOURCES
from canonical_party_admission import CanonicalPartyAdmission,Scope
from test_canonical_party_admission import WORLD,DEPLOY,KEY,packet,u

class DraftTests(unittest.TestCase):
    def test_actual_signed_pair_controls_to_frozen_draft(self):
        with tempfile.TemporaryDirectory() as d:
            s=Scheduler(Path(d)/'actual.sqlite',catalog(),fixture=True)
            try:
                a=CanonicalPartyAdmission(s,KEY,{WORLD:Scope(DEPLOY,500,502)},fixture=True)
                self.assertTrue(a.register_scope(WORLD));status,g=a.admit(*packet('moraine'),30,2000)
                self.assertEqual(status,'fixture-pair')
                key=bytes(range(32))
                with self.assertRaises(PermissionError):DraftIssuer(a,key)
                with self.assertRaises(ValueError):DraftIssuer(a,KEY,fixture=True)
                issuer=DraftIssuer(a,key,fixture=True)
                args=(g.run,u(101),u(102),u(103),u(104),u(105),u(106),34,2004)
                self.assertIsNone(issuer.draft(*args))
                for i in range(3):
                    self.assertEqual(s.record(Proof(g.run+str(i),g.run,u(1),PHASES[i],SOURCES[i],30+i),WORLD,30+i),'advanced')
                self.assertTrue(s.bind_native_entity(g.run,u(103),WORLD,33))
                out=issuer.draft(*args);self.assertIsNotNone(out);raw,mac=out
                self.assertEqual(hmac.digest(key,raw,'sha256').hex(),mac)
                self.assertEqual(raw.decode().split('\n')[:9],[FORMAT,g.run,WORLD,'moraine','500','2000','3000','30','130'])
                self.assertEqual(raw.decode().split('\n')[-2],ARENA)
                self.assertEqual(issuer.draft(*args),out)
                changed=list(args);changed[2]=u(110);self.assertIsNone(issuer.draft(*changed))
                changed=list(args);changed[6]=u(104);self.assertIsNone(issuer.draft(*changed))
                self.assertIsNone(issuer.draft(*args[:-2],130,2004))
                self.assertIsNone(issuer.draft(*args[:-2],34,3000))
                s.db.execute('UPDATE canonical_pair_group SET revision=2');s.db.commit()
                self.assertIsNone(issuer.draft(*args))
                self.assertEqual(s.db.execute('SELECT stage,victory_event FROM runs WHERE id=?',(g.run,)).fetchone(),(3,None))
                self.assertEqual(s.db.execute('SELECT count(*) FROM outbox').fetchone(),(0,))
            finally:s.close()

if __name__=='__main__':unittest.main()
