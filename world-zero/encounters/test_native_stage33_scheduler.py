import hashlib,hmac,sqlite3,tempfile,unittest,os
from pathlib import Path
from native_stage33_scheduler import *
from scheduler import catalog,Scheduler
from native_stage33_event_spool import HEADER,ingest_exact

def uid(i):return f'{i:032x}'
def key(i):return bytes([i])*32
def sign(domain,value,k):
    raw=canonical([domain,value]);return raw,hmac.digest(k,raw,'sha256').hex()
class Native(unittest.TestCase):
    def setUp(self):
        self.t=tempfile.TemporaryDirectory();self.root=Path(self.t.name);self.path=self.root/'stage33-native.sqlite'
        self.scope=dict(deployment=uid(100),world=uid(101),archive=GEOMETRY,policy=POLICY,stage=STAGE,packset=PACKSET)
        self.keys={k:key(i+10) for i,k in enumerate(sorted(FAMILY))}
        self.auth=dict(scope=self.scope,keys={k:digest(v) for k,v in self.keys.items()},issued=100,expires=10000,review='explicit-native-stage33-canonical-scheduler-no-reward',catalogSha=CATALOG,installationProofSha='3'*64,nativeHostProofSha='4'*64)
        self.k=key(99);self.approval,self.mac=sign(DEPLOYMENT_DOMAIN,self.auth,self.k)
        self.s=self.open();self.counter=1000
        self.actor=uid(1);self.session=uid(2);self.roster=[dict(actor=self.actor,session=self.session,realm='zapdos',level=6,profileProofSha='5'*64)]
    def tearDown(self):self.s.close();self.t.cleanup()
    def open(self,now=100,path=None):
        return NativeStage33Scheduler(path or self.path,catalog(),self.approval,self.mac,self.k,digest(self.k),self.keys,now,explicit=True)
    def pkt(self,kind,run,t,payload,*,actor=None,session=None,scope=None):
        self.counter+=1
        v=dict(scope=scope or self.scope,kind=kind,run=run,event=uid(self.counter),actor=actor or self.actor,session=session or self.session,observed=t,payload=payload,nativeProofSha=digest(uid(self.counter).encode()))
        return (*sign(EVENT_DOMAIN,v,self.keys[PURPOSE[kind]]),PURPOSE[kind])
    def act(self,kind,run,t,payload,**kw):return self.s.ingest(*self.pkt(kind,run,t,payload,**kw),t)
    def clear(self,run,dungeon,start,guardian,mon,battle):
        self.assertEqual(self.act('admit',run,start,dict(dungeon=dungeon,roster=self.roster,expires=start+100)),'native-admitted')
        for i,kind in enumerate(('prepare','test','combine'),1):
            self.assertEqual(self.act(kind,run,start+i,dict(participants=[self.actor])),'advanced')
        self.assertEqual(self.act('bind',run,start+4,dict(guardianEntity=guardian,guardianPokemon=mon)),'native-bound')
        v=self.pkt('guardian',run,start+5,dict(guardianEntity=guardian,guardianPokemon=mon,battle=battle,participants=[self.actor],directContributionProofSha='2'*64))
        self.assertEqual(self.s.ingest(*v,start+5),'advanced')
        self.assertEqual(self.s.ingest(*v,start+6),'repeat')
        self.assertEqual(self.act('return',run,start+6,dict(participant=self.actor)),'complete')
        return v
    def test_nonfixture_stage3_6_restart_projection(self):
        self.assertFalse(self.s.fixture)
        with self.assertRaises(PermissionError):self.s.open('reedglass',WORLD,[],100,300)
        self.assertEqual(self.s.milestone(self.actor,'zapdos',100)['regionalMilestoneLevel'],0)
        self.assertEqual(self.act('admit',uid(201),101,dict(dungeon='fulgar',roster=self.roster,expires=200)),'rejected')
        v=self.clear(uid(202),'reedglass',110,uid(301),uid(302),uid(303))
        self.assertEqual(self.s.milestone(self.actor,'zapdos',116)['regionalMilestoneLevel'],3)
        self.s.close();self.s=self.open(117)
        self.assertEqual(self.s.ingest(*v,117),'repeat')
        self.clear(uid(203),'fulgar',120,uid(304),uid(305),uid(306))
        m=self.s.milestone(self.actor,'zapdos',126)
        self.assertEqual(m['regionalMilestoneLevel'],6);self.assertEqual(m['realm'],'Zapdos');self.assertEqual(len(m['nativeLineage']),2)
        self.assertEqual(self.s.db.execute('SELECT count(*) FROM outbox').fetchone(),(0,))
        self.s.close();self.s=self.open(127);self.assertEqual(self.s.milestone(self.actor,'zapdos',127)['schedulerMilestoneProofSha'],m['schedulerMilestoneProofSha'])
        self.s.db.execute('DELETE FROM proofs WHERE id=?',('cobblemon:'+native_id(uid(303)),));self.s.db.commit()
        self.assertIsNone(self.s.milestone(self.actor,'zapdos',128))
    def test_scope_auth_stale_identity_and_fixture_refusal(self):
        run=uid(210)
        p=self.pkt('admit',run,110,dict(dungeon='reedglass',roster=self.roster,expires=200))
        self.assertEqual(self.s.ingest(*p,151),'rejected')
        self.assertEqual(self.s.ingest(p[0],'0'*64,p[2],110),'rejected')
        self.assertEqual(self.s.ingest(p[0],p[1],'guardian',110),'rejected')
        scope=dict(self.scope,packset='0'*64)
        self.assertEqual(self.s.ingest(*self.pkt('admit',run,110,dict(dungeon='reedglass',roster=self.roster,expires=200),scope=scope),110),'rejected')
        self.assertEqual(self.s.ingest(*p,110),'native-admitted')
        self.assertEqual(self.act('prepare',run,111,dict(participants=[self.actor]),session=uid(88)),'rejected')
        self.assertEqual(self.act('guardian',run,111,dict(guardianEntity=uid(301),guardianPokemon=uid(302),battle=uid(303),participants=[self.actor],directContributionProofSha='2'*64)),'rejected')
        fixture=self.root/'fixture.sqlite';q=Scheduler(fixture,catalog(),fixture=True);q.close()
        with self.assertRaises(ValueError):self.open(110,fixture)
        self.assertEqual(self.s.db.execute('SELECT stage FROM runs').fetchall(),[(0,)])
    def test_monotonic_approval_renewal_and_old_receipts(self):
        v=self.clear(uid(202),'reedglass',110,uid(301),uid(302),uid(303))
        before=self.s.milestone(self.actor,'zapdos',116)
        self.s.close()
        old=(self.approval,self.mac)
        new=dict(self.auth,issued=9000,expires=20000)
        self.approval,self.mac=sign(DEPLOYMENT_DOMAIN,new,self.k)
        self.s=self.open(10001)
        after=self.s.milestone(self.actor,'zapdos',10001)
        self.assertEqual(before['schedulerMilestoneProofSha'],after['schedulerMilestoneProofSha'])
        self.assertEqual(self.s.ingest(*v,10001),'repeat')
        self.assertEqual(self.s.db.execute('SELECT count(*) FROM native33_approvals').fetchone(),(2,))
        self.approval,self.mac=old
        with self.assertRaises(ValueError):self.open(9001)
        self.s.db.execute('DELETE FROM native33_approvals WHERE digest=?',(digest(old[0]),));self.s.db.commit()
        self.assertIsNone(self.s.milestone(self.actor,'zapdos',10002))
    def test_unique_native_proof_and_expiry_release_original_seat(self):
        run=uid(205);p=self.pkt('admit',run,110,dict(dungeon='reedglass',roster=self.roster,expires=120))
        self.assertEqual(self.s.ingest(*p,110),'native-admitted')
        raw,mac,purpose=self.pkt('prepare',run,111,dict(participants=[self.actor]))
        other=json.loads(raw)[1];other['nativeProofSha']=json.loads(p[0])[1]['nativeProofSha']
        self.assertEqual(self.s.ingest(*sign(EVENT_DOMAIN,other,self.keys[purpose]),purpose,111),'rejected')
        self.assertEqual(self.s.ingest(raw,mac,purpose,111),'advanced')
        self.assertEqual(self.act('admit',uid(206),121,dict(dungeon='reedglass',roster=self.roster,expires=200)),'native-admitted')
        self.assertEqual(self.s.db.execute('SELECT status FROM runs WHERE id=?',(run,)).fetchone(),('expired',))
        self.assertEqual(self.s.db.execute('SELECT count(*) FROM native33_proof_burn').fetchone(),(3,))
    def test_pair_requires_both_original_actors_and_returns(self):
        self.roster.append(dict(actor=uid(7),session=uid(8),realm='zapdos',level=6,profileProofSha='6'*64))
        run=uid(207);members=[self.actor,uid(7)]
        self.assertEqual(self.act('admit',run,110,dict(dungeon='reedglass',roster=self.roster,expires=200)),'native-admitted')
        for i,k in enumerate(('prepare','test','combine'),1):
            self.assertEqual(self.act(k,run,110+i,dict(participants=members)),'advanced')
        self.assertEqual(self.act('bind',run,114,dict(guardianEntity=uid(301),guardianPokemon=uid(302))),'native-bound')
        p=dict(guardianEntity=uid(301),guardianPokemon=uid(302),battle=uid(303),participants=[self.actor],directContributionProofSha='2'*64)
        self.assertEqual(self.act('guardian',run,115,p),'rejected')
        p['participants']=members
        self.assertEqual(self.act('guardian',run,115,p),'advanced')
        self.assertEqual(self.act('return',run,116,dict(participant=self.actor)),'return-witnessed')
        self.assertEqual(self.s.milestone(self.actor,'zapdos',116)['regionalMilestoneLevel'],0)
        self.assertEqual(self.act('return',run,117,dict(participant=uid(7)),actor=uid(7),session=uid(99)),'rejected')
        self.assertEqual(self.act('return',run,117,dict(participant=uid(7)),actor=uid(7),session=uid(8)),'complete')
        self.assertEqual(self.s.milestone(self.actor,'zapdos',117)['regionalMilestoneLevel'],3)
        self.assertEqual(self.s.milestone(uid(7),'zapdos',117)['regionalMilestoneLevel'],3)
        self.assertEqual(self.s.db.execute('SELECT count(*) FROM outbox').fetchone(),(0,))
    def test_capstone_requires_original_pair_and_native_egg(self):
        self.roster=[dict(self.roster[0],level=10),dict(actor=uid(7),session=uid(8),realm='zapdos',level=10,profileProofSha='6'*64)]
        members=[self.actor,uid(7)]
        def complete_pair(run,dungeon,start,base,egg=False):
            self.assertEqual(self.act('admit',run,start,dict(dungeon=dungeon,roster=self.roster,expires=start+100)),'native-admitted')
            for i,k in enumerate(('prepare','test','combine'),1):
                self.assertEqual(self.act(k,run,start+i,dict(participants=members)),'advanced')
            self.assertEqual(self.act('bind',run,start+4,dict(guardianEntity=uid(base),guardianPokemon=uid(base+1))),'native-bound')
            p=dict(guardianEntity=uid(base),guardianPokemon=uid(base+1),battle=uid(base+2),participants=members,directContributionProofSha='2'*64)
            self.assertEqual(self.act('guardian',run,start+5,p),'advanced')
            if egg:
                self.assertEqual(self.act('return',run,start+6,dict(participant=self.actor)),'rejected')
                self.assertEqual(self.act('egg',run,start+6,dict(participants=[self.actor])),'rejected')
                self.assertEqual(self.act('egg',run,start+6,dict(participants=members)),'advanced')
            self.assertEqual(self.act('return',run,start+7,dict(participant=self.actor)),'return-witnessed')
            self.assertEqual(self.act('return',run,start+8,dict(participant=uid(7)),actor=uid(7),session=uid(8)),'complete')
        self.assertEqual(self.act('admit',uid(201),101,dict(dungeon='thunderhead',roster=self.roster[:1],expires=200)),'rejected')
        complete_pair(uid(220),'reedglass',110,320)
        complete_pair(uid(221),'fulgar',130,323)
        complete_pair(uid(222),'thunderhead',150,326,True)
        self.assertEqual(self.s.db.execute('SELECT sealed FROM egg_seals WHERE run=?',(uid(222),)).fetchone(),(1,))
        self.assertEqual(self.s.db.execute('SELECT count(*) FROM milestone_clears WHERE run=?',(uid(222),)).fetchone(),(2,))
        self.assertEqual(self.s.db.execute('SELECT count(*) FROM outbox').fetchone(),(0,))
        self.assertEqual(self.s.db.execute('SELECT count(*) FROM realm_ownership').fetchone(),(0,))
        self.assertEqual(self.s.milestone(self.actor,'zapdos',159)['regionalMilestoneLevel'],6)
    def test_exact_private_event_spool(self):
        raw,mac,purpose=self.pkt('admit',uid(210),110,dict(dungeon='reedglass',roster=self.roster,expires=200))
        event=json.loads(raw)[1]['event'];root=self.root/'spool';root.mkdir(mode=0o700)
        p=root/f'native33-event-{event}.review'
        def write(data):
            p.write_bytes(data);p.chmod(0o600)
        exact=b'\n'.join((HEADER,purpose.encode(),str(len(raw)).encode(),mac.encode(),raw))
        write(exact);self.assertEqual(ingest_exact(self.s,root,event,110),'native-admitted')
        self.assertEqual(ingest_exact(self.s,root,event,110),'repeat')
        p.chmod(0o644);self.assertEqual(ingest_exact(self.s,root,event,110),'rejected')
        write(exact.replace(b'\nadmission\n',b'\nguardian\n',1));self.assertEqual(ingest_exact(self.s,root,event,110),'rejected')
        write(exact);p.unlink();p.symlink_to(self.path)
        self.assertEqual(ingest_exact(self.s,root,event,110),'rejected')
    @unittest.skipUnless(os.getenv('ORIGINS_NATIVE33_SPOOL_FIXTURE'),'exact compiled Java synthetic transport not supplied')
    def test_compiled_java_cross_language_event(self):
        root=Path(os.environ['ORIGINS_NATIVE33_SPOOL_FIXTURE']).resolve()
        self.assertEqual(ingest_exact(self.s,root,uid(1001),110),'native-admitted')
        self.assertEqual(ingest_exact(self.s,root,uid(1001),110),'repeat')
        self.assertEqual(self.s.db.execute('SELECT stage,native_entity FROM runs WHERE id=?',(uid(210),)).fetchone(),(0,None))
if __name__=='__main__':unittest.main()
