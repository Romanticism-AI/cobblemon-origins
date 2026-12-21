import hashlib,tempfile,unittest,sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[2]/'encounters'))
from scheduler import Scheduler,Participant,Proof,catalog,PHASES,SOURCES
from guardian_inbox import Inbox
from reedglass_solo_fixture_promotion import ReedglassStockFixturePromotion
from test_limited_solo_review_reader import u,sign
from limited_solo_review_reader import OLD_MAP,SOLO_OLD_PIN,LATER,SOLO_LATE_PIN,STAGES
WORLD='minecraft:overworld'
KEY=b'R'*32
class Solo(unittest.TestCase):
    def setUp(self):
        self.t=tempfile.TemporaryDirectory();self.root=Path(self.t.name).resolve();self.path=self.root/'game.sqlite';self.spool=self.root/'spool';self.spool.mkdir(mode=0o700)
        self.s=Scheduler(self.path,catalog(),fixture=True)
        self.binding=Inbox(self.s.db,b'B'*32,catalog(),fixture=True)
        self.pin=hashlib.sha256(KEY).hexdigest()
    def tearDown(self):self.s.close();self.t.cleanup()
    def ready(self):
        run=self.s.open('reedglass',WORLD,[Participant(u(2),3,'zapdos')],100,200)
        for i in range(3):self.assertEqual(self.s.record(Proof('fixture-'+str(i),run,u(2),PHASES[i],SOURCES[i],100+i),WORLD,100+i),'advanced')
        self.assertTrue(self.s.bind_native_entity(run,u(4),WORLD,103))
        self.assertTrue(self.binding.bind(run,WORLD,u(4),u(5),104))
        return run
    def publish(self,run,stage=None,clone=False,dispatched='105'):
        domain='ORIGINS-REEDGLASS-SOLO-'+('' if stage is None else 'LATE-STAGE-')
        i=[u(1),run,OLD_MAP if stage is None else LATER,SOLO_OLD_PIN if stage is None else SOLO_LATE_PIN]
        if stage is not None:i+=['|'.join((stage,STAGES[stage]['archive'],STAGES[stage]['packset']))]
        d=[domain+'DISPATCH-1',*i,u(2),u(3),u(4),u(5),'180',dispatched,'1234']
        r=[domain+'REVIEW-1',*i,u(6),u(2),u(3),u(4),u(5),'1250','120','8','review-only-no-reward']
        if clone:d[0]=domain.replace('SOLO-','LIMITED-SOLO-SCENARIO-')+'DISPATCH-1'
        for ext,v in (('.dispatch',d),('.review',r)):
            p=self.spool/f'reedglass-solo-{run}{ext}';p.write_bytes(sign(v,KEY));p.chmod(0o600)
    def test_real_scheduler_fixture_reopen_once(self):
        run=self.ready();self.publish(run,'31')
        with self.assertRaises(PermissionError):ReedglassStockFixturePromotion(self.s,self.binding,KEY,self.pin,'31')
        with self.assertRaises(ValueError):ReedglassStockFixturePromotion(self.s,self.binding,self.binding.key,hashlib.sha256(self.binding.key).hexdigest(),'31',fixture=True)
        bridge=ReedglassStockFixturePromotion(self.s,self.binding,KEY,self.pin,'31',fixture=True)
        wrong=ReedglassStockFixturePromotion(self.s,self.binding,KEY,self.pin,'32',fixture=True)
        self.assertEqual(wrong.promote(self.spool,run,WORLD,121),'rejected')
        self.assertEqual(bridge.promote(self.spool,run,WORLD,121),'fixture-promoted')
        self.assertEqual(self.s.db.execute('SELECT stage FROM runs WHERE id=?',(run,)).fetchone(),(4,))
        self.assertEqual(bridge.promote(self.spool,run,WORLD,121),'repeat')
        self.assertEqual(self.s.record(Proof('return',run,u(2),'return','server-spatial',122),WORLD,122),'complete')
        self.s.close();self.s=Scheduler(self.path,catalog(),fixture=True);self.binding=Inbox(self.s.db,b'B'*32,catalog(),fixture=True)
        bridge=ReedglassStockFixturePromotion(self.s,self.binding,KEY,self.pin,'31',fixture=True)
        self.assertEqual(bridge.promote(self.spool,run,WORLD,123),'repeat')
        self.assertEqual(self.s.db.execute('SELECT count(*) FROM milestone_clears WHERE run=?',(run,)).fetchone(),(1,))
        self.assertEqual(self.s.db.execute('SELECT count(*) FROM outbox').fetchone(),(0,))
        self.s.db.execute('DELETE FROM proofs WHERE id=?',('cobblemon:'+u(6),));self.s.db.commit()
        self.assertEqual(bridge.promote(self.spool,run,WORLD,123),'conflict')
    def test_reject_clone_stale_bound_and_pair(self):
        run=self.ready();bridge=ReedglassStockFixturePromotion(self.s,self.binding,KEY,self.pin,None,fixture=True)
        self.publish(run,clone=True);self.assertEqual(bridge.promote(self.spool,run,WORLD,121),'rejected')
        self.publish(run,dispatched='103');self.assertEqual(bridge.promote(self.spool,run,WORLD,121),'rejected')
        self.publish(run)
        self.s.db.execute('INSERT INTO roster(run,player,present) VALUES(?,?,0)',(run,u(7)));self.s.db.commit()
        self.assertEqual(bridge.promote(self.spool,run,WORLD,121),'rejected')
        self.assertEqual(self.s.db.execute('SELECT stage FROM runs WHERE id=?',(run,)).fetchone(),(3,))
if __name__=='__main__':unittest.main()
