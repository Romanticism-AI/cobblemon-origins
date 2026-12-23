"""Strict corrected native survey -> future insertion/battle due, detached only."""
import tempfile,unittest
from pathlib import Path
from selected_guardian_journal import *
from test_selected_guardian_journal import uid,key,sign
from corrected_physical_mode_fence import CorrectedPhysicalModeFence,APPROVAL,MODES,POLICY as FENCE_POLICY

class Test(unittest.TestCase):
    def setUp(self):
        self.t=tempfile.TemporaryDirectory()
        self.path=Path(self.t.name)/'strict.sqlite';self.now=2**34
        self.scope=dict(deployment=uid(90),world=uid(91),archive='60f6fb65d47625e172bd1fa30ecf02b56b9fe2e152927be467a9bc515f01eeba',stage='cd68335d96df7496d6d5f538fc29127c3f7a4b7fbbe517ddc0ebb94a3ef15a65',packset=PACKSET,policy=POLICY,geometryBasis=GEOMETRY,pairSelection=PAIR,soloSelection=SOLO)
        self.keys={k:key(i+10) for i,k in enumerate(('permit','admission','spawn','terminal','completion','survey'))}
        self.approval,self.mac=sign(DEPLOYMENT,dict(scope=self.scope,keys={k:digest(v) for k,v in self.keys.items()},issued=self.now,expires=self.now+30000,review='explicit-selected-corrected-native-guardian-terminal-no-reward',installationProofSha='1'*64,rawWitnessRetentionSha='2'*64,puzzleInstallationSha='3'*64,nativeHostProofSha='4'*64),key(99))
        self.j=self.open();self.physical=self.open_physical()
    def open(self):return SelectedJournal(self.path,self.approval,self.mac,key(99),self.keys,self.now,explicit=True)
    def open_physical(self):
        r,t=sign(APPROVAL,dict(scope=self.scope,policySha=FENCE_POLICY,review='explicit-corrected-physical-mode-fence-no-activation',fenceKey=digest(key(71)),modes=sorted(MODES),issued=self.now,expires=self.now+9999),key(70))
        return CorrectedPhysicalModeFence(self.j,r,t,key(70),key(71),self.now,explicit=True)
    def tearDown(self):self.j.close();self.t.cleanup()
    def fixture(self,worker=None,file_worker=None):
        n=self.now
        roster=[dict(actor=uid(1),session=uid(2),lead=uid(3),realm='zapdos',level=10,root='F003',species='cobblemon:magikarp',className='Warrior',profileProofSha='5'*64)]
        seats=[[r[x] for x in ('actor','session','lead')] for r in roster]
        base=dict(scope=self.scope,run=uid(100),nonce=uid(101),site='reedglass',mode='solo')
        p=dict(**base,seats=seats,issued=n+5,expires=n+120)
        pr,pt=sign(PERMIT,p,self.keys['permit'])
        transitions=[[s,n+i,1] for i,s in enumerate(('start','prepare','test','combine'),1)]
        anchors='f244f6a02348a0cb5153e71b0964b0841aa50afd4d1fe6fc01d160f18349579e'
        proof=digest(canonical(['ORIGINS-STAGE33-NATIVE-ORDERED-PUZZLE-V1',self.scope,p['run'],1,anchors,transitions]))
        sv=dict(**base,nativeNonce=1,roster=roster,started=n,observed=n+4,expires=n+120,anchors=anchors,transitions=transitions,currentPuzzleProofSha=proof,nativeAuthProofSha='8'*64)
        sr,st=sign('ORIGINS-STAGE33-CORRECTED-GUARDIAN-SURVEY-V1',sv,self.keys['survey'])
        a=dict(**base,roster=roster,observed=n+5,surveyProofSha=digest(sr),nativeAuthProofSha='8'*64,currentPuzzleProofSha=proof)
        ar,at=sign(ADMISSION,a,self.keys['admission'])
        with self.assertRaises(ValueError):self.j.admit(pr,pt,ar,at,n+5,physical=self.physical)
        if worker is not None:
            self.assertEqual(worker.accept_survey(sr,st,n+5),(pr,pt));self.assertEqual(worker.accept_survey(sr,st,n+6),(pr,pt))
            if file_worker is not None:self.assertEqual(file_worker('ORIGINS-STAGE33-CORRECTED-GUARDIAN-SURVEY-V1',sr,st,n+6)['kind'],'permit')
        else:
            self.assertEqual(self.j.register_survey(sr,st,n+4),digest(sr))
            self.j.admit(pr,pt,ar,at,n+5,physical=self.physical)
        v=dict(**base,permitSha=digest(pr),selection=SOLO,geometry=GEOS['reed-solo'],specimens=[[uid(100000),uid(100001)]],prepared=n+6,observed=n+6)
        r,t=sign(PARTS['prepared'],v,self.keys['spawn'])
        if worker is not None:self.assertEqual(worker.accept_prepared(r,t,n+6),v['run'])
        else:self.j.prepared(r,t,n+6,physical=self.physical)
        return v,digest(r),seats
    def test_worker_native_schedule_signed_exact(self):
        from selected_guardian_worker import SelectedGuardianWorker,GuardianFileWorker,APPROVAL as WAPP,DUE,FILE,ACK
        n=self.now;a,t=sign(WAPP,dict(scope=self.scope,physicalApproval=self.physical.approvalPin,dueKey=digest(key(74)),runtimeSha='f'*64,issued=n,expires=n+9999,review='explicit-corrected-guardian-worker-no-native-dispatch'),key(75))
        w=SelectedGuardianWorker(self.j,self.physical,a,t,key(75),key(74),'f'*64,n,explicit=True)
        root=self.path.parent/'guardian-files';root.mkdir(mode=0o700);files=GuardianFileWorker(w,root,explicit=True)
        def file_worker(domain,raw,tag,now):
            source=digest(raw);p=root/(digest(('origins-guardian-lifecycle/'+source).encode())+'.receipt')
            p.write_bytes((FILE+'\n'+'f'*64+'\n'+domain+'\n'+tag+'\n'+str(len(raw))+'\n').encode()+raw);p.chmod(0o600)
            self.assertEqual(files.process(p,now),source)
            a=root/(digest(('origins-guardian-lifecycle-ack/'+source).encode())+'.receipt');v=json.loads(a.read_bytes());return signed(bytes.fromhex(v['raw']),v['tag'],key(74),ACK)
        v,prep,_=self.fixture(w,file_worker)
        raw,tag=w.due('insertion',v['run'],prep,n+6,n+8)
        self.assertEqual(signed(raw,tag,key(74),DUE)['due'],n+8)
        self.assertEqual(w.due('insertion',v['run'],prep,n+6,n+8),(raw,tag))
        pr,pt=sign(PARTS['prepared'],v,self.keys['spawn']);self.assertEqual(file_worker(PARTS['prepared'],pr,pt,n+6)['kind'],'due')
        with self.assertRaises(ValueError):w.due('insertion',v['run'],prep,n+6,n+9)
        b,bt=sign(PARTS['bound'],dict(v,observed=n+8),self.keys['spawn']);self.assertEqual(w.accept_bound(b,bt,n+9),v['run'])
        raw,tag=w.due('battle',v['run'],digest(b),n+9,n+12);self.assertEqual(signed(raw,tag,key(74),DUE)['sourceSha'],digest(b))
        self.assertEqual(file_worker(PARTS['bound'],b,bt,n+9)['kind'],'due')
        report=files.poll(n+10,uid(900));self.assertEqual(report['accepted'],());self.assertTrue(report['roomFrame'].exists())
        self.j.close();self.j=self.open();self.physical=self.open_physical()
        w=SelectedGuardianWorker(self.j,self.physical,a,t,key(75),key(74),'f'*64,n,explicit=True)
        self.assertEqual(w.due('battle',v['run'],digest(b),n+10,n+12),(raw,tag))
    def test_complete_room_control_missing_seat_refuses_and_restart_holds(self):
        from selected_guardian_worker import SelectedGuardianWorker,GuardianFileWorker,APPROVAL as WAPP,ROOM
        n=self.now;a,t=sign(WAPP,dict(scope=self.scope,physicalApproval=self.physical.approvalPin,dueKey=digest(key(74)),runtimeSha='f'*64,issued=n,expires=n+9999,review='explicit-corrected-guardian-worker-no-native-dispatch'),key(75))
        def opened():return SelectedGuardianWorker(self.j,self.physical,a,t,key(75),key(74),'f'*64,n,explicit=True)
        w=opened();boot=uid(901);root=self.path.parent/'guardian-room';root.mkdir(mode=0o700)
        def frame(now,worker=w):
            raw,tag=worker.room_frame(now,boot);v=signed(raw,tag,key(74),ROOM)
            self.assertEqual((v['scope'],v['boot'],v['observed'],v['expires']),(self.scope,boot,now,now+12));return v['rows']
        self.assertEqual(frame(n),[])
        v,prep,seats=self.fixture(w);run=v['run'];who=seats[0][:2]
        self.assertEqual(frame(n+6),[[*who,run,'prepared']])
        files=GuardianFileWorker(w,root,explicit=True);dest=files.room_frame(n+6,boot)
        wrap=json.loads(dest.read_bytes());self.assertEqual(signed(bytes.fromhex(wrap['raw']),wrap['tag'],key(74),ROOM)['rows'],[[*who,run,'prepared']])
        self.j.db.execute('DELETE FROM selected_active_seat WHERE run=?',(run,))
        with self.assertRaises(ValueError):w.room_frame(n+7,boot)
        self.j.db.execute('INSERT INTO selected_active_seat VALUES(?,?,?,?)',(*seats[0],run))
        self.j.close();self.j=self.open();self.physical=self.open_physical();w=opened()
        self.assertEqual(frame(n+7,w),[[*who,run,'prepared']])
        self.j.db.execute("UPDATE selected_run SET state='retired' WHERE run=?",(run,))
        self.j.db.execute('DELETE FROM selected_active_seat WHERE run=?',(run,))
        with self.assertRaises(ValueError):w.room_frame(n+8,boot)
        self.j.db.execute("UPDATE selected_run SET state='prepared' WHERE run=?",(run,))
        self.j.db.execute('INSERT INTO selected_active_seat VALUES(?,?,?,?)',(*seats[0],run))
        q=dict(scope=self.scope,run=run,nonce=v['nonce'],seats=seats,permitSha=v['permitSha'],reason='cancelled',observed=n+8,nativeAbsenceSha='a'*64,safeOriginalSeatsSha='b'*64)
        self.j.retire(*sign(RETIRE,q,self.keys['completion']),n+8)
        self.assertEqual(frame(n+8,w),[])
        with self.assertRaises(ValueError):w.room_frame(n+9,self.scope['world'])
    def test_future_schedule_reopen_and_exact_terminal(self):
        n=self.now;v,prep,seats=self.fixture();run=v['run']
        with self.assertRaises(ValueError):self.j.start_insertion(run,n+8)
        for due in (n+7,n+27,n+120):
            with self.assertRaises(ValueError):self.j.schedule_insertion(run,prep,n+6,due)
        with self.assertRaises(ValueError):self.j.schedule_insertion(run,'1'*64,n+6,n+8)
        self.assertEqual(self.j.schedule_insertion(run,prep,n+6,n+8),n+8)
        self.j.close();self.j=self.open();self.physical=self.open_physical()
        self.assertEqual(self.j.schedule_insertion(run,prep,n+6,n+8),n+8)
        with self.assertRaises(ValueError):self.j.schedule_insertion(run,prep,n+6,n+9)
        for wrong in (n+7,n+9):
            with self.assertRaises(ValueError):self.j.bound(*sign(PARTS['bound'],dict(v,observed=wrong),self.keys['spawn']),wrong)
        b,bt=sign(PARTS['bound'],dict(v,observed=n+8),self.keys['spawn']);self.j.bound(b,bt,n+9)
        with self.assertRaises(ValueError):self.j.start_battle(run,n+10)
        with self.assertRaises(ValueError):self.j.schedule_battle(run,digest(b),n+9,n+10)
        self.assertEqual(self.j.schedule_battle(run,digest(b),n+9,n+11),n+11)
        self.j.close();self.j=self.open();self.physical=self.open_physical()
        self.assertEqual(self.j.schedule_battle(run,digest(b),n+9,n+11),n+11)
        with self.assertRaises(ValueError):self.j.schedule_battle(run,digest(b),n+9,n+12)
        t={k:v[k] for k in ('scope','run','site','mode','nonce','permitSha','selection','geometry','specimens')}
        t.update(battle=uid(200000),seats=seats,spawned=n+8,started=n+11,ended=n+20,observed=n+20,faints=[1],modes=['attack'],changes=[['attack','first','guardian','tackle',1,20,0]])
        with self.assertRaises(ValueError):self.j.terminal(*sign(TERMINAL,dict(t,started=n+12),self.keys['terminal']),n+20,physical=self.physical)
        raw,tag=sign(TERMINAL,t,self.keys['terminal']);self.assertEqual(self.j.terminal(raw,tag,n+20,physical=self.physical),'terminal')
        deadline=n+20+13200
        q=dict(scope=self.scope,run=run,nonce=v['nonce'],seats=seats,permitSha=v['permitSha'],terminalSha=digest(raw),terminalTick=n+20,reason='return-window-expired',deadline=deadline,observed=deadline,nativeAbsenceSha='a'*64,safeOriginalSeatsSha='b'*64)
        with self.assertRaises(ValueError):self.j.abandon_unreturned(*sign(ABANDON,dict(q,observed=deadline-1),self.keys['completion']),deadline-1)
        self.assertEqual(self.j.db.execute('SELECT COUNT(*) FROM selected_active_seat').fetchone(),(1,))
        ar,at=sign(ABANDON,q,self.keys['completion']);self.assertEqual(self.j.abandon_unreturned(ar,at,deadline),'abandoned-unreturned')
        self.assertEqual(self.j.abandon_unreturned(ar,at,deadline+1),'replay')
        self.assertEqual(self.j.db.execute('SELECT COUNT(*) FROM selected_active_seat').fetchone(),(0,))
        self.assertEqual(self.j.retained_terminal(run,deadline+1)['nativeTerminalProofSha'],digest(raw))
        with self.assertRaises(ValueError):self.j.retained_completion(run,deadline+1)

if __name__=='__main__':unittest.main()
