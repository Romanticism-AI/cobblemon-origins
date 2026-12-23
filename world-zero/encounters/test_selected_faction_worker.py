"""Detached signed SQLite and native frame transport fixtures, no provider installation."""
import math,os,json,subprocess,unittest
from test_selected_guardian_journal import Test as Fixture,uid,key,sign
from selected_guardian_journal import *
from native_stage33_rewards import REWARD,FACTION_EFFECT,MEMBER
from selected_guardian_rewards import SelectedRewards
from stage33_owner_fence import OwnerFenceJournal,LANES
from native_stage33_scheduler import native_id
from selected_faction_worker import *
class Host:
    def current_authenticated(self,*a):return True
    def exclusive_native_freeze(self,*a):return True
    def independently_durable_lane_commit(self,s):return False
class Faction(Fixture):
    def setUp(self):
        super().setUp()
        self.j.close();self.path.unlink();self.scope=dict(self.scope,archive='60f6fb65d47625e172bd1fa30ecf02b56b9fe2e152927be467a9bc515f01eeba',stage='cd68335d96df7496d6d5f538fc29127c3f7a4b7fbbe517ddc0ebb94a3ef15a65')
        self.approval,self.mac=sign(DEPLOYMENT,dict(scope=self.scope,keys={k:digest(v) for k,v in self.keys.items()},issued=self.now,expires=self.now+10000,review='explicit-selected-corrected-native-guardian-terminal-no-reward',installationProofSha='1'*64,rawWitnessRetentionSha='2'*64,puzzleInstallationSha='3'*64,nativeHostProofSha='4'*64),key(99))
        self.j=self.open();self.shared=OwnerFenceJournal(self.path.parent/'owners.sqlite',native_id(self.scope['world']),native_id(self.scope['deployment']),{k:key(i+120) for i,k in enumerate(sorted(LANES))},key(150),Host())
        self.reward_keys={x:key(i+50) for i,x in enumerate(('binding','member','profile','receipt'))};policy=dict(scope=self.scope,review='explicit-selected-dungeon-reward-native-saved-no-item-grant',keys={x:digest(v) for x,v in self.reward_keys.items()},lane=digest(self.shared.keys['DUNGEON_REWARD']),personalXp={'3':1,'6':2,'10':0},factionHealthBasisPoints=200,effectKey=digest(key(85)))
        self.reward_policy=sign(REWARD,policy,key(58));self.r=SelectedRewards(self.j,self.shared,*self.reward_policy,key(58),self.reward_keys,self.now,effect_key=key(85),explicit=True)
        a=dict(scope=self.scope,rewardPolicySha=digest(self.reward_policy[0]),providerKey=digest(key(86)),frameKey=digest(key(87)),effectKey=digest(key(85)),runtimeSha='f'*64,issued=self.now,expires=self.now+9000,review='explicit-independent-current-faction-membership-provider-no-native-grant')
        self.faction_approval=sign(APPROVAL,a,key(88));self.w=self.worker();self.boot=uid(900)
    def worker(self):
        return SelectedFactionWorker(self.r,*self.faction_approval,key(88),key(86),key(87),'f'*64,self.now,explicit=True,fixture=True)
    def tearDown(self):self.shared.close();super().tearDown()
    def event(self,actor,session,realm,faction,revision,event,when,previous='none',action='join'):
        return sign(MEMBERSHIP,dict(scope=self.scope,actor=uid(actor),session=uid(session),realm=realm,faction=uid(faction),event=uid(event),revision=revision,previousSha=previous,action=action,issued=when,expires=when+300),key(86))
    def rows(self,when):
        raw,tag=self.w.frame(when,self.boot);v=signed(raw,tag,key(87),FRAME)
        return [signed(bytes.fromhex(x['raw']),x['tag'],key(85),FACTION_EFFECT) for x in v['rows']]
    def capstone(self,offset,run_offset,start_offset,bind):
        self.lower_complete('reedglass',offset,run_offset-200,start_offset-120);self.lower_complete('fulgar',offset,run_offset-100,start_offset-60)
        v=self.prepare('thunderhead','pair',offset,run_offset,start_offset,on_admit=bind);raw,tag=sign(TERMINAL,v,self.keys['terminal']);self.j.terminal(raw,tag,v['observed'])
        common={k:v[k] for k in ('scope','run','site','seats')};common.update(terminalSha=digest(raw),terminalTick=v['observed'])
        t=v['observed']+10;target,_,pads=CONTACTS[v['site']]
        e=dict(**common,catalog=CONTACTS_SHA,geometry=CONTACT_GEOMETRY_SHA,contacts=[[i+1,t+i,list(pads[i]),list(target),'UP'] for i in range(2)],observed=t+1)
        er,et=sign(EGG,e,self.keys['completion']);self.j.egg(er,et,t+1)
        marks=[t+1]
        for a,b in zip(ROUTES[v['site']][1],ROUTES[v['site']][1][1:]):marks.append(marks[-1]+max(1,math.ceil(max(math.hypot(a[0]-b[0],a[2]-b[2]),abs(a[1]-b[1]))/.8)))
        for role in (1,2):
            r=dict(**common,role=role,qualificationSha=digest(er),qualified=t+1,catalog=CATALOG_SHA,geometry=GEOMETRY_PROOF_SHA,marks=marks,samples=marks[-1]-marks[0]+1,traceSha=digest(str(role).encode()),observed=marks[-1])
            self.j.return_seat(*sign(RETURN,r,self.keys['completion']),marks[-1])
            if role==1:self.assertEqual(self.rows(marks[-1]),[])
        return marks[-1],v['run']
    def test_independent_membership_first_capstone_and_global_lease(self):
        n=self.now+100;old={}
        for actor,session,event in [(1,2,800),(4,5,801),(7,8,802)]:
            raw,tag=self.event(actor,session,'zapdos',5999,1,event,n);self.assertEqual(self.w.ingest(raw,tag,n),'join');old[actor]=digest(raw)
        self.assertEqual(self.rows(n),[])
        def bind(p,a,r,when):self.assertIsNotNone(self.w.bind_admitted(p['run'],when))
        end,run=self.capstone(0,300,120,bind)
        for actor,session,event in [(1,2,810),(4,5,811),(7,8,812)]:
            raw,tag=self.event(actor,session,'zapdos',5999,2,event,end,old[actor]);self.w.ingest(raw,tag,end);old[actor]=digest(raw)
        rows=self.rows(end);self.assertEqual({x['actor'] for x in rows},{uid(1),uid(4),uid(7)});self.assertTrue(all(x['maxHealthBasisPoints']==200 and x['expires']==end+12 for x in rows));self.assertEqual(len({x['credentialProofSha'] for x in rows}),1)
        member=dict(scope=self.scope,actor=uid(1),session=uid(2),realm='zapdos',faction=uid(5999),observed=end,expires=end+12,membershipProofSha=old[1])
        effect,et=self.r.faction_effect_wire(*sign(MEMBER,member,self.reward_keys['member']),end)
        self.assertEqual(signed(effect,et,key(85),FACTION_EFFECT),next(x for x in rows if x['actor']==uid(1)))
        root=self.path.parent/'java-faction';root.mkdir(mode=0o700);files=FactionFileWorker(self.w,root,explicit=True);files.publish(end,self.boot);first=root/'first.bin';first.write_bytes((root/'faction-control.receipt').read_bytes())
        # Non-participant current member obtains the same first winning faction
        # lease; a revocation immediately disappears from next complete frame.
        raw,tag=self.event(7,8,'zapdos',5999,3,820,end+1,old[7],'revoke');self.w.ingest(raw,tag,end+1)
        self.assertEqual({x['actor'] for x in self.rows(end+1)},{uid(1),uid(4)})
        files.publish(end+13,self.boot);second=root/'second.bin';second.write_bytes((root/'faction-control.receipt').read_bytes())
        cp=os.environ.get('ORIGINS_FACTION_NATIVE_CP')
        if cp:
            result=subprocess.run(['java','-ea','-cp',cp,'origins.nativeproof.CorrectedFactionNativeHostTest',str(root),str(first),str(second),str(end)],check=True,capture_output=True,text=True)
            self.assertIn('PASS actual Python selected faction frame',result.stdout);print(result.stdout.strip())
        self.j.db.execute('DELETE FROM selected_faction_member_head WHERE actor=?',(uid(4),))
        with self.assertRaises(ValueError):self.w.frame(end+14,self.boot)
    def test_first_winning_bound_capstone_not_second_faction(self):
        n=self.now+100;first={}
        for actor,session,event in [(1,2,830),(4,5,831)]:
            raw,tag=self.event(actor,session,'zapdos',5999,1,event,n);self.w.ingest(raw,tag,n);first[actor]=digest(raw)
        def bind(p,a,r,when):self.assertIsNotNone(self.w.bind_admitted(p['run'],when))
        end,run=self.capstone(0,300,120,bind);self.assertTrue(self.rows(end))
        n=self.now+1100
        for actor,session,event in [(1001,1002,832),(1004,1005,833)]:
            self.w.ingest(*self.event(actor,session,'zapdos',6000,1,event,n),n)
        end2,run2=self.capstone(1000,1300,1120,bind)
        self.assertNotEqual(run,run2);self.assertEqual(self.rows(end2),[])
        self.w.ingest(*self.event(1,2,'zapdos',5999,2,834,end2,first[1]),end2)
        self.assertEqual([x['actor'] for x in self.rows(end2)],[uid(1)])
        self.assertEqual(self.j.db.execute("SELECT run,faction FROM native33_reward_faction WHERE realm='zapdos'").fetchone(),(run,uid(5999)))
    def test_missing_faction_at_original_admission_never_retroactive(self):
        self.lower_complete('reedglass',0,100,0);self.lower_complete('fulgar',0,200,60)
        def bind(p,a,r,when):
            self.assertIsNone(self.w.bind_admitted(p['run'],when))
            for actor,session,event in [(1,2,803),(4,5,804)]:
                self.w.ingest(*self.event(actor,session,'zapdos',5999,1,event,when),when)
            self.assertIsNone(self.w.bind_admitted(p['run'],when))
        t=self.prepare('thunderhead','pair',0,300,120,on_admit=bind)
        self.assertIsNone(self.w.bind_admitted(t['run'],t['observed']))
        self.assertEqual(self.j.db.execute('SELECT COUNT(*) FROM native33_reward_faction_binding').fetchone(),(0,))
    def test_provider_wrong_signature_fork_alias_and_frame_expiry(self):
        n=self.now+1;raw,tag=self.event(1,2,'zapdos',5999,1,800,n)
        with self.assertRaises(ValueError):self.w.ingest(raw,sign(MEMBERSHIP,json.loads(raw)[1],key(87))[1],n)
        self.assertEqual(self.w.ingest(raw,tag,n),'join');self.assertEqual(self.w.ingest(raw,tag,n),'replay')
        with self.assertRaises(ValueError):self.w.ingest(*self.event(4,2,'zapdos',5999,1,801,n),n)
        with self.assertRaises(ValueError):self.w.ingest(*self.event(1,2,'zapdos',5998,2,801,n,'a'*64),n)
        root=self.path.parent/'faction';root.mkdir(mode=0o700);f=FactionFileWorker(self.w,root,explicit=True);mr,mt=self.event(7,8,'zapdos',5999,1,802,n);src=root/('membership-'+digest(mr)+'.receipt');src.write_bytes(canonical(dict(raw=mr.hex(),tag=mt)));src.chmod(0o600);self.assertEqual(f.poll(n,self.boot)['accepted'],((digest(mr),'join'),))
        body=json.loads((root/'faction-control.receipt').read_bytes());v=signed(bytes.fromhex(body['raw']),body['tag'],key(87),FRAME)
        self.assertEqual((v['boot'],v['sequence'],v['observed'],v['expires'],v['rows']),(self.boot,1,n,n+12,[]))
        self.assertEqual(stat.S_IMODE((root/'faction-control.receipt').stat().st_mode),0o600)
        with self.assertRaises(ValueError):self.w.frame(n-1,self.boot)
        fresh,ft=self.event(7,8,'zapdos',5999,2,803,n+300,digest(mr));newsrc=root/('membership-'+digest(fresh)+'.receipt');newsrc.write_bytes(canonical(dict(raw=fresh.hex(),tag=ft)));newsrc.chmod(0o600)
        self.assertEqual(f.poll(n+300,self.boot)['accepted'],((digest(fresh),'join'),));f.poll(n+301,self.boot)
        self.assertFalse(src.exists());self.assertTrue(newsrc.exists());self.assertIsNotNone(self.j.db.execute('SELECT raw FROM selected_faction_member_history WHERE sha=?',(digest(mr),)).fetchone())
if __name__=='__main__':unittest.main()
