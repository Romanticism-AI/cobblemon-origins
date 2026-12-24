"""Detached end-to-end terminal-only worker transport. Synthetic NBT and clock
are deliberately isolated; no authenticated player or actual native flush.
"""
import gzip,json,os,unittest
from uuid import UUID
from types import SimpleNamespace
from test_selected_guardian_unreturned_review import Test as ReviewFixture,key,uid,sign
from selected_guardian_journal import *
from selected_guardian_retirement import FLUSH
from selected_guardian_online_retirement import STAGE
from selected_guardian_unreturned_transport import GuardianUnreturnedTransport,GuardianUnreturnedSupervisor,Config,APPROVAL,NOTICE,NOTICE_PREFIX,FLUSH_PREFIX
from selected_guardian_unreturned_review import DOMAIN
from selected_guardian_failure_transport import GuardianFailureTransport,Config as FailureConfig,APPROVAL as FAILURE_TRANSPORT
from test_saved_absence import root,compound,integer,long,region,ordinary,pokemon

class Test(ReviewFixture):
    def test_clocked_terminal_only_transport_no_reward(self):
        from corrected_capture_runtime_loop import ClockSource,DOMAIN as ACTIVE_CLOCK,BOOTSTRAP,FILE as CLOCK_FILE
        from corrected_capture_runtime_worker_host import Host,PrivateRoot as ClockRoot
        n=self.now;boot=uid(901);w,f,u,_,_=self._review()
        t,sha=self._pair_terminal(w,'reedglass',0);terminal=t['observed'];deadline=terminal+13200
        dirs=[self.path.parent/name for name in ('unreturned-reviews','unreturned-flushes','unreturned-exports','native-live')]
        for p in dirs:p.mkdir(mode=0o700)
        reviews,flushes,exports,live=dirs;(live/'entities').mkdir(mode=0o700)
        config=Config(*dirs,boot,'f'*64)
        failure_dirs=[self.path.parent/name for name in ('failure-reviews','failure-flushes','failure-exports')]
        for p in failure_dirs:p.mkdir(mode=0o700)
        fc=FailureConfig(*failure_dirs,live,boot,'f'*64)
        fa,ft=sign(FAILURE_TRANSPORT,dict(scope=self.scope,runtimeSha='f'*64,boot=boot,reviewApprovalSha=digest(f.pin[0]),reviewsPathSha=digest(str(failure_dirs[0]).encode()),flushesPathSha=digest(str(failure_dirs[1]).encode()),exportsPathSha=digest(str(failure_dirs[2]).encode()),livePathSha=digest(str(live).encode()),issued=n,expires=n+24000,review='explicit-private-guardian-failure-transport-no-reward'),key(90))
        failure=GuardianFailureTransport(f,fc,fa,ft,key(90),terminal,explicit=True)
        ta,tt=sign(APPROVAL,dict(scope=self.scope,runtimeSha='f'*64,boot=boot,reviewApprovalSha=digest(u.pin[0]),failureTransportSha=digest(failure.pin[0]),reviewsPathSha=digest(str(reviews).encode()),flushesPathSha=digest(str(flushes).encode()),exportsPathSha=digest(str(exports).encode()),livePathSha=digest(str(live).encode()),issued=n,expires=n+24000,review='explicit-private-guardian-unreturned-transport-no-reward'),key(89))
        transport=GuardianUnreturnedTransport(u,config,ta,tt,key(89),terminal,explicit=True,failure_transport=failure)
        clockdir=self.path.parent/'detached-clock';clockdir.mkdir(mode=0o700);stagedir=self.path.parent/'detached-stage';stagedir.mkdir(mode=0o700);stagefile=stagedir/'current.stage'
        clock=object.__new__(ClockSource);host=object.__new__(Host);host.boot=boot;host.pop=SimpleNamespace(j=self.j,physical=self.physical,scope=self.scope);clock.host=host;clock.root=ClockRoot(clockdir);clock.key=key(91)
        def tick(now,callback,bootstrap=False):
            c,ct=sign(BOOTSTRAP if bootstrap else ACTIVE_CLOCK,dict(scope=self.scope,boot=boot,tick=now,callbackTick=callback),key(91));p=clockdir/'current.clock';p.write_bytes(canonical([CLOCK_FILE,dict(raw=c.hex(),tag=ct)]));p.chmod(0o600)
        sup=GuardianUnreturnedSupervisor(transport,clock,stagefile,explicit=True)
        notice={k:t[k] for k in ('scope','run','nonce','permitSha','seats','specimens')};notice.update(boot=boot,reason='return-window-expired',terminalSha=sha,terminalTick=terminal,observed=terminal+1)
        nr,nt=sign(NOTICE,notice,key(81));np=flushes/(digest((NOTICE_PREFIX+digest(nr)).encode())+'.receipt')
        np.write_bytes(canonical(dict(raw=nr.hex(),tag=nt)));np.chmod(0o600)
        tick(terminal,1,True);self.assertTrue(sup.step()['bootstrap']);self.assertFalse(list(reviews.iterdir()))
        tick(terminal+1,2);report=sup.step();self.assertEqual(len(report['notices']),1);self.assertFalse(report['reviews'])
        tick(deadline-1,3);self.assertFalse(sup.step()['reviews'])
        tick(deadline,4);report=sup.step();self.assertEqual(len(report['reviews']),1);review_path=Path(report['reviews'][0])
        wrap=json.loads(review_path.read_bytes());rv=signed(bytes.fromhex(wrap['raw']),wrap['tag'],key(88),DOMAIN);self.assertEqual((rv['terminalSha'],rv['deadline']),(sha,deadline))
        self.assertEqual(self.j.db.execute('SELECT count(*) FROM selected_active_seat').fetchone(),(2,))
        if os.getenv('ORIGINS_TERMINAL_REVIEW_FILE_FIXTURE'):
            out=Path(os.environ['ORIGINS_TERMINAL_REVIEW_FILE_FIXTURE']);out.mkdir(mode=0o700);dest=out/review_path.name;dest.write_bytes(review_path.read_bytes());dest.chmod(0o600)
            (out/'fixture.json').write_text(json.dumps(dict(scope=self.scope,boot=boot,runtime='f'*64,reviewKey=key(88).hex(),reviewPin=digest(key(88)),flushKey=key(81).hex(),flushPin=digest(key(81)),receipt=review_path.name)))
        # Exact signed terminal-only native FLUSH fixture; independent
        # artifact scan must still reject an alias or a false reason.
        saved=deadline+1;disk=saved+1
        fields={k:notice[k] for k in ('scope','boot','run','nonce','permitSha','reason','terminalSha','terminalTick','seats','specimens')};fields.update(deadline=deadline,removed=saved,saved=saved,safeOriginalSeatsSha='a'*64)
        fr,ft=sign(FLUSH,fields,key(81));fp=flushes/(digest((FLUSH_PREFIX+digest(fr)).encode())+'.receipt')
        fp.write_bytes(canonical(dict(raw=fr.hex(),tag='0'*64)));fp.chmod(0o600)
        st=live.stat();stage=dict(scope=self.scope,boot=boot,rootPathSha=digest(str(live).encode()),rootDevice=str(st.st_dev),rootInode=str(st.st_ino),issuedTick=deadline,expiresTick=deadline+1200,nativeInstallationProofSha=digest(b'detached installation'))
        sr,stag=sign(STAGE,stage,key(82));stagefile.write_bytes(canonical(dict(raw=sr.hex(),tag=stag)));stagefile.chmod(0o600)
        (live/'level.dat').write_bytes(gzip.compress(root(compound('Data',integer('DataVersion',3955)+long('Time',disk)))))
        path=live/'entities/r.0.0.mca';path.write_bytes(region([pokemon(UUID(int=77),UUID(hex=t['specimens'][0][1]))]))
        tick(disk,5);self.assertEqual(sup.step()['flush'],'held')
        fp.write_bytes(canonical(dict(raw=fr.hex(),tag=ft)));tick(disk+1,6);self.assertEqual(sup.step()['flush'],'held');self.assertEqual(self.j.db.execute('SELECT count(*) FROM selected_active_seat').fetchone(),(2,))
        path.write_bytes(region([ordinary(UUID(int=77))]));tick(disk+2,7);self.assertEqual(sup.step()['flush'],'abandoned-unreturned');self.assertIsNone(sup.step())
        self.assertEqual(transport.process_flush(fp,sr,stag,disk+2),'replay')
        self.assertEqual(self.j.db.execute('SELECT count(*) FROM selected_active_seat').fetchone(),(0,));self.assertEqual(self.j.db.execute("SELECT state FROM selected_run WHERE run=?",(t['run'],)).fetchone(),('abandoned-unreturned',))
        self.assertEqual(self.j.retained_terminal(t['run'],disk+2)['nativeTerminalProofSha'],sha)
        with self.assertRaises(ValueError):self.j.retained_completion(t['run'],disk+2)
        self.assertEqual(self.j.db.execute("SELECT count(*) FROM selected_milestone WHERE run=?",(t['run'],)).fetchone(),(0,))
        self.assertEqual(self.j.db.execute("SELECT count(*) FROM selected_retire WHERE run=?",(t['run'],)).fetchone(),(0,))
if __name__=='__main__':unittest.main()
