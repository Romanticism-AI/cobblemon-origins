"""Synthetic signed native command issuer, same actual SQLite worker; no authenticated client."""
import json,os,subprocess
from test_selected_faction_worker import Faction
from test_selected_guardian_journal import uid,key,sign
from selected_faction_membership_issuer import *
from selected_guardian_rewards import SelectedRewards
class Issuer(Faction):
    def setUp(self):
        super().setUp();a=dict(scope=self.scope,workerApprovalSha=digest(self.w.approval[0]),runtimeSha=self.w.runtime,nativeRequestKey=digest(key(89)),ledgerKey=digest(key(92)),providerKey=digest(key(86)),issued=self.now,expires=self.now+8000,review='explicit-authenticated-public-faction-create-join-leave-no-party-inference')
        self.issuer_approval=sign(APPROVAL,a,key(93));self.issuer=MembershipIssuer(self.w,*self.issuer_approval,key(93),key(89),key(92),self.now,explicit=True)
    def request(self,actor,session,realm,action,arg,nonce,when,*,boot=None):
        return sign(REQUEST,dict(scope=self.scope,boot=boot or self.boot,nonce=uid(nonce),actor=uid(actor),session=uid(session),realm=realm,profileKind='earned',phase='HUNT_XP',characterLevel=10,profileRevision=5,profileProofSha='a'*64,playerFileSha='b'*64,action=action,arg=arg,observed=when),key(89))
    def cmd(self,*args,**kw):
        raw,tag=self.request(*args,**kw);when=args[-1];r,t=self.issuer.process(raw,tag,when,self.boot);return signed(r,t,key(92),REPLY)
    def test_native_command_creation_join_leave_and_reconnect(self):
        t=self.now+1
        r=self.cmd(1,2,'zapdos','create','Storm Watch',10000,t);self.assertEqual(r['result'],'created');group=r['group']['faction']
        self.assertEqual(self.cmd(4,5,'articuno','join',group,10001,t)['result'],'unknown_group')
        self.assertEqual(self.cmd(4,5,'zapdos','join',group,10002,t+1)['result'],'joined')
        self.assertEqual(self.cmd(4,5,'zapdos','create','Another Group',10003,t+2)['result'],'already_member')
        self.assertEqual(self.cmd(7,8,'zapdos','list','none',10004,t+2)['groups'],[dict(faction=group,name='Storm Watch')])
        self.assertEqual(self.cmd(4,15,'zapdos','heartbeat','none',10005,t+3)['result'],'member')
        with self.assertRaises(ValueError):self.issuer.process(*self.request(4,5,'zapdos','heartbeat','none',10006,t+2),t+4,self.boot)
        self.assertEqual(self.cmd(4,15,'zapdos','leave','none',10007,t+4)['result'],'left');self.assertEqual(self.cmd(4,15,'zapdos','heartbeat','none',10008,t+5)['result'],'not_member')
        self.assertIsNone(self.issuer._assignment(uid(9)));self.assertEqual(self.issuer._assignment(uid(4))[0]['faction'],'none')
        self.assertEqual(self.j.db.execute('SELECT COUNT(*) FROM selected_faction_public_group').fetchone(),(1,))
        with self.assertRaises(ValueError):self.w.ingest(*self.event(7,8,'zapdos',5999,1,803,t+5),t+5)
    def test_actual_selected_original_duo_issued_memberships_and_global_winner(self):
        n=self.now+100
        group=self.cmd(1,2,'zapdos','create','Storm Watch',10010,n)['group']['faction'];self.cmd(4,5,'zapdos','join',group,10011,n);self.cmd(7,8,'zapdos','join',group,10012,n)
        def bind(p,a,r,when):self.assertIsNotNone(self.w.bind_admitted(p['run'],when,self.boot))
        end,run=self.capstone(0,300,120,bind)
        for actor,session,nonce in [(1,2,10013),(4,5,10014),(7,8,10015)]:self.assertEqual(self.cmd(actor,session,'zapdos','heartbeat','none',nonce,end)['result'],'member')
        self.assertEqual({r['actor'] for r in self.rows(end)},{uid(1),uid(4),uid(7)})
        newboot=uid(901);raw,tag=self.w.frame(end,newboot);self.assertEqual(signed(raw,tag,key(87),"ORIGINS-CORRECTED-FACTION-NATIVE-CONTROL-V1")['rows'],[])
        self.cmd(7,8,'zapdos','leave','none',10016,end+1);self.assertEqual({r['actor'] for r in self.rows(end+1)},{uid(1),uid(4)})
        self.j.db.execute('DELETE FROM selected_faction_issued_member WHERE event=(SELECT event FROM selected_faction_member_head WHERE actor=?)',(uid(1),))
        with self.assertRaises(ValueError):self.w.frame(end+2,self.boot)
    def test_native_command_file_durable_replay_wrong_boot_and_restart(self):
        n=self.now+1;root=self.path.parent/'issuer';root.mkdir(mode=0o700);files=MembershipFileWorker(self.issuer,root,explicit=True)
        raw,tag=self.request(1,2,'zapdos','create','Storm Watch',10020,n);sha=digest(raw);path=root/('faction-request-'+sha+'.receipt');cp=os.environ.get('ORIGINS_FACTION_ISSUER_CP')
        if cp:
            files.publish(n,self.boot);self.assertEqual(self.j.db.execute('SELECT COUNT(*) FROM selected_faction_issuer_request').fetchone(),(0,));j=subprocess.run(['java','-ea','-cp',cp,'origins.nativeproof.CorrectedFactionMembershipNativeTest',str(root),str(n),'write'],check=True,capture_output=True,text=True);self.assertEqual(j.stdout.strip(),sha);self.assertEqual(path.read_bytes(),canonical(dict(raw=raw.hex(),tag=tag)))
        else:path.write_bytes(canonical(dict(raw=raw.hex(),tag=tag)));path.chmod(0o600)
        files.publish(n,self.boot);self.assertEqual(self.j.db.execute('SELECT COUNT(*) FROM selected_faction_issuer_request').fetchone(),(0,));self.assertEqual(files.poll(n,self.boot),(sha,));reply=root/('faction-reply-'+sha+'.receipt');v=json.loads(reply.read_bytes());result=signed(bytes.fromhex(v['raw']),v['tag'],key(92),REPLY);self.assertEqual(result['result'],'created')
        if cp:
            j=subprocess.run(['java','-ea','-cp',cp,'origins.nativeproof.CorrectedFactionMembershipNativeTest',str(root),str(n),'read'],check=True,capture_output=True,text=True);self.assertIn('PASS actual Java native canonical public name request',j.stdout);print(j.stdout.strip())
            start=root/'issuer-first.bin';start.write_bytes((root/'faction-issuer-control.receipt').read_bytes());files.publish(n+13,self.boot);end=root/'issuer-fresh.bin';end.write_bytes((root/'faction-issuer-control.receipt').read_bytes())
            j=subprocess.run(['java','-ea','-cp',cp,'origins.nativeproof.CorrectedFactionMembershipNativeTest',str(root),str(n),'recovery',str(start),str(end)],check=True,capture_output=True,text=True);self.assertIn('PASS issuer stale fresh recovery',j.stdout);print(j.stdout.strip())
        clock=n+14 if cp else n+1
        self.assertEqual(files.poll(clock,self.boot),());self.assertEqual(self.issuer.process(raw,tag,clock,self.boot),(bytes.fromhex(v['raw']),v['tag']))
        with self.assertRaises(ValueError):self.issuer.process(*self.request(7,8,'zapdos','status','none',10021,n,boot=uid(901)),clock,self.boot)
        # Same durable DB reopen, exact keys/approval. Worker cannot accept
        # external provider events while explicit issuer has not been reopened.
        self.j.close();self.j=self.open();self.r=SelectedRewards(self.j,self.shared,*self.reward_policy,key(58),self.reward_keys,self.now,effect_key=key(85),explicit=True);self.w=self.worker()
        with self.assertRaises(ValueError):self.w.frame(clock,self.boot)
        self.issuer=MembershipIssuer(self.w,*self.issuer_approval,key(93),key(89),key(92),clock,explicit=True)
        self.assertEqual(self.cmd(1,2,'zapdos','status','none',10022,clock)['group'],result['group']);self.assertEqual(self.j.db.execute('SELECT COUNT(*) FROM selected_faction_public_group').fetchone(),(1,))
if __name__=='__main__':unittest.main()
