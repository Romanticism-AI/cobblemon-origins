"""One existing group entitlement, current verified member lease (fixture)."""
from tempfile import TemporaryDirectory
from pathlib import Path
import hmac
import unittest
from scheduler import Scheduler,catalog
from shared_faction_authority import SharedRealmAuthority
from shared_faction_members import MemberEligibility,FORMAT
from test_shared_faction_authority import WORLD,KEY,DEPLOY,F1,F2,u,start,finish,packet as original_packet

MEMKEY=b'M'*32
REALM='articuno'
OWNER=u(20)
SESSION1=u(21);SESSION2=u(22)

def lease(revision,event,faction=F1,session=SESSION1,action='join',issued=100,expiry=150,**changes):
    fields=dict(deployment=DEPLOY,world=WORLD,realm=REALM,faction=faction,owner=OWNER,session=session,
                revision=str(revision),event=event,action=action,issued=str(issued),expires=str(expiry))
    fields.update(changes)
    raw='\n'.join([FORMAT,*fields.values()]).encode()
    return raw,hmac.digest(MEMKEY,raw,'sha256').hex()

class Tests(unittest.TestCase):
    def test_nonwinner_same_faction_rejoin_transfer_expiry_revoke(self):
        with TemporaryDirectory() as d:
            path=Path(d)/'members.sqlite';s=Scheduler(path,catalog(),fixture=True)
            scope={(WORLD,REALM):DEPLOY};auth=SharedRealmAuthority(s,KEY,scope,fixture=True)
            self.assertTrue(auth.register_scope(WORLD,REALM))
            party=(u(1),u(2));run=start(s,REALM,party,30)
            self.assertEqual(auth.bind_original(*original_packet(REALM,run,F1,party,30,u(80)),30),'fixture-bound')
            finish(s,run,party,30);ent=auth.review_first(WORLD,REALM,100)
            m=MemberEligibility(auth,MEMKEY,fixture=True)
            self.assertEqual(m.ingest(*lease(1,u(101)),100),'rejected')
            self.assertTrue(m.register_scope(WORLD,REALM,DEPLOY))
            self.assertFalse(MemberEligibility(auth,b'X'*32,fixture=True).register_scope(WORLD,REALM,DEPLOY))
            self.assertIsNone(m.eligible(OWNER,WORLD,REALM,DEPLOY,SESSION1,100))
            self.assertEqual(m.ingest(*lease(1,u(101)),100),'fixture-current')
            self.assertEqual(m.eligible(OWNER,WORLD,REALM,DEPLOY,SESSION1,100),ent)
            self.assertNotIn(OWNER,ent.members) # faction-wide, not just winning duo
            self.assertEqual(m.ingest(*lease(1,u(101)),101),'repeat')
            self.assertEqual(m.ingest(*lease(1,u(102),faction=F2),101),'conflict')
            self.assertIsNone(m.eligible(OWNER,WORLD,REALM,DEPLOY,SESSION2,101))
            s.close();s=Scheduler(path,catalog(),fixture=True);auth=SharedRealmAuthority(s,KEY,scope,fixture=True)
            m=MemberEligibility(auth,MEMKEY,fixture=True)
            self.assertEqual(m.eligible(OWNER,WORLD,REALM,DEPLOY,SESSION1,102),ent)
            self.assertEqual(m.ingest(*lease(2,u(103),faction=F2,session=SESSION2,issued=102),102),'fixture-current')
            self.assertIsNone(m.eligible(OWNER,WORLD,REALM,DEPLOY,SESSION1,102))
            self.assertIsNone(m.eligible(OWNER,WORLD,REALM,DEPLOY,SESSION2,102))
            self.assertEqual(m.ingest(*lease(3,u(104),action='revoke',issued=103),103),'stale')
            self.assertEqual(m.ingest(*lease(3,u(105),session=SESSION2,issued=103),103),'fixture-current')
            self.assertEqual(m.eligible(OWNER,WORLD,REALM,DEPLOY,SESSION2,103),ent)
            self.assertEqual(m.ingest(*lease(4,u(106),session=SESSION2,action='revoke',issued=104),104),'fixture-revoked')
            self.assertIsNone(m.eligible(OWNER,WORLD,REALM,DEPLOY,SESSION2,104))
            self.assertEqual(m.ingest(*lease(5,u(107),session=SESSION1,issued=105,expiry=110),105),'fixture-current')
            self.assertEqual(m.eligible(OWNER,WORLD,REALM,DEPLOY,SESSION1,109),ent)
            self.assertIsNone(m.eligible(OWNER,WORLD,REALM,DEPLOY,SESSION1,110))
            self.assertEqual(s.db.execute('SELECT count(*) FROM boon_entitlement').fetchone(),(1,))
            self.assertEqual(s.db.execute('SELECT count(*) FROM outbox').fetchone(),(0,))
            s.close()

    def test_foreign_scope_bad_mac_stale_lease_and_corruption_denied(self):
        with TemporaryDirectory() as d:
            s=Scheduler(Path(d)/'members.sqlite',catalog(),fixture=True)
            auth=SharedRealmAuthority(s,KEY,{(WORLD,REALM):DEPLOY},fixture=True)
            self.assertTrue(auth.register_scope(WORLD,REALM));m=MemberEligibility(auth,MEMKEY,fixture=True)
            self.assertTrue(m.register_scope(WORLD,REALM,DEPLOY))
            raw,mac=lease(1,u(101))
            self.assertEqual(m.ingest(raw,'0'*64,100),'rejected')
            self.assertEqual(m.ingest(*lease(1,u(101),world='origins:foreign'),100),'rejected')
            self.assertEqual(m.ingest(*lease(1,u(101),deployment=u(99)),100),'rejected')
            self.assertEqual(m.ingest(raw,mac,150),'rejected')
            self.assertEqual(m.ingest(raw,mac,100),'fixture-current')
            self.assertIsNone(m.eligible(OWNER,WORLD,REALM,DEPLOY,SESSION1,100)) # no winning faction yet
            with s.db:s.db.execute('UPDATE shared_faction_member_current SET faction=?',(F2,))
            self.assertEqual(m.ingest(*lease(2,u(102),issued=101),101),'conflict')
            self.assertIsNone(m.eligible(OWNER,WORLD,REALM,DEPLOY,SESSION1,101))
            s.close()

if __name__=='__main__':unittest.main()
