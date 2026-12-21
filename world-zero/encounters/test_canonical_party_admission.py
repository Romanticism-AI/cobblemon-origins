"""Eight canonical paired score plan scopes, strict and signed, never install."""
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
import hmac
from scheduler import Scheduler,Participant,catalog
from canonical_party_admission import CanonicalPartyAdmission,Scope,Enrollment,PendingFaction,SITES,FORMAT
from test_encounters import visit_fixture
from shared_faction_authority import SharedRealmAuthority,POLICY as GROUP_POLICY,FORMAT as GROUP_FORMAT
from test_shared_faction_authority import u,CHAINS

WORLD='minecraft:overworld';DEPLOY=u(90);FACTION=u(91);KEY=b'C'*32;FKEY=b'F'*32
OWNERS=(u(1),u(2))
def packet(site='moraine',members=OWNERS,levels=(10,10),rev=1,request=u(80),at=30,t=2000,policy='none',faction='none',**changes):
    fields=dict(deployment=DEPLOY,world=WORLD,realm=SITES[site][1],site=site,group=u(99),revision=str(rev),
                request=request,players=','.join(f'{p}:{l}' for p,l in zip(members,levels)),issued=str(at),
                expires=str(at+100),tick=str(t),tick_expiry=str(t+1000),policy=policy,faction=faction)
    fields.update(changes)
    raw='\n'.join([FORMAT,*fields.values()]).encode()
    return raw,hmac.digest(KEY,raw,'sha256').hex()

def prereqs(s,site,members=OWNERS):
    _,realm,lv=SITES[site]
    party=[Participant(p,10,realm) for p in members]
    for i,d in enumerate(CHAINS[realm][:0 if lv==3 else 1 if lv==6 else 2]):
        visit_fixture(s,d,WORLD,party,10+i*10)

class Tests(unittest.TestCase):
    def test_all_eight_sites_exact_pair_score_payload_reopen(self):
        for site in (x for x in SITES if x!='reedglass'):
            with self.subTest(site=site),TemporaryDirectory() as d:
                path=Path(d)/'tickets.sqlite';s=Scheduler(path,catalog(),fixture=True);prereqs(s,site)
                scopes={WORLD:Scope(DEPLOY,500,502)}
                a=CanonicalPartyAdmission(s,KEY,scopes,fixture=True)
                self.assertTrue(a.register_scope(WORLD))
                signed=packet(site)
                status,grant=a.admit(*signed,30,2000)
                self.assertEqual(status,'fixture-pair');self.assertIsInstance(grant,Enrollment)
                self.assertEqual(grant.nonce,500)
                for i,seat in enumerate(grant.seats,1):
                    self.assertEqual(seat.player,OWNERS[i-1])
                    self.assertEqual(seat.scores(),{'ocs_nonce':500,'ocs_group':500,'ocs_role':i,'ocs_size':2,
                                                    'ocs_site':SITES[site][0],'ocs_level':10,'ocs_exp':3000})
                self.assertEqual(s.db.execute('SELECT expected_size FROM strict_party_attempts').fetchone(),(2,))
                self.assertEqual(s.db.execute('SELECT expires FROM runs WHERE id=?',(grant.run,)).fetchone(),(130,))
                self.assertEqual(a.admit(*signed,30,2000),('repeat',grant))
                s.close();s=Scheduler(path,catalog(),fixture=True)
                a=CanonicalPartyAdmission(s,KEY,scopes,fixture=True)
                self.assertEqual(a.resolve(WORLD,500,31,2100),grant)
                self.assertIsNone(a.resolve(WORLD,500,130,2100))
                self.assertIsNone(a.resolve(WORLD,500,31,3000))
                s.close()

    def test_invalid_original_seat_prerequisites_nonce_and_no_partial_grant(self):
        with TemporaryDirectory() as d:
            s=Scheduler(Path(d)/'tickets.sqlite',catalog(),fixture=True)
            scopes={WORLD:Scope(DEPLOY,500,500)};a=CanonicalPartyAdmission(s,KEY,scopes,fixture=True)
            self.assertTrue(a.register_scope(WORLD))
            self.assertFalse(CanonicalPartyAdmission(s,KEY,{WORLD:Scope(DEPLOY,500,500,True)},fixture=True).register_scope(WORLD))
            for wrong in (dict(players=f'{OWNERS[0]}:11,{OWNERS[1]}:10'),dict(players=f'{OWNERS[0]}:10,{OWNERS[0]}:10'),
                          dict(realm='zapdos'),dict(site='reedglass'),dict(tick='2147483648'),dict(deployment=u(10))):
                with self.subTest(wrong=wrong):self.assertEqual(a.admit(*packet(**wrong),30,2000),('rejected',None))
            with self.assertRaises(PermissionError):a.admit(*packet('iceglass'),30,2000)
            for table in ('runs','canonical_pair_ticket','canonical_pair_seat','canonical_pair_group'):
                self.assertEqual(s.db.execute(f'SELECT count(*) FROM {table}').fetchone(),(0,))
            self.assertEqual(s.db.execute('SELECT next_nonce FROM canonical_pair_scope').fetchone(),(500,))
            _,g=a.admit(*packet(),30,2000)
            self.assertEqual(a.admit(*packet(request=u(81),members=(u(3),u(4))),30,2000),('exhausted',None))
            with s.db:s.db.execute('UPDATE canonical_pair_seat SET role=3 WHERE run=? AND role=2',(g.run,))
            self.assertIsNone(a.resolve(WORLD,500,31,2001))
            s.close()

    def test_shared_capstone_no_scores_until_same_original_signed_faction(self):
        with TemporaryDirectory() as d:
            s=Scheduler(Path(d)/'tickets.sqlite',catalog(),fixture=True);prereqs(s,'ashencrown')
            fa=SharedRealmAuthority(s,FKEY,{(WORLD,'moltres'):DEPLOY},fixture=True)
            self.assertTrue(fa.register_scope(WORLD,'moltres'))
            a=CanonicalPartyAdmission(s,KEY,{WORLD:Scope(DEPLOY,500,502,True)},fixture=True,faction_authority=fa)
            self.assertTrue(a.register_scope(WORLD))
            status,pending=a.admit(*packet('ashencrown',policy=GROUP_POLICY,faction=FACTION),30,2000)
            self.assertEqual(status,'pending-faction');self.assertIsInstance(pending,PendingFaction)
            self.assertIsNone(a.resolve(WORLD,500,30,2000))
            raw='\n'.join([GROUP_FORMAT,DEPLOY,WORLD,'moltres',pending.run,FACTION,','.join(OWNERS),
                           '30',u(81),GROUP_POLICY]).encode()
            self.assertEqual(fa.bind_original(raw,hmac.digest(FKEY,raw,'sha256').hex(),30),'fixture-bound')
            admitted=a.resolve(WORLD,500,30,2000)
            self.assertIsInstance(admitted,Enrollment)
            self.assertEqual(admitted.run,pending.run)
            self.assertEqual([p.player for p in admitted.seats],list(OWNERS))
            s.close()

if __name__=='__main__':unittest.main()
