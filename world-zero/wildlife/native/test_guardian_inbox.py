import hmac, os, sqlite3, unittest, uuid
from pathlib import Path
from guardian_inbox import Inbox

RUN='1'*32
WORLD='minecraft:overworld'
KEY=b'X'*32
CATALOG={'dungeons':[{'id':'s','admission':{'partyMinimum':2}}]}
def u(i):return str(uuid.UUID(int=i))
ENTITY,MON,EVENT=u(11),u(12),u(13)

def packet(run=RUN,world=WORLD,entity=ENTITY,mon=MON,event=EVENT,at=200,players=(u(1),u(2))):
    raw='\n'.join(['ORIGINS-GUARDIAN-1',run,world,entity,mon,'cobblemon:'+event,str(at),u(1),','.join(players)]).encode()
    return raw,hmac.digest(KEY,raw,'sha256').hex()

class Receipt(unittest.TestCase):
    def setUp(self):
        self.db=sqlite3.connect(':memory:')
        self.db.executescript("""CREATE TABLE runs(id TEXT PRIMARY KEY, world TEXT, stage INTEGER, status TEXT,
            expires INTEGER,native_entity TEXT,started INTEGER,observed INTEGER,dungeon TEXT);
        CREATE TABLE roster(run TEXT,player TEXT,present INTEGER);""")
        self.seed(RUN,ENTITY)
        self.inbox=Inbox(self.db,KEY,CATALOG,fixture=True)
    def seed(self,run,entity):
        with self.db:
            self.db.execute("INSERT INTO runs VALUES(?,?,3,'running',230,?,150,180,'s')",(run,WORLD,entity))
            self.db.executemany("INSERT INTO roster VALUES(?,?,1)",[(run,u(i)) for i in (1,2)])
    def test_default_disabled(self):
        with self.assertRaises(PermissionError):Inbox(self.db,KEY,CATALOG)
    def test_one_per_run_and_event(self):
        self.assertTrue(self.inbox.bind(RUN,WORLD,ENTITY,MON,200))
        self.assertFalse(self.inbox.bind(RUN,WORLD,ENTITY,u(77),200))
        self.assertEqual(self.inbox.ingest(*packet(),200),'fixture-staged')
        self.assertEqual(self.inbox.ingest(*packet(),200),'repeat')
        self.assertEqual(self.inbox.ingest(*packet(event=u(14)),200),'conflict')
        other='2'*32
        self.seed(other,u(21))
        self.assertTrue(self.inbox.bind(other,WORLD,u(21),u(22),200))
        self.assertEqual(self.inbox.ingest(*packet(run=other,entity=u(21),mon=u(22)),200),'conflict')
        self.assertEqual(self.db.execute('SELECT stage FROM runs WHERE id=?',(RUN,)).fetchone(),(3,))
        self.assertEqual(self.db.execute('SELECT fixture FROM native_guardian_inbox').fetchall(),[(1,)])
    def test_negative_receipts(self):
        self.assertFalse(self.inbox.bind(RUN,WORLD,u(88),MON,200))
        self.assertEqual(self.inbox.ingest(*packet(),200),'rejected')
        self.assertTrue(self.inbox.bind(RUN,WORLD,ENTITY,MON,200))
        for case in (dict(world='minecraft:the_nether'),dict(mon=u(17)),dict(entity=u(19)),dict(at=170),
                     dict(at=201),dict(players=(u(1),)),dict(players=(u(1),u(3))),dict(players=(u(1),u(1)))):
            self.assertEqual(self.inbox.ingest(*packet(**case),200),'rejected')
        self.assertEqual(self.inbox.ingest(packet()[0], '0'*64,200),'rejected')
        self.assertEqual(self.inbox.ingest(*packet(),230),'rejected')
        with self.db:self.db.execute('UPDATE roster SET present=0 WHERE player=?',(u(2),))
        self.assertEqual(self.inbox.ingest(*packet(),200),'rejected')
    @unittest.skipUnless(os.getenv('ORIGINS_JAVA_FIXTURE'), 'cross-language only with compiled fixture output')
    def test_java_python_canonical_bytes(self):
        data,sig=Path(os.environ['ORIGINS_JAVA_FIXTURE']).read_text().strip().split(':')
        self.assertEqual((bytes.fromhex(data),sig),packet())
        self.assertTrue(self.inbox.bind(RUN,WORLD,ENTITY,MON,200))
        self.assertEqual(self.inbox.ingest(bytes.fromhex(data),sig,200),'fixture-staged')
