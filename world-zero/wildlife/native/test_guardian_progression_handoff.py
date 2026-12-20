"""Exercise native fixture handoff through the actual durable dungeon scheduler."""
import hmac
from pathlib import Path
import sqlite3
import sys
from tempfile import TemporaryDirectory
import unittest
from uuid import UUID

sys.path.insert(0,str(Path(__file__).resolve().parents[2]))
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
            got={s.claim(17,22)[2],s.claim(17,22)[2]}
            self.assertEqual(got,{a,b})
            self.assertIsNone(s.claim(17,22))
            self.assertEqual(inbox.apply_fixture(s,run,WORLD,18),'repeat')
            s.close()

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
            self.assertEqual({s.claim(51,60)[2:],s.claim(51,60)[2:]},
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


if __name__=='__main__':
    unittest.main()
