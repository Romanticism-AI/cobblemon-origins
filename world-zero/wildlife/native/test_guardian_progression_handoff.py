"""Exercise native fixture handoff through the actual durable dungeon scheduler."""
import hashlib
import hmac
from pathlib import Path
import sqlite3
import sys
from tempfile import TemporaryDirectory
import unittest
from uuid import UUID

sys.path.insert(0,str(Path(__file__).resolve().parents[2]))
from encounters.duo_enrollment import DuoEnrollment, Request
from encounters.scheduler import Participant, PHASES, Proof, Scheduler, SOURCES, catalog
from guardian_inbox import Inbox

WORLD='minecraft:overworld'
KEY=b'fixture guardian stage only (32+ bytes)'
UUIDS=tuple(str(UUID(int=i)) for i in range(1,10))

def prepared(s,dungeon,party,t,policy=None):
    run=s.open(dungeon,WORLD,[Participant(p,10,'articuno') for p in party],t,t+60,approved_policy=policy)
    for i,(phase,source) in enumerate(zip(PHASES[:3],SOURCES[:3])):
        assert s.record(Proof(run+phase,run,party[0],phase,source,t+i),WORLD,t+i)=='advanced'
    return run

def packet(run,entity,pokemon,event,t,contribution):
    payload='\n'.join(('ORIGINS-GUARDIAN-1',run,WORLD,entity,pokemon,'cobblemon:'+event,str(t),
                         contribution[0],','.join(contribution))).encode()
    return payload,hmac.digest(KEY,payload,'sha256').hex()

class Handoff(unittest.TestCase):
    def test_restart_apply_then_personal_returns_and_exact_rewards(self):
        with TemporaryDirectory() as tmp:
            db=Path(tmp)/'guardian.sqlite'
            s=Scheduler(db,catalog(),fixture=True)
            a,b,spectator,entity,pokemon,event,*_=UUIDS
            party=(a,b,spectator)
            run=prepared(s,'moraine',party,10,'fixture-reward')
            self.assertTrue(s.bind_native_entity(run,entity,WORLD,13))
            inbox=Inbox(s.db,KEY,catalog(),fixture=True)
            self.assertTrue(inbox.bind(run,WORLD,entity,pokemon,14))
            self.assertEqual(inbox.ingest(*packet(run,entity,pokemon,event,13,(a,b)),14),'rejected')
            self.assertEqual(inbox.ingest(*packet(run,entity,pokemon,event,14,(a,b)),14),'fixture-staged')
            self.assertEqual(s.db.execute('SELECT stage FROM runs WHERE id=?',(run,)).fetchone(),(3,))
            self.assertIsNone(s.claim(14,22))
            s.close()
            s=Scheduler(db,catalog(),fixture=True)
            inbox=Inbox(s.db,KEY,catalog(),fixture=True)
            self.assertEqual(inbox.apply_fixture(s,run,'minecraft:the_end',15),'rejected')
            self.assertEqual(inbox.apply_fixture(s,run,WORLD,15),'fixture-applied')
            self.assertEqual(inbox.apply_fixture(s,run,WORLD,15),'repeat')
            self.assertIsNone(s.claim(15,22))
            self.assertEqual(s.record(Proof('z-return',run,spectator,'return','server-spatial',16),WORLD,16),'rejected')
            self.assertEqual(s.record(Proof('b-return',run,b,'return','server-spatial',16),WORLD,16),'return-witnessed')
            self.assertIsNone(s.claim(16,22))
            self.assertEqual(s.record(Proof('a-return',run,a,'return','server-spatial',17),WORLD,17),'complete')
            got={s.claim(17,22).player,s.claim(17,22).player}
            self.assertEqual(got,{a,b})
            self.assertIsNone(s.claim(17,22))
            self.assertEqual(inbox.apply_fixture(s,run,WORLD,18),'repeat')
            s.close()

    def strict_duo_handoff(self,*,retained=False):
        with TemporaryDirectory() as tmp:
            db=Path(tmp)/'committed-duo.sqlite'
            a,b,entity,pokemon,incomplete_event,full_event,*_=UUIDS
            s=Scheduler(db,catalog(),fixture=True)
            duo=DuoEnrollment(s,fixture=True)
            req=Request('duo-battle',WORLD,'save-epoch','pair-1',1,'articuno','moraine',
                        tuple(Participant(member,10,'articuno') for member in (a,b)),99)
            status,trial=duo.admit(req,10)
            self.assertEqual(status,'created')
            run=trial.run
            for i,(phase,source) in enumerate(zip(PHASES[:3],SOURCES[:3])):
                p=Proof(run+phase,run,a,phase,source,10+i)
                self.assertEqual(s.record(p,WORLD,10+i),'advanced')
            self.assertTrue(s.bind_native_entity(run,entity,WORLD,13))
            box=Inbox(s.db,KEY,catalog(),fixture=True)
            self.assertTrue(box.bind(run,WORLD,entity,pokemon,13))
            one=packet(run,entity,pokemon,incomplete_event,14,(a,))
            self.assertEqual(box.ingest(*one,14),'rejected')
            self.assertEqual(s.db.execute('SELECT count(*) FROM native_guardian_inbox').fetchone(),(0,))
            if retained:
                # Exact original pre-fix on-disk state, unchanged receipt and MAC.
                with s.db:
                    original=(run,'cobblemon:'+incomplete_event,hashlib.sha256(one[0]).hexdigest(),one[0])
                    s.db.execute('INSERT INTO native_guardian_inbox VALUES(?,?,?,?,1)',original)
                    s.db.execute('INSERT INTO native_guardian_staged_mac VALUES(?,?)',(run,one[1]))
                self.assertEqual(box.apply_fixture(s,run,WORLD,14),'rejected')
            s.close()

            s=Scheduler(db,catalog(),fixture=True)
            try:
                box=Inbox(s.db,KEY,catalog(),fixture=True)
                if not retained:self.assertEqual(box.ingest(*one,15),'rejected')
                full=packet(run,entity,pokemon,full_event,15,(a,b))
                if retained:
                    self.assertEqual(box.ingest(*packet(run,entity,pokemon,full_event,13,(a,b)),15),'conflict')
                    with s.db:s.db.execute('UPDATE native_guardian_staged_mac SET mac=? WHERE run=?',('0'*64,run))
                    self.assertEqual(box.ingest(*full,15),'conflict')
                    self.assertEqual(s.db.execute('SELECT count(*) FROM native_guardian_superseded_partial').fetchone(),(0,))
                    with s.db:s.db.execute('UPDATE native_guardian_staged_mac SET mac=? WHERE run=?',(one[1],run))
                self.assertEqual(box.ingest(*full,15),'fixture-staged')
                self.assertEqual(box.ingest(*one,16),'rejected' if retained else 'conflict')
                old=s.db.execute('SELECT run,event,digest,payload,mac FROM native_guardian_superseded_partial').fetchall()
                self.assertEqual(old,[(*original,one[1])] if retained else [])
                self.assertEqual(box.apply_fixture(s,run,WORLD,15),'fixture-applied')
                self.assertEqual(s.record(Proof('duo-return-A',run,a,'return','server-spatial',16),WORLD,16),
                                 'return-witnessed')
                self.assertEqual(s.record(Proof('duo-return-B',run,b,'return','server-spatial',17),WORLD,17),'complete')
                self.assertEqual(s.db.execute('SELECT player FROM milestone_clears WHERE run=? ORDER BY player',
                                              (run,)).fetchall(),[(a,),(b,)])
            finally:s.close()

    def test_strict_duo_rejects_single_contributor_before_earmarking_terminal(self):
        self.strict_duo_handoff()

    def test_reopen_retained_partial_strict_victory_preserves_receipt_and_accepts_full(self):
        self.strict_duo_handoff(retained=True)

    def test_alpha_apply_transaction_rolls_back_and_egg_remains_required(self):
        with TemporaryDirectory() as tmp:
            s=Scheduler(Path(tmp)/'guardian.sqlite',catalog(),fixture=True)
            a,b,alpha_entity,alpha_mon,alpha_event,p1_entity,p2_entity,*_=UUIDS
            for t,dungeon,entity in ((10,'moraine',p1_entity),(25,'iceglass',p2_entity)):
                run=prepared(s,dungeon,(a,b),t)
                self.assertTrue(s.bind_native_entity(run,entity,WORLD,t+3))
                win=Proof(run+'win',run,a,'guardian','native-victory',t+4,entity,(a,b))
                self.assertEqual(s.record(win,WORLD,t+4),'advanced')
                for idx,player in enumerate((a,b)):
                    proof=Proof(run+player,run,player,'return','server-spatial',t+5+idx)
                    self.assertEqual(s.record(proof,WORLD,t+5+idx),
                                     'complete' if idx else 'return-witnessed')
            run=prepared(s,'whiteout',(a,b),40,'alpha-fixture-reward')
            self.assertTrue(s.bind_native_entity(run,alpha_entity,WORLD,43))
            inbox=Inbox(s.db,KEY,catalog(),fixture=True)
            self.assertTrue(inbox.bind(run,WORLD,alpha_entity,alpha_mon,43))
            raw,mac=packet(run,alpha_entity,alpha_mon,alpha_event,44,(a,b))
            self.assertEqual(inbox.ingest(raw,mac,44),'fixture-staged')
            with s.db:
                s.db.execute("CREATE TRIGGER fail_terminal_receipt BEFORE INSERT ON native_guardian_fixture_applied "
                             "BEGIN SELECT RAISE(ABORT,'forced rollback'); END")
            with self.assertRaises(sqlite3.IntegrityError):
                inbox.apply_fixture(s,run,WORLD,45)
            self.assertEqual(s.db.execute('SELECT stage,victory_event FROM runs WHERE id=?',(run,)).fetchone(),(3,None))
            self.assertEqual(s.db.execute('SELECT count(*) FROM roster WHERE run=? AND qualified=1',(run,)).fetchone(),(0,))
            self.assertEqual(s.db.execute('SELECT count(*) FROM proofs WHERE run=?',(run,)).fetchone(),(3,))
            with s.db:
                s.db.execute('DROP TRIGGER fail_terminal_receipt')
            self.assertEqual(inbox.apply_fixture(s,run,WORLD,45),'fixture-applied')
            at_exit=Proof('too-early',run,a,'return','server-spatial',46)
            self.assertEqual(s.record(at_exit,WORLD,46),'rejected')
            self.assertIsNone(s.claim(46,60))
            egg=Proof('egg',run,b,'egg','server-ritual',47,participants=(a,b))
            self.assertEqual(s.record(egg,WORLD,47),'advanced')
            late=Proof('later',run,a,'return','server-spatial',50)
            earlier=Proof('earlier',run,b,'return','server-spatial',48)
            self.assertEqual(s.record(late,WORLD,50),'return-witnessed')
            self.assertIsNone(s.claim(50,60))
            self.assertEqual(s.record(earlier,WORLD,51),'complete')
            self.assertEqual({s.claim(51,60).payload[2:],s.claim(51,60).payload[2:]},
                             {(a,'alpha-fixture-reward'),(b,'alpha-fixture-reward')})
            s.close()

    def test_changed_cohort_and_new_key_cannot_apply_staged_payload(self):
        with TemporaryDirectory() as tmp:
            s=Scheduler(Path(tmp)/'guardian.sqlite',catalog(),fixture=True)
            a,b,c,entity,pokemon,event,*_=UUIDS
            run=prepared(s,'moraine',(a,b,c),10,'fixture-reward')
            self.assertTrue(s.bind_native_entity(run,entity,WORLD,13))
            inbox=Inbox(s.db,KEY,catalog(),fixture=True)
            self.assertTrue(inbox.bind(run,WORLD,entity,pokemon,13))
            self.assertEqual(inbox.ingest(*packet(run,entity,pokemon,event,14,(a,b)),14),'fixture-staged')
            wrong=Inbox(s.db,b'different key for the reopened fixture',catalog(),fixture=True)
            self.assertEqual(wrong.apply_fixture(s,run,WORLD,15),'rejected')
            self.assertEqual(s.leave(run,b,15),'unblocked')
            self.assertEqual(inbox.apply_fixture(s,run,WORLD,16),'rejected')
            self.assertIsNone(s.claim(16,22))
            state=s.db.execute('SELECT stage,victory_event FROM runs WHERE id=?',(run,)).fetchone()
            self.assertEqual(state,(3,None))
            s.close()


    def test_group_specimen_cannot_be_finished_solo_after_departure_but_fresh_solo_can(self):
        with TemporaryDirectory() as tmp:
            db=Path(tmp)/'fallback.sqlite'
            a,b,entity,pokemon,event,fresh_entity,fresh_mon,fresh_event,*_=UUIDS
            s=Scheduler(db,catalog(),fixture=True)
            run=prepared(s,'moraine',(a,b),10,'fixture-reward')
            self.assertTrue(s.bind_native_entity(run,entity,WORLD,13))
            box=Inbox(s.db,KEY,catalog(),fixture=True)
            self.assertTrue(box.bind(run,WORLD,entity,pokemon,13))
            self.assertEqual(s.leave(run,b,14),'unblocked')
            s.close()
            s=Scheduler(db,catalog(),fixture=True)
            box=Inbox(s.db,KEY,catalog(),fixture=True)
            self.assertEqual(box.ingest(*packet(run,entity,pokemon,event,15,(a,)),15),'rejected')
            no=Proof('direct-old',run,a,'guardian','native-victory',15,entity,(a,))
            self.assertEqual(s.record(no,WORLD,15),'rejected')
            self.assertEqual(s.db.execute('SELECT status FROM runs WHERE id=?',(run,)).fetchone(),('abandoned',))
            self.assertIsNone(s.claim(16,25))
            solo=prepared(s,'moraine',(a,),20,'fixture-reward')
            self.assertFalse(s.bind_native_entity(solo,entity,WORLD,23))
            self.assertTrue(s.bind_native_entity(solo,fresh_entity,WORLD,23))
            self.assertTrue(box.bind(solo,WORLD,fresh_entity,fresh_mon,23))
            self.assertEqual(box.ingest(*packet(solo,fresh_entity,fresh_mon,fresh_event,24,(a,)),24),'fixture-staged')
            self.assertEqual(box.apply_fixture(s,solo,WORLD,25),'fixture-applied')
            self.assertIsNone(s.claim(25,28))
            self.assertEqual(s.record(Proof('solo-exit',solo,a,'return','server-spatial',26),WORLD,26),'complete')
            self.assertEqual(s.claim(26,29).player,a)
            self.assertIsNone(s.claim(26,29))
            s.close()

if __name__=='__main__':
    unittest.main()
