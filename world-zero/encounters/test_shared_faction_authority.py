"""Signed original faction and one shared group achievement/ownership/boon."""
from concurrent.futures import ThreadPoolExecutor
import hmac
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
import uuid
from scheduler import Scheduler,Participant,Proof,PHASES,SOURCES,catalog
from ownership_gate import OwnershipGate,OwnershipProof
from faction_blessing import FactionBlessing,CAPSTONES,RULE
from shared_faction_authority import SharedRealmAuthority,POLICY,FORMAT
from test_encounters import visit_fixture

KEY=b'F'*32
WORLD='origins:fixture'
def u(n):return str(uuid.UUID(int=n))
DEPLOY=u(90);F1=u(91);F2=u(92)
CHAINS={'articuno':('moraine','iceglass'),'zapdos':('reedglass','fulgar'),'moltres':('cinderline','blackglass')}

def packet(r,rid,f,members,at,e,**changes):
    fields=dict(deployment=DEPLOY,world=WORLD,realm=r,run=rid,faction=f,
                owners=','.join(sorted(members)),issued=str(at),event=e,policy=POLICY)
    fields.update(changes)
    raw='\n'.join([FORMAT,*fields.values()]).encode('ascii')
    return raw,hmac.digest(KEY,raw,'sha256').hex()

def start(s,realm,owners,at):
    party=[Participant(p,10,realm) for p in owners]
    for i,d in enumerate(CHAINS[realm]):visit_fixture(s,d,WORLD,party,at-20+10*i)
    return s.open(CAPSTONES[realm],WORLD,party,at,at+100,POLICY)

def finish(s,run,owners,at):
    actor=owners[0]
    for i in range(3):
        assert s.record(Proof(run+str(i),run,actor,PHASES[i],SOURCES[i],at+i),WORLD,at+i)=='advanced'
    assert s.bind_native_entity(run,run+'-e',WORLD,at+3)
    assert s.record(Proof(run+'-v',run,actor,'guardian','native-victory',at+4,run+'-e',tuple(owners)),WORLD,at+4)=='advanced'
    assert s.record(Proof(run+'-egg',run,actor,'egg','server-ritual',at+5,participants=tuple(owners)),WORLD,at+5)=='advanced'
    for i,owner in enumerate(owners):
        assert s.record(Proof(run+owner,run,owner,'return','server-spatial',at+6+i),WORLD,at+6+i)==(
            'return-witnessed' if i==0 else 'complete')

class Tests(unittest.TestCase):
    def test_three_realms_two_factions_first_group_only_and_restart(self):
        for realm in CAPSTONES:
            with self.subTest(realm=realm),TemporaryDirectory() as d:
                path=Path(d)/'realm.sqlite';s=Scheduler(path,catalog(),fixture=True)
                scope={(WORLD,realm):DEPLOY}
                auth=SharedRealmAuthority(s,KEY,scope,fixture=True)
                self.assertTrue(auth.register_scope(WORLD,realm))
                owners1=(u(1),u(2));owners2=(u(3),u(4))
                old=start(s,realm,owners1,30);later=start(s,realm,owners2,50)
                first=packet(realm,old,F1,owners1,30,u(80))
                second=packet(realm,later,F2,owners2,50,u(81))
                self.assertEqual(auth.bind_original(*first,30),'fixture-bound')
                self.assertEqual(auth.bind_original(*first,30),'repeat')
                self.assertEqual(auth.bind_original(*second,50),'fixture-bound')
                self.assertIsNone(auth.review_first(WORLD,realm,50))
                finish(s,later,owners2,50);finish(s,old,owners1,30)
                # Legacy independent lanes cannot choose another winner.
                legacy=OwnershipGate(s,{(WORLD,realm,POLICY),(WORLD,realm,RULE)})
                self.assertEqual(legacy.claim(OwnershipProof('forged',WORLD,realm,F2,later,later+'-egg',RULE)),'rejected')
                self.assertIsNone(FactionBlessing(s,fixture=True).review_first(WORLD,realm,100))
                self.assertEqual(s.db.execute('SELECT count(*) FROM outbox').fetchone(),(0,))
                s.close()
                def worker(_):
                    c=Scheduler(path,catalog(),fixture=True)
                    try:return SharedRealmAuthority(c,KEY,scope,fixture=True).review_first(WORLD,realm,100)
                    finally:c.close()
                with ThreadPoolExecutor(max_workers=4) as pool:values=list(pool.map(worker,range(4)))
                self.assertTrue(all(v==values[0] for v in values))
                self.assertEqual((values[0].run,values[0].faction,values[0].members),(old,F1,owners1))
                s=Scheduler(path,catalog(),fixture=True);auth=SharedRealmAuthority(s,KEY,scope,fixture=True)
                value=auth.entitlement(WORLD,realm,F1,100)
                self.assertEqual(value,values[0])
                self.assertIsNone(auth.entitlement(WORLD,realm,F2,100))
                self.assertIsNone(auth.entitlement(WORLD,realm,F1,36))
                for table in ('realm_faction_shared_settlement','realm_ownership','boon_entitlement','faction_blessing_fixture'):
                    self.assertEqual(s.db.execute(f'SELECT count(*) FROM {table}').fetchone(),(1,))
                # Damage a linked original proof; never substitute the later faction.
                with s.db:s.db.execute('DELETE FROM proofs WHERE id=?',(old+'-egg',))
                self.assertIsNone(auth.review_first(WORLD,realm,100))
                self.assertEqual(s.db.execute('SELECT run FROM realm_faction_shared_settlement').fetchone(),(old,))
                s.close()

    def test_group_policy_cannot_be_claimed_through_unscoped_legacy_gate(self):
        with TemporaryDirectory() as d:
            s=Scheduler(Path(d)/'realm.sqlite',catalog(),fixture=True);realm='articuno'
            owners=(u(1),u(2));run=start(s,realm,owners,30)
            finish(s,run,owners,30)
            legacy=OwnershipGate(s,{(WORLD,realm,RULE)})
            self.assertEqual(legacy.claim(OwnershipProof('unscoped',WORLD,realm,F1,run,run+'-egg',RULE)),'rejected')
            auth=SharedRealmAuthority(s,KEY,{(WORLD,realm):DEPLOY},fixture=True)
            with s.db:s.db.execute('INSERT INTO boon_entitlement VALUES(?,?,?,?,?,?)',('orphan',WORLD,realm,F2,RULE,'orphan-run'))
            self.assertFalse(auth.register_scope(WORLD,realm))
            self.assertIsNone(auth.review_first(WORLD,realm,100))
            s.close()

    def test_original_membership_scope_and_atomic_group_commit(self):
        with TemporaryDirectory() as d:
            s=Scheduler(Path(d)/'realm.sqlite',catalog(),fixture=True);realm='moltres'
            scope={(WORLD,realm):DEPLOY}
            with self.assertRaises(PermissionError):SharedRealmAuthority(s,KEY,scope)
            auth=SharedRealmAuthority(s,KEY,scope,fixture=True);self.assertTrue(auth.register_scope(WORLD,realm))
            self.assertFalse(SharedRealmAuthority(s,b'X'*32,scope,fixture=True).register_scope(WORLD,realm))
            owners=(u(1),u(2));run=start(s,realm,owners,30)
            good=packet(realm,run,F1,owners,30,u(80))
            for wrong in (dict(world='origins:other'),dict(realm='zapdos'),dict(deployment=u(99)),dict(owners=','.join((u(1),u(3)))),
                          dict(issued='29'),dict(policy=RULE),dict(faction='forged')):
                with self.subTest(wrong=wrong):self.assertEqual(auth.bind_original(*packet(realm,run,F1,owners,30,u(80),**wrong),30),'rejected')
            self.assertEqual(auth.bind_original(good[0],'0'*64,30),'rejected')
            self.assertEqual(auth.bind_original(*good,32),'rejected')
            self.assertEqual(auth.bind_original(*good,30),'fixture-bound')
            self.assertEqual(auth.bind_original(*packet(realm,run,F2,owners,30,u(81)),30),'conflict')
            finish(s,run,owners,30)
            with s.db:s.db.execute("CREATE TRIGGER fail_group BEFORE INSERT ON boon_entitlement "
                                  "BEGIN SELECT RAISE(ABORT,'fixture failure'); END")
            import sqlite3
            with self.assertRaises(sqlite3.IntegrityError):auth.review_first(WORLD,realm,100)
            for table in ('realm_faction_shared_settlement','realm_ownership','boon_entitlement','faction_blessing_fixture'):
                self.assertEqual(s.db.execute(f'SELECT count(*) FROM {table}').fetchone(),(0,))
            with s.db:s.db.execute('DROP TRIGGER fail_group')
            self.assertEqual(auth.review_first(WORLD,realm,100).faction,F1)
            s.close()

if __name__=='__main__':unittest.main()
