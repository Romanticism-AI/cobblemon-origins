"""Cross-language envelope contract, restart and actual fixture progression."""
import sqlite3
import hmac
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase,main
import uuid

from encounters.scheduler import Scheduler,Participant,Proof,PHASES,SOURCES,catalog
from wildlife.native.guardian_inbox import Inbox
from wildlife.native.l6_return.return_inbox import Binding,ReturnInbox,SITES,WORLD

GUARD_KEY=b'G'*32
RETURN_KEY=b'R'*32
def u(n):return str(uuid.UUID(int=n))
SAVED=2**33
A,B,ENTITY,MON,BATTLE,DEPLOY=u(1),u(2),u(11),u(12),u(13),u(90)

def signed(parts,key):
    raw='\n'.join(parts).encode('ascii')
    return raw,hmac.digest(key,raw,'sha256').hex()

def prepare(s,site,party,at,policy=None):
    run=s.open(site,WORLD,party,at,at+100,policy)
    for i in range(3):
        assert s.record(Proof(run+str(i),run,party[0].player,PHASES[i],SOURCES[i],at+i),WORLD,at+i)=='advanced'
    return run

def prior(s,site,party):
    run=prepare(s,site,party,0)
    members=tuple(p.player for p in party)
    assert s.bind_native_entity(run,'old-entity',WORLD,3)
    assert s.record(Proof(run+'win',run,members[0],'guardian','native-victory',4,'old-entity',members),WORLD,4)=='advanced'
    for i,player in enumerate(members):
        assert s.record(Proof(run+player,run,player,'return','server-spatial',5+i),WORLD,5+i)==(
            'complete' if i==len(members)-1 else 'return-witnessed')

def seed(s,site,realm,owners=(A,B),previous=None):
    party=[Participant(p,10,realm) for p in owners]
    if previous:prior(s,previous,party)
    run=prepare(s,site,party,10,'fixture:reward')
    assert s.bind_native_entity(run,ENTITY,WORLD,13)
    g=Inbox(s.db,GUARD_KEY,catalog(),fixture=True)
    assert g.bind(run,WORLD,ENTITY,MON,13)
    payload=signed(['ORIGINS-GUARDIAN-1',run,WORLD,ENTITY,MON,'cobblemon:'+BATTLE,'14',
                    owners[0],','.join(sorted(owners))],GUARD_KEY)
    assert g.ingest(*payload,14)=='fixture-staged'
    assert g.apply_fixture(s,run,WORLD,14)=='fixture-applied'
    return run,g,Binding(run,DEPLOY,site,100,101,owners,14,SAVED+14,SAVED+100)

def return_packet(b,seat=1,at=16,**changes):
    fields=dict(deployment=b.deployment,run=b.run,world=WORLD,site=b.site,battle=BATTLE,guardian=ENTITY,
                pokemon=MON,ticket=str(b.ticket),group=str(b.group),owner=b.owners[seat-1],role=str(seat),
                verified=str(b.verified),expires=str(b.expires),observed=str(SAVED+at),observed_epoch=str(at),point=SITES[b.site])
    fields.update(changes)
    return signed(['ORIGINS-DUNGEON-RETURN-1',*fields.values()],RETURN_KEY)

class ReturnInboxTests(TestCase):
    def test_java_fixture_mac_and_canonical_fields(self):
        b=Binding('1'*32,DEPLOY,'moraine',100,101,(A,B),14,SAVED+14,SAVED+100)
        payload,mac=return_packet(b,2,16)
        self.assertEqual(mac,'01b427bc240002d9060879edd50c9bbde7bf9389cf65a5a2a7c58ad565adb3df')

    def test_all_six_sites_valid_roles_restart_and_reward(self):
        for site,realm,previous in (
            ('moraine','articuno',None),('reedglass','zapdos',None),('cinderline','moltres',None),
            ('iceglass','articuno','moraine'),('fulgar','zapdos','reedglass'),('blackglass','moltres','cinderline')):
            for owners in (((A,),) if site=='reedglass' else ((A,),(B,A))): # order is authoritative; guardian packet sorted separately
                with self.subTest(site=site,owners=owners), TemporaryDirectory() as d:
                    path=Path(d)/'ledger.sqlite'
                    s=Scheduler(path,catalog(),fixture=True)
                    run,g,b=seed(s,site,realm,owners,previous)
                    box=ReturnInbox(s,g,RETURN_KEY,fixture=True)
                    self.assertTrue(box.bind_fixture(b,14))
                    self.assertTrue(box.bind_fixture(b,15))
                    first=return_packet(b,1,16)
                    self.assertEqual(box.ingest(*first,16),'complete' if len(owners)==1 else 'return-witnessed')
                    if len(owners)==2:self.assertIsNone(s.claim(16,25))
                    s.close()
                    s=Scheduler(path,catalog(),fixture=True)
                    g=Inbox(s.db,GUARD_KEY,catalog(),fixture=True)
                    box=ReturnInbox(s,g,RETURN_KEY,fixture=True)
                    self.assertEqual(box.ingest(*first,17),'repeat')
                    if len(owners)==2:
                        self.assertEqual(box.ingest(*return_packet(b,2,17),17),'complete')
                        self.assertEqual(box.ingest(*first,200),'repeat') # completed receipt remains readable
                    leases=[s.claim(18,25) for _ in owners]
                    self.assertEqual({lease.player for lease in leases},set(owners))
                    self.assertIsNone(s.claim(18,25))
                    self.assertEqual(s.db.execute('SELECT count(*) FROM native_l6_return_applied').fetchone(),(len(owners),))
                    s.close()

    def test_reedglass_signed_duo_never_widens_canonical_solo_scope(self):
        with TemporaryDirectory() as d:
            s=Scheduler(Path(d)/'ledger.sqlite',catalog(),fixture=True)
            _,g,b=seed(s,'reedglass','zapdos',(A,B))
            box=ReturnInbox(s,g,RETURN_KEY,fixture=True)
            self.assertFalse(box.bind_fixture(b,14))
            self.assertEqual(box.ingest(*return_packet(b),16),'rejected')
            self.assertIsNone(s.claim(16,25))
            s.close()

    def test_return_commit_and_receipt_insert_roll_back_together(self):
        with TemporaryDirectory() as d:
            s=Scheduler(Path(d)/'ledger.sqlite',catalog(),fixture=True)
            _,g,b=seed(s,'moraine','articuno',(A,))
            box=ReturnInbox(s,g,RETURN_KEY,fixture=True)
            self.assertTrue(box.bind_fixture(b,14))
            with s.db:s.db.execute(
                "CREATE TRIGGER fail_insert BEFORE INSERT ON native_l6_return_applied "
                "BEGIN SELECT RAISE(ABORT,'fixture crash'); END")
            with self.assertRaises(sqlite3.IntegrityError):box.ingest(*return_packet(b),16)
            self.assertEqual(s.db.execute('SELECT status FROM runs WHERE id=?',(b.run,)).fetchone(),('running',))
            self.assertEqual(s.db.execute('SELECT count(*) FROM return_witness').fetchone(),(0,))
            self.assertIsNone(s.claim(16,25))
            with s.db:s.db.execute('DROP TRIGGER fail_insert')
            self.assertEqual(box.ingest(*return_packet(b),16),'complete')
            self.assertEqual(s.claim(16,25).player,A)
            s.close()

    def test_wrong_identity_stale_and_orphan_receipts_never_advance(self):
        with TemporaryDirectory() as d:
            s=Scheduler(Path(d)/'ledger.sqlite',catalog(),fixture=True)
            _,g,b=seed(s,'moraine','articuno')
            with self.assertRaises(PermissionError):ReturnInbox(s,g,RETURN_KEY)
            with self.assertRaises(ValueError):ReturnInbox(s,g,GUARD_KEY,fixture=True)
            box=ReturnInbox(s,g,RETURN_KEY,fixture=True)
            good=return_packet(b)
            self.assertEqual(box.ingest(*good,16),'rejected')
            self.assertFalse(box.bind_fixture(b,16))
            self.assertTrue(box.bind_fixture(b,14))
            for wrong in (
                dict(deployment=u(91)),dict(world='minecraft:the_end'),dict(battle=u(99)),
                dict(guardian=u(99)),dict(pokemon=u(99)),dict(ticket='999'),dict(group='999'),
                dict(owner=B),dict(role='2'),dict(point='-1785,81,-1110,tuff'),
                dict(verified=str(SAVED+13)),dict(expires=str(SAVED+99)),dict(observed=str(SAVED+14)),dict(observed_epoch='17'),
                dict(observed='016'),dict(site='whiteout'),dict(run='2'*32)):
                with self.subTest(wrong=wrong):
                    self.assertEqual(box.ingest(*return_packet(b,**wrong),16),'rejected')
            self.assertEqual(box.ingest(good[0],'0'*64,16),'rejected')
            self.assertEqual(box.ingest(*good,110),'rejected')
            self.assertEqual(s.db.execute('SELECT count(*) FROM return_witness').fetchone(),(0,))
            self.assertEqual(box.ingest(*good,16),'return-witnessed')
            self.assertEqual(box.ingest(*return_packet(b,1,17),17),'conflict')
            with s.db:s.db.execute('DELETE FROM proofs WHERE id LIKE ?',('origins-return:%',))
            self.assertEqual(box.ingest(*good,17),'conflict')
            self.assertIsNone(s.claim(17,25))
            s.close()

if __name__=='__main__':main()
