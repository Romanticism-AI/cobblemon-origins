"""Actual stock mock disconnect + real native saved region absence, then
strict detached worker release with independent fixture-only HMAC signers.
No authenticated native seats, no production flush signer or reward grant.
Fresh or exact retained GameTest output; never substitutes invented saved NBT.
"""
import json,os,re,unittest
from zipfile import ZipFile
from pathlib import Path
from xml.etree import ElementTree
from test_selected_guardian_schedule import Test as StrictTest
from test_selected_guardian_journal import key,uid,sign
from selected_guardian_journal import DEPLOYMENT,PERMIT,PAIR,GEOS,PARTS,RETIRE,canonical,digest,signed
from selected_guardian_worker import SelectedGuardianWorker,APPROVAL,ROOM,SURVEY
from selected_guardian_online_retirement import OnlineRetirement,STAGE,EXPORT,EXPORT_LATER
from selected_guardian_retirement import FLUSH
from selected_guardian_retirement_lane import GuardianSavedRetirementLane,APPROVAL as LANE
from selected_guardian_failure_review import GuardianFailureReview,APPROVAL as REVIEW,DOMAIN as FAILURE_REVIEW
from selected_guardian_failure_transport import GuardianFailureTransport,GuardianFailureSupervisor,Config,APPROVAL as TRANSPORT,FLUSH_PREFIX,NOTICE,NOTICE_PREFIX
UUID=r'([0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12})'
class Relay(StrictTest):
    def test_actual_native_saved_absence_detached_release(self):self._run(False)
    def test_typed_failure_transport_actual_saved_absence(self):self._run(True)
    def test_separate_clocked_supervisor_actual_saved_absence(self):self._run("clock")
    def _run(self,transport_mode):
        path=os.getenv('ORIGINS_GUARDIAN_DISCONNECT_ABSENCE_FIXTURE')
        if path:root=Path(path).resolve(strict=True)
        else:
            # Exact retained 13KB native saved proof (not a synthetic world).
            evidence=Path(__file__).resolve().parents[1]/'qa/evidence';archive=evidence/'Dec23-Native-Guardian-Disconnect-Saved-Entity-Roster-OFF.zip'
            self.assertEqual(digest(archive.read_bytes()),'00fe7ae58c90fc5a30be1baa66e4b645c40f5e98e4978c88f3c39eb4af42f3f8')
            root=self.path.parent/'retained-native-proof';world=root/'world';world.mkdir(parents=True)
            with ZipFile(archive) as z:
                raw=z.read('receipt.json');manifest=json.loads(raw);names=['level.dat',*(x[0] for x in manifest['nativeEntityRegionScans'])]
                self.assertEqual(set(z.namelist()),{'receipt.json',*names})
                for name in names:
                    self.assertTrue(name=='level.dat' or re.fullmatch(r'entities/r\.-?[0-9]+\.-?[0-9]+\.mca',name));dest=world/name;dest.parent.mkdir(parents=True,exist_ok=True);dest.write_bytes(z.read(name))
                (root/'receipt.json').write_bytes(raw)
            stem=evidence/'Dec23-Native-Guardian-Disconnect-Saved-Absence-GameTest-OFF'
            (root/'native-gametest.log').write_bytes(stem.with_suffix('.log').read_bytes());(root/'gametest.xml').write_bytes(stem.with_suffix('.xml').read_bytes())
        raw=(root/'receipt.json').read_bytes();v=json.loads(raw);log=(root/'native-gametest.log').read_bytes();xml=(root/'gametest.xml').read_bytes()
        self.assertEqual(digest(log),v['logSha256']);self.assertEqual(digest(xml),v['reportSha256'])
        self.assertTrue(v['actualNativeSavedAbsenceObserved'] and v['actualNativeForcedSaveObserved'] and v['actualIrreversibleInterruptionObserved'])
        self.assertFalse(v['actualNativeVictoryObserved'] or v['actualDurableRetirementObserved'] or v['nativeAuthenticationObserved'] or v['nativeRewardObserved'])
        cases=ElementTree.fromstring(xml).findall('.//testcase');self.assertEqual(len(cases),1);self.assertIsNone(cases[0].find('failure'));self.assertIsNone(cases[0].find('error'))
        lines=v['lifecycle'];m=re.fullmatch(r'IDENTITIES first='+UUID+r' second='+UUID+r' firstLead='+UUID+r' secondLead='+UUID+r' guardianEntity='+UUID+r' guardianPokemon='+UUID+r' supportEntity='+UUID+r' supportPokemon='+UUID,next(x for x in lines if x.startswith('IDENTITIES ')))
        self.assertIsNotNone(m);a,b,l1,l2,e1,p1,e2,p2=[x.replace('-','') for x in m.groups()]
        self.assertTrue(any(x.startswith('COMPLETE ') and x.endswith('terminalVictory=false noFaint=true irreversible=true') for x in lines))
        disk_tick=v['nativeSavedClock'];removed=saved=v['nativeFlushTick'];self.assertGreaterEqual(disk_tick,saved);self.assertGreaterEqual(removed,30)
        # Reinitialize strict detached approval to real fixture world clock,
        # rather than changing actual saved NBT bytes or faking native time.
        self.j.close();self.path=self.path.with_name('actual-absence.sqlite');self.now=removed-30
        av=json.loads(self.approval)[1];av.update(issued=self.now,expires=self.now+30000);self.approval,self.mac=sign(DEPLOYMENT,av,key(99));self.j=self.open();self.physical=self.open_physical()
        n=self.now;runtime='f'*64;boot=uid(900);wa,wt=sign(APPROVAL,dict(scope=self.scope,physicalApproval=self.physical.approvalPin,dueKey=digest(key(74)),runtimeSha=runtime,issued=n,expires=n+9999,review='explicit-corrected-guardian-worker-no-native-dispatch'),key(75))
        worker=SelectedGuardianWorker(self.j,self.physical,wa,wt,key(75),key(74),runtime,n,explicit=True)
        def survey(run,nonce,native,session,when):
            common=dict(scope=self.scope,run=run,nonce=nonce,site='moraine',mode='pair')
            roster=[dict(actor=x,session=y,lead=z,realm='articuno',level=3,root=r,species='cobblemon:'+s,className='Guardian',profileProofSha=digest(('DETACHED mock profile '+x).encode())) for x,y,z,r,s in zip((a,b),session,(l1,l2),('F026','F001'),('squirtle','geodude'))]
            transitions=[[name,when+i,role] for i,(name,role) in enumerate(zip(('start','prepare','test','combine'),(1,1,2,1)),1)]
            anchors='f244f6a02348a0cb5153e71b0964b0841aa50afd4d1fe6fc01d160f18349579e';puzzle=digest(canonical(['ORIGINS-STAGE33-NATIVE-ORDERED-PUZZLE-V1',self.scope,run,native,anchors,transitions]))
            sv=dict(**common,nativeNonce=native,roster=roster,started=when,observed=when+4,expires=when+500,anchors=anchors,transitions=transitions,currentPuzzleProofSha=puzzle,nativeAuthProofSha=digest(b'DETACHED mock no real auth'))
            return common,sign(SURVEY,sv,self.keys['survey'])
        common,(sr,st)=survey(uid(100),uid(101),1,(uid(2),uid(5)),n);pr,pt=worker.accept_survey(sr,st,n+5);p=signed(pr,pt,self.keys['permit'],PERMIT);seats=p['seats']
        entities=[[e1,p1],[e2,p2]]
        prepared=dict(**common,permitSha=digest(pr),selection=PAIR,geometry=GEOS['pair'],specimens=entities,prepared=n+6,observed=n+6)
        rr,rt=sign(PARTS['prepared'],prepared,self.keys['spawn']);worker.accept_prepared(rr,rt,n+6);worker.due('insertion',p['run'],digest(rr),n+6,n+8)
        rr,rt=sign(PARTS['bound'],dict(prepared,observed=n+8),self.keys['spawn']);worker.accept_bound(rr,rt,n+9);worker.due('battle',p['run'],digest(rr),n+9,n+12)
        auth=OnlineRetirement(self.j,key(81),key(82),key(83),explicit=True)
        la,lt=sign(LANE,dict(scope=self.scope,runtimeSha=runtime,workerApprovalSha=digest(wa),flushKey=digest(key(81)),stageKey=digest(key(82)),exportKey=digest(key(83)),issued=n,expires=n+9999,review='explicit-native-guardian-saved-retirement-no-reward'),key(84))
        lane=GuardianSavedRetirementLane(worker,auth,la,lt,key(84),n,explicit=True)
        fa,ft=sign(REVIEW,dict(scope=self.scope,runtimeSha=runtime,retirementLaneSha=digest(la),reviewKey=digest(key(86)),issued=n,expires=n+9999,review='explicit-native-guardian-failure-review-no-removal-or-release'),key(85))
        review=GuardianFailureReview(lane,fa,ft,key(85),key(86),n,explicit=True)
        approved,approved_tag=review.issue(p['run'],'disconnect',boot,saved,saved+30)
        if os.getenv('ORIGINS_GUARDIAN_FAILURE_REVIEW_WIRE'):
            Path(os.environ['ORIGINS_GUARDIAN_FAILURE_REVIEW_WIRE']).write_text(json.dumps({'raw':approved.hex(),'tag':approved_tag,'key':key(86).hex()}))
        w=signed(approved,approved_tag,key(86),FAILURE_REVIEW);self.assertEqual((w['seats'],w['specimens'],w['permitSha']),(seats,entities,digest(pr)))
        for args in ((p['run'],'disconnect',boot,saved,saved+121),(p['run'],'disconnect',self.scope['world'],saved,saved+30),(p['run'],'victory',boot,saved,saved+30)):
            with self.assertRaises(ValueError):review.issue(*args)
        self.assertEqual(self.j.db.execute('SELECT count(*) FROM selected_active_seat').fetchone(),(2,))
        flush=dict(scope=self.scope,run=p['run'],nonce=p['nonce'],permitSha=digest(pr),reason='disconnect',seats=seats,specimens=entities,removed=removed,saved=saved,boot=boot,safeOriginalSeatsSha=digest(b'DETACHED mock seats safety no real auth'))
        fr,ftag=sign(FLUSH,flush,key(81));live=(root/'world').resolve(strict=True);stat=live.stat();stage=dict(scope=self.scope,boot=boot,rootPathSha=digest(str(live).encode()),rootDevice=str(stat.st_dev),rootInode=str(stat.st_ino),issuedTick=removed-1,expiresTick=saved+100,nativeInstallationProofSha=digest(b'DETACHED mock installation'))
        sr,st=sign(STAGE,stage,key(82))
        # Native stop alone cannot release or grant. Old session remains
        # held across process reopen; replacement session cannot admit yet.
        self.assertEqual(self.j.db.execute('SELECT count(*) FROM selected_active_seat').fetchone(),(2,))
        with self.assertRaises(ValueError):lane.release(None,saved)
        self.j.close();self.j=self.open();self.physical=self.open_physical();worker=SelectedGuardianWorker(self.j,self.physical,wa,wt,key(75),key(74),runtime,saved,explicit=True);auth=OnlineRetirement(self.j,key(81),key(82),key(83),explicit=True);lane=GuardianSavedRetirementLane(worker,auth,la,lt,key(84),saved,explicit=True)
        rows=signed(*worker.room_frame(saved,boot),key(74),ROOM)['rows'];self.assertEqual(len(rows),2);self.assertTrue(all(x[3]=='started' for x in rows))
        if transport_mode:
            review=GuardianFailureReview(lane,fa,ft,key(85),key(86),saved,explicit=True)
            dirs=[self.path.parent/name for name in ('native-reviews','native-flushes','native-exports')]
            for folder in dirs:folder.mkdir(mode=0o700)
            config=Config(*dirs,live,boot,runtime);ta,tt=sign(TRANSPORT,dict(scope=self.scope,runtimeSha=runtime,boot=boot,reviewApprovalSha=digest(fa),reviewsPathSha=digest(str(dirs[0]).encode()),flushesPathSha=digest(str(dirs[1]).encode()),exportsPathSha=digest(str(dirs[2]).encode()),livePathSha=digest(str(live).encode()),issued=n,expires=n+9999,review='explicit-private-guardian-failure-transport-no-reward'),key(87))
            transport=GuardianFailureTransport(review,config,ta,tt,key(87),saved,explicit=True)
            if transport_mode=='clock':
                # Actual ClockSource reader against independently signed
                # DETACHED fixture clock (not a real native boot). Its host
                # is an identity-only fixture; production requires the
                # existing fully provisioned Host constructor.
                from corrected_capture_runtime_loop import ClockSource,DOMAIN as ACTIVE_CLOCK,BOOTSTRAP,FILE as CLOCK_FILE
                from corrected_capture_runtime_worker_host import Host,PrivateRoot as ClockRoot
                from types import SimpleNamespace
                clockdir=self.path.parent/'detached-clock';clockdir.mkdir(mode=0o700)
                stagedir=self.path.parent/'detached-stage';stagedir.mkdir(mode=0o700)
                stagefile=stagedir/'current.stage';stagefile.write_bytes(canonical(dict(raw=sr.hex(),tag=st)));stagefile.chmod(0o600)
                clock=object.__new__(ClockSource);host=object.__new__(Host);host.boot=boot;host.pop=SimpleNamespace(j=self.j,physical=self.physical,scope=self.scope);clock.host=host;clock.root=ClockRoot(clockdir);clock.key=key(88)
                def tick(t,cb,bootstrap=False):
                    c,ct=sign(BOOTSTRAP if bootstrap else ACTIVE_CLOCK,dict(scope=self.scope,boot=boot,tick=t,callbackTick=cb),key(88));f=clockdir/'current.clock';f.write_bytes(canonical([CLOCK_FILE,dict(raw=c.hex(),tag=ct)]));f.chmod(0o600)
                sup=GuardianFailureSupervisor(transport,clock,stagefile,explicit=True)
                notice={k:flush[k] for k in ('scope','boot','run','nonce','permitSha','reason','seats','specimens')};notice['observed']=removed-2
                nr,nt=sign(NOTICE,notice,key(81));np=dirs[1]/(digest((NOTICE_PREFIX+digest(nr)).encode())+'.receipt');np.write_bytes(canonical(dict(raw=nr.hex(),tag=nt)));np.chmod(0o600)
                tick(n+12,1,True);self.assertTrue(sup.step()['bootstrap']);self.assertEqual(list(dirs[0].iterdir()),[])
                tick(removed-2,2);report=sup.step();self.assertFalse(report['bootstrap']);self.assertEqual(len(report['notices']),1);self.assertEqual(len(report['reviews']),1);review_file=Path(report['reviews'][0]);self.assertTrue(review_file.exists())
            else:
                review_file=transport.publish_review(p['run'],'disconnect',removed-1,removed+30)

            if transport_mode!='clock':self.assertEqual(transport.publish_review(p['run'],'disconnect',removed-1,removed+30),review_file)
            if os.getenv('ORIGINS_GUARDIAN_FAILURE_TRANSPORT_WIRE'):
                out=Path(os.environ['ORIGINS_GUARDIAN_FAILURE_TRANSPORT_WIRE']);out.mkdir(mode=0o700,exist_ok=True);dest=out/review_file.name;dest.write_bytes(review_file.read_bytes());dest.chmod(0o600)
                (out/'fixture.json').write_text(json.dumps({'scope':self.scope,'boot':boot,'runtime':runtime,'reviewKey':key(86).hex(),'reviewPin':digest(key(86)),'flushKey':key(81).hex(),'flushPin':digest(key(81)),'receipt':review_file.name}))
            flush_file=dirs[1]/(digest((FLUSH_PREFIX+digest(fr)).encode())+'.receipt')
            flush_file.write_bytes(canonical(dict(raw=fr.hex(),tag='0'*64)));flush_file.chmod(0o600)
            with self.assertRaises(ValueError):transport.process_flush(flush_file,sr,st,saved)
            self.assertEqual(self.j.db.execute('SELECT count(*) FROM selected_active_seat').fetchone(),(2,))
            flush_file.write_bytes(canonical(dict(raw=fr.hex(),tag=ftag)))
            if transport_mode=='clock':
                # Native publisher advances after the saved flush, before the
                # artifact worker sees it. Current stage alone cannot cover
                # the older save. A tampered/mismatched predecessor stays held.
                advanced=max(disk_tick,saved+1);late=dict(stage,issuedTick=advanced,expiresTick=advanced+100);lr,ltag=sign(STAGE,late,key(82))
                stagefile.write_bytes(canonical(dict(raw=lr.hex(),tag=ltag)))
                history=stagedir/f"stage-{stage['issuedTick']}.lease"
                bad=dict(stage,nativeInstallationProofSha=digest(b'DETACHED unrelated installation'));br,btag=sign(STAGE,bad,key(82))
                history.write_bytes(canonical(dict(raw=br.hex(),tag=btag)));history.chmod(0o600)
                tick(advanced,3);self.assertEqual(sup.step()['flush'],'held');self.assertEqual(self.j.db.execute('SELECT count(*) FROM selected_active_seat').fetchone(),(2,))
                history.write_bytes(canonical(dict(raw=sr.hex(),tag='0'*64)));tick(advanced+1,4);self.assertEqual(sup.step()['flush'],'held')
                history.write_bytes(canonical(dict(raw=sr.hex(),tag=st)));tick(advanced+2,5);self.assertEqual(sup.step()['flush'],'retired');self.assertIsNone(sup.step())
                tick(advanced+3,6,True)
                with self.assertRaises(ValueError):sup.step()
            else:self.assertEqual(transport.process_flush(flush_file,sr,st,disk_tick),'retired')
            self.assertEqual(transport.process_flush(flush_file,sr,st,disk_tick),'replay')
            self.j.close();self.j=self.open();self.physical=self.open_physical()
            worker=SelectedGuardianWorker(self.j,self.physical,wa,wt,key(75),key(74),runtime,saved,explicit=True);auth=OnlineRetirement(self.j,key(81),key(82),key(83),explicit=True);lane=GuardianSavedRetirementLane(worker,auth,la,lt,key(84),saved,explicit=True);review=GuardianFailureReview(lane,fa,ft,key(85),key(86),saved,explicit=True)
            transport=GuardianFailureTransport(review,config,ta,tt,key(87),saved,explicit=True)
            self.assertEqual(transport.process_flush(flush_file,sr,st,disk_tick),'replay')
        else:
            with self.assertRaises(ValueError):auth.export(live,self.path.parent/'wrong',fr,'0'*64,sr,st,saved)
            if disk_tick>saved:
                with self.assertRaises(ValueError):auth.export(live,self.path.parent/'future-native-save',fr,ftag,sr,st,saved)
            snap=auth.export(live,self.path.parent/'saved',fr,ftag,sr,st,disk_tick)
            domain,manifest=json.loads(snap.manifest)
            self.assertEqual(domain,EXPORT_LATER if disk_tick>saved else EXPORT)
            if disk_tick>saved:
                self.assertEqual(manifest['nativeSavedTick'],disk_tick)
                # Even an independently signed manifest cannot invent an
                # observed clock different from the actual copied native NBT.
                from dataclasses import replace
                wrong,wrong_tag=sign(EXPORT_LATER,dict(manifest,nativeSavedTick=disk_tick-1),key(83))
                with self.assertRaises(ValueError):auth.issue(replace(snap,manifest=wrong,manifest_tag=wrong_tag),disk_tick)
            self.assertEqual(lane.release(snap,disk_tick),'retired')

        closed=advanced+2 if transport_mode=='clock' else disk_tick
        self.assertEqual(signed(*worker.room_frame(closed,boot),key(74),ROOM)['rows'],[])
        with self.assertRaises(ValueError):self.j.retained_terminal(p['run'],closed)
        with self.assertRaises(ValueError):self.j.retained_completion(p['run'],closed)
        self.assertEqual(self.j.db.execute('SELECT count(*) FROM selected_milestone').fetchone(),(0,))
        _,(sr,st)=survey(uid(200),uid(201),2,(uid(22),uid(55)),closed+1);fresh,tag=worker.accept_survey(sr,st,closed+6)
        fresh=signed(fresh,tag,self.keys['permit'],PERMIT);self.assertEqual(fresh['seats'],[[a,uid(22),l1],[b,uid(55),l2]])
        self.assertEqual(self.j.db.execute('SELECT count(*) FROM selected_active_seat').fetchone(),(2,))
if __name__=='__main__':unittest.main()
