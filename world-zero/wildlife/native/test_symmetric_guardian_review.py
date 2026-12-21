import hmac
import sqlite3
import tempfile
import unittest
import uuid
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[2]/'encounters'))
from scheduler import SCHEMA as SCHEDULER
from canonical_party_admission import SCHEMA as PAIR
from symmetric_guardian_review import ReviewInbox,FORMAT,DRAFT_FORMAT,ARENA
from symmetric_guardian_reservation import SCHEMA as DRAFT,DraftIssuer
import hashlib

def u(n):return str(uuid.UUID(int=n))
KEY=bytes(range(32))
DRAFT_KEY=b"D"*32
RUN='a'*32

class ReviewTests(unittest.TestCase):
    def setUp(self):
        self.temp=tempfile.TemporaryDirectory()
        self.path=Path(self.temp.name)/'db.sqlite'
        self.db=sqlite3.connect(self.path)
        self.db.executescript(SCHEDULER+PAIR+DRAFT)
        self.db.execute('INSERT INTO symmetric_guardian_draft_key_scope VALUES(?,?)',('room-only',hashlib.sha256(DRAFT_KEY).hexdigest()))
        self.db.commit()
        self.inbox=ReviewInbox(self.db,KEY,DRAFT_KEY,fixture=True)
        self.seed(RUN)
    def tearDown(self):
        self.db.close();self.temp.cleanup()
    def seed(self,run,first=u(1),second=u(2),guard=u(3),site='whiteout'):
        self.db.execute('INSERT INTO runs(id,dungeon,world,stage,expires,started,observed,native_entity,native_bound_at,native_bound_size) VALUES(?,?,?,?,?,?,?,?,?,?)',
                        (run,site,'minecraft:overworld',3,200,100,110,guard,110,2))
        self.db.executemany('INSERT INTO roster(run,player) VALUES(?,?)',[(run,first),(run,second)])
        self.db.execute('INSERT INTO strict_party_attempts VALUES(?,2)',(run,))
        self.db.executemany('INSERT INTO canonical_pair_seat VALUES(?,?,?,10)',[(run,1,first),(run,2,second)])
        self.db.execute('INSERT INTO canonical_pair_ticket VALUES(?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)',
                        ('minecraft:overworld',1 if run==RUN else 2,run,run,'group',1,100,200,0,200,site,'articuno','none',b'x','x'))
        self.db.commit()
        self.draft(run,first,second,guard,u(4) if run==RUN else u(11),u(5) if run==RUN else u(12),u(6) if run==RUN else u(13))
    def draft(self,run,first,second,g,gm,s,sm):
        nonce=1 if run==RUN else 2
        raw='\n'.join(map(str,(DRAFT_FORMAT,run,'minecraft:overworld','whiteout',nonce,0,200,100,200,
            first,10,second,10,u(101),u(102),g,gm,s,sm,ARENA,hashlib.sha256(b'x').hexdigest()))).encode()
        self.db.execute('INSERT INTO symmetric_guardian_reservation_draft VALUES(?,?,?,?)',(run,hashlib.sha256(raw).hexdigest(),raw,hmac.digest(DRAFT_KEY,raw,'sha256').hex()))
        self.db.executemany('INSERT INTO symmetric_guardian_draft_identity VALUES(?,?)',[(v,run) for v in (g,gm,s,sm)])
        self.db.commit()
    def bind(self,run=RUN,first=u(1),second=u(2),g=u(3),gm=u(4),s=u(5),sm=u(6),now=120):
        return self.inbox.bind(run,'minecraft:overworld','whiteout',first,second,g,gm,s,sm,now)
    def payload(self,**kw):
        vals=dict(header=FORMAT,run=RUN,world='minecraft:overworld',site='whiteout',battle=u(7),first=u(1),second=u(2),
                  g=u(3),gm=u(4),s=u(5),sm=u(6),observed='130',gf='4',sf='5',a='attack',b='heal')
        vals.update(kw);return '\n'.join(vals.values()).encode()
    def ingest(self,payload,mac=None,now=140):
        return self.inbox.ingest(payload,mac or hmac.digest(KEY,payload,'sha256').hex(),now)
    def test_review_only_and_reopen(self):
        with self.assertRaises(PermissionError):ReviewInbox(self.db,KEY,DRAFT_KEY)
        self.assertTrue(self.bind())
        self.assertTrue(self.bind())
        self.assertEqual(self.ingest(self.payload()),'fixture-staged-only')
        self.assertEqual(self.db.execute('SELECT stage,victory_event FROM runs').fetchone(),(3,None))
        self.assertEqual(self.db.execute('SELECT count(*) FROM outbox').fetchone(),(0,))
        self.db.close();self.db=sqlite3.connect(self.path);self.inbox=ReviewInbox(self.db,KEY,DRAFT_KEY,fixture=True)
        self.assertEqual(self.ingest(self.payload()),'repeat')
        self.assertEqual(self.ingest(self.payload(battle=u(8))),'conflict')
        self.db.execute('DELETE FROM symmetric_guardian_draft_identity WHERE identity=?',(u(4),));self.db.commit()
        self.assertEqual(self.ingest(self.payload()),'rejected')
    def test_disallow_wrong_pair_or_legacy(self):
        self.assertFalse(self.bind(first=u(2),second=u(1)))
        self.assertFalse(self.bind(sm=u(4)))
        self.assertTrue(self.bind())
        for payload in (self.payload(header='ORIGINS-GUARDIAN-1'),self.payload(first=u(2),second=u(1)),
                        self.payload(sm=u(9)),self.payload(observed='119'),self.payload(observed='141'),
                        self.payload(a='heal'),self.payload(b='none'),self.payload(gf='-1')):
            self.assertEqual(self.ingest(payload),'rejected')
        self.assertEqual(self.ingest(self.payload(),'f'*64),'rejected')
        self.db.execute('UPDATE roster SET present=0 WHERE player=?',(u(2),));self.db.commit()
        self.assertEqual(self.ingest(self.payload()),'rejected')
    def test_all_drafts_must_be_independently_signed(self):
        with self.assertRaises(ValueError):ReviewInbox(self.db,KEY,KEY,fixture=True)
        self.db.execute("UPDATE symmetric_guardian_reservation_draft SET mac=?",('0'*64,));self.db.commit()
        self.assertFalse(self.bind())
        self.assertEqual(self.ingest(self.payload()),'rejected')

    def test_durable_burn(self):
        self.assertTrue(self.bind())
        self.seed('b'*32,u(8),u(9),u(10))
        self.assertFalse(self.bind('b'*32,u(8),u(9),u(10),u(11),u(12),u(6)))
        self.assertTrue(self.bind('b'*32,u(8),u(9),u(10),u(11),u(12),u(13)))
        self.db.execute('DELETE FROM symmetric_guardian_review_identity WHERE identity=?',(u(4),));self.db.commit()
        self.assertFalse(self.bind())
        self.assertEqual(self.ingest(self.payload()),'rejected')

class CanonicalEndToEnd(unittest.TestCase):
    def test_signed_canonical_entry_then_review_remains_stage_three(self):
        from scheduler import Scheduler,catalog,Proof,PHASES,SOURCES
        from canonical_party_admission import CanonicalPartyAdmission,Scope
        from test_canonical_party_admission import WORLD,DEPLOY,KEY as ENTRY_KEY,packet
        with tempfile.TemporaryDirectory() as d:
            scheduler=Scheduler(Path(d)/'actual.sqlite',catalog(),fixture=True)
            try:
                admission=CanonicalPartyAdmission(scheduler,ENTRY_KEY,{WORLD:Scope(DEPLOY,500,502)},fixture=True)
                self.assertTrue(admission.register_scope(WORLD))
                status,grant=admission.admit(*packet('moraine'),30,2000)
                self.assertEqual(status,'fixture-pair')
                for i in range(3):
                    self.assertEqual(scheduler.record(Proof(grant.run+str(i),grant.run,u(1),PHASES[i],SOURCES[i],30+i),
                                                      WORLD,30+i),'advanced')
                self.assertTrue(scheduler.bind_native_entity(grant.run,u(3),WORLD,33))
                draft=DraftIssuer(admission,DRAFT_KEY,fixture=True)
                self.assertIsNotNone(draft.draft(grant.run,u(101),u(102),u(3),u(4),u(5),u(6),34,2004))
                inbox=ReviewInbox(scheduler.db,KEY,DRAFT_KEY,fixture=True)
                self.assertTrue(inbox.bind(grant.run,WORLD,'moraine',u(1),u(2),u(3),u(4),u(5),u(6),34))
                payload='\n'.join((FORMAT,grant.run,WORLD,'moraine',u(7),u(1),u(2),u(3),u(4),u(5),u(6),
                                  '35','4','5','attack','heal')).encode()
                self.assertEqual(inbox.ingest(payload,hmac.digest(KEY,payload,'sha256').hex(),36),'fixture-staged-only')
                self.assertEqual(scheduler.db.execute('SELECT stage,victory_event FROM runs WHERE id=?',(grant.run,)).fetchone(),(3,None))
                self.assertEqual(scheduler.db.execute('SELECT count(*) FROM outbox').fetchone(),(0,))
            finally:scheduler.close()

if __name__=='__main__':unittest.main()
