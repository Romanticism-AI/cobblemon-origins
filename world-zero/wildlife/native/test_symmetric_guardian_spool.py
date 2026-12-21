import hmac
import os
from pathlib import Path
import tempfile
import unittest
from symmetric_guardian_reservation import DraftIssuer
from symmetric_guardian_review import ReviewInbox,FORMAT,ARENA
from symmetric_guardian_spool import ingest_spool_fixture,HEADER,DISPATCH
from scheduler import Scheduler,catalog,Proof,PHASES,SOURCES
from canonical_party_admission import CanonicalPartyAdmission,Scope
from test_canonical_party_admission import WORLD,DEPLOY,KEY,packet,u

REVIEW=b'R'*32
def envelope(raw):return b'\n'.join((HEADER,str(len(raw)).encode(),hmac.digest(REVIEW,raw,'sha256').hex().encode(),raw))
class SpoolTests(unittest.TestCase):
    def test_actual_fixture_private_transport_claim_review_and_refusals(self):
        with tempfile.TemporaryDirectory() as d:
            base=Path(d).resolve();os.chmod(base,0o700)
            s=Scheduler(base/'actual.sqlite',catalog(),fixture=True)
            try:
                a=CanonicalPartyAdmission(s,KEY,{WORLD:Scope(DEPLOY,500,502)},fixture=True);self.assertTrue(a.register_scope(WORLD))
                _,g=a.admit(*packet('moraine'),30,2000)
                for i in range(3):
                    self.assertEqual(s.record(Proof(g.run+str(i),g.run,u(1),PHASES[i],SOURCES[i],30+i),WORLD,30+i),'advanced')
                self.assertTrue(s.bind_native_entity(g.run,u(103),WORLD,33))
                self.assertIsNotNone(DraftIssuer(a,b'D'*32,fixture=True).draft(g.run,u(101),u(102),u(103),u(104),u(105),u(106),34,2004))
                inbox=ReviewInbox(s.db,REVIEW,b'D'*32,fixture=True)
                claim='\n'.join((DISPATCH,g.run,'moraine','room-only',ARENA,u(1),u(2),u(101),u(102),u(103),u(104),u(105),u(106),'130','34','2004')).encode()
                receipt='\n'.join((FORMAT,g.run,WORLD,'moraine',u(7),u(1),u(2),u(103),u(104),u(105),u(106),'35','4','5','attack','heal')).encode()
                path=base/f'guardian-multi-{g.run}.review';burn=base/f'guardian-multi-{g.run}.dispatch'
                def write(p,data):p.write_bytes(envelope(data));os.chmod(p,0o600)
                write(path,receipt)
                with self.assertRaises(PermissionError):ingest_spool_fixture(inbox,base,g.run,36)
                self.assertEqual(ingest_spool_fixture(inbox,base,g.run,36,fixture=True),'rejected')
                write(burn,claim.replace(u(101).encode(),u(999).encode()))
                self.assertEqual(ingest_spool_fixture(inbox,base,g.run,36,fixture=True),'rejected')
                write(burn,claim.replace(b'2004',b'3000'))
                self.assertEqual(ingest_spool_fixture(inbox,base,g.run,36,fixture=True),'rejected')
                write(burn,claim);os.chmod(path,0o644)
                self.assertEqual(ingest_spool_fixture(inbox,base,g.run,36,fixture=True),'rejected')
                os.chmod(path,0o600)
                self.assertEqual(ingest_spool_fixture(inbox,base,g.run,36,fixture=True),'fixture-staged-only')
                self.assertEqual(ingest_spool_fixture(inbox,base,g.run,36,fixture=True),'repeat')
                saved=path.read_bytes();path.unlink();path.symlink_to(burn)
                self.assertEqual(ingest_spool_fixture(inbox,base,g.run,36,fixture=True),'rejected')
                path.unlink();path.write_bytes(saved+b'x');os.chmod(path,0o600)
                self.assertEqual(ingest_spool_fixture(inbox,base,g.run,36,fixture=True),'rejected')
                self.assertEqual(s.db.execute('SELECT stage,victory_event FROM runs WHERE id=?',(g.run,)).fetchone(),(3,None))
                self.assertEqual(s.db.execute('SELECT count(*) FROM outbox').fetchone(),(0,))
            finally:s.close()
if __name__=='__main__':unittest.main()
