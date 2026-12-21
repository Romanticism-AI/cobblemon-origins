"""Closed fixture symbolic dungeon mail -> independently signed save receipt."""
import hmac
import sqlite3
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase,main
from scheduler import Scheduler,Participant,Proof,PHASES,SOURCES,catalog
from reward_mailbox import Mailbox
from native_mail_withdrawal import Withdrawals,FORMAT

OWNER='12345678-90ab-cdef-0001-000000000001'
DEPLOY='12345678-90ab-cdef-0001-000000000002'
WORLD='minecraft:overworld'
POLICY='fixture:trial-v1'
KEY=b'M'*32
APPROVED={(OWNER,WORLD):DEPLOY}
PLANS={(WORLD,'moraine',POLICY):(('fixture:badge',1),('fixture:sample',3))}

def earn(s,at):
    p=Participant(OWNER,3,'articuno')
    run=s.open('moraine',WORLD,[p],at,at+100,POLICY)
    for i in range(3):
        assert s.record(Proof(run+str(i),run,OWNER,PHASES[i],SOURCES[i],at+i),WORLD,at+i)=='advanced'
    assert s.bind_native_entity(run,run+'-e',WORLD,at+3)
    assert s.record(Proof(run+'-v',run,OWNER,'guardian','native-victory',at+4,run+'-e',(OWNER,)),WORLD,at+4)=='advanced'
    assert s.record(Proof(run+'-r',run,OWNER,'return','server-spatial',at+5),WORLD,at+5)=='complete'

def saved(claim,digest='f'*64,**change):
    fields=dict(owner=claim.owner,deployment=claim.deployment,receipt=claim.receipt,intent=claim.intent,
                payload=claim.payload_digest,generation=str(claim.next_generation),digest=digest)
    fields.update(change)
    raw='\n'.join([FORMAT,*fields.values()]).encode('ascii')
    return raw,hmac.digest(KEY,raw,'sha256').hex()

class Tests(TestCase):
    def test_two_mail_withdrawals_serialized_reopen_and_ack(self):
        with TemporaryDirectory() as d:
            path=Path(d)/'mail.sqlite';s=Scheduler(path,catalog(),fixture=True)
            earn(s,10);earn(s,20)
            mail=Mailbox(s,PLANS,fixture=True)
            first,second=mail.dispatch(30)
            with self.assertRaises(PermissionError):Withdrawals(mail,KEY,APPROVED)
            w=Withdrawals(mail,KEY,APPROVED,fixture=True)
            self.assertTrue(w.enroll_fixture(OWNER,WORLD,7,'a'*64))
            self.assertEqual(w.begin(second.receipt,OWNER,WORLD,6,'a'*64,'b'*64),('stale',None))
            status,intent=w.begin(first.receipt,OWNER,WORLD,7,'a'*64,'b'*64)
            self.assertEqual(status,'fixture-intent')
            self.assertEqual(w.begin(second.receipt,OWNER,WORLD,7,'a'*64,'b'*64),('occupied',None))
            self.assertEqual(w.begin(first.receipt,OWNER,WORLD,7,'a'*64,'c'*64),('conflict',None))
            s.close();s=Scheduler(path,catalog(),fixture=True);mail=Mailbox(s,PLANS,fixture=True)
            w=Withdrawals(mail,KEY,APPROVED,fixture=True)
            self.assertEqual(w.begin(first.receipt,OWNER,WORLD,7,'a'*64,'b'*64),('repeat',intent))
            for wrong in (dict(owner=DEPLOY),dict(generation='7'),dict(intent='d'*64),
                          dict(payload='d'*64),dict(deployment=OWNER),dict(receipt=second.receipt),dict(digest='a'*64)):
                with self.subTest(wrong=wrong):self.assertEqual(w.acknowledge(*saved(intent,**wrong)),'rejected')
            raw,mac=saved(intent)
            self.assertEqual(w.acknowledge(raw,'0'*64),'rejected')
            with s.db:s.db.execute("CREATE TRIGGER fail_ack BEFORE UPDATE OF acknowledged ON fixture_mail_withdrawal "
                                  "BEGIN SELECT RAISE(ABORT,'fixture interruption'); END")
            with self.assertRaises(sqlite3.IntegrityError):w.acknowledge(raw,mac)
            self.assertEqual(s.db.execute('SELECT generation,digest FROM fixture_mail_save_owner').fetchone(),(7,'a'*64))
            with s.db:s.db.execute('DROP TRIGGER fail_ack')
            self.assertEqual(w.acknowledge(raw,mac),'fixture-save-acknowledged')
            self.assertEqual(w.acknowledge(raw,mac),'repeat')
            self.assertEqual(w.acknowledge(*saved(intent,'e'*64)),'conflict')
            status,next_intent=w.begin(second.receipt,OWNER,WORLD,8,'f'*64,'c'*64)
            self.assertEqual(status,'fixture-intent')
            self.assertEqual(w.acknowledge(*saved(next_intent,'e'*64)),'fixture-save-acknowledged')
            self.assertEqual(w.acknowledge(raw,mac),'repeat')
            self.assertEqual(w.begin(first.receipt,OWNER,WORLD,7,'a'*64,'b'*64),('acknowledged',intent))
            self.assertEqual(s.db.execute('SELECT count(*) FROM fixture_mail_withdrawal WHERE acknowledged=1').fetchone(),(2,))
            s.close()

    def test_damaged_mail_or_lineage_never_start_or_ack(self):
        with TemporaryDirectory() as d:
            s=Scheduler(Path(d)/'mail.sqlite',catalog(),fixture=True);earn(s,10)
            mail=Mailbox(s,PLANS,fixture=True);m=mail.dispatch(20)[0]
            w=Withdrawals(mail,KEY,APPROVED,fixture=True)
            self.assertTrue(w.enroll_fixture(OWNER,WORLD,7,'a'*64))
            with s.db:s.db.execute('UPDATE fixture_dungeon_mail SET return_event=? WHERE receipt=?',('other',m.receipt))
            self.assertEqual(w.begin(m.receipt,OWNER,WORLD,7,'a'*64,'b'*64),('rejected',None))
            with s.db:s.db.execute('UPDATE fixture_dungeon_mail SET return_event=? WHERE receipt=?',(m.return_event,m.receipt))
            _,intent=w.begin(m.receipt,OWNER,WORLD,7,'a'*64,'b'*64)
            with s.db:s.db.execute('DELETE FROM proofs WHERE id=?',(m.return_event,))
            self.assertEqual(w.acknowledge(*saved(intent)),'rejected')
            self.assertEqual(s.db.execute('SELECT acknowledged FROM fixture_mail_withdrawal').fetchone(),(0,))
            s.close()

if __name__=='__main__':main()
