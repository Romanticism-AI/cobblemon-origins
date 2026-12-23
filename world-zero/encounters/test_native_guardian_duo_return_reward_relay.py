"""Actual stock mock duo contribution -> isolated strict Guardian worker.
Native actor/lead/entity/Pokemon/battle identities and HP changes are exact.
All sessions, survey, return traces, profile and HMAC authorities are detached
test fixtures. Actual owner authentication is deliberately denied; no native
reward is reserved or written even after both synthetic ordered returns.
"""
import json,re,os,math
from pathlib import Path
from xml.etree import ElementTree
from test_selected_guardian_schedule import Test as StrictTest
from test_selected_guardian_journal import uid,key,sign
from test_native_guardian_contribution_relay import UUID,EVIDENCE
from selected_guardian_journal import PERMIT,PARTS,TERMINAL,RETURN,PAIR,GEOS,ROUTES,CATALOG_SHA,GEOMETRY_PROOF_SHA,canonical,digest,signed
from selected_guardian_worker import SelectedGuardianWorker,GuardianFileWorker,APPROVAL,FILE,ACK,SURVEY,DUE,ROOM
from selected_guardian_rewards import SelectedRewards
from native_stage33_rewards import PROFILE,REWARD,RECEIPT,native_id
from corrected_owner_fence import CorrectedOwnerFenceJournal,WOODLAND,GEOMETRY,PACKSET,LANES
SOURCE='Dec23-Native-Guardian-Moraine-Duo-Contribution-GameTest-OFF'
PIN='668bd2451c95fb6272b0746f6eb660a7d3ba9bc8d87e266e7e9de8d0b38fe22a'
def actual():
    fresh=os.environ.get('ORIGINS_GUARDIAN_DUO_RELAY_FIXTURE')
    if fresh:
        root=Path(fresh).resolve(strict=True);raw=(root/'receipt.json').read_bytes();log=(root/'native-gametest.log').read_bytes();xml=(root/'gametest.xml').read_bytes()
    else:
        raw=(EVIDENCE/(SOURCE+'.json')).read_bytes();assert digest(raw)==PIN;log=(EVIDENCE/(SOURCE+'.log')).read_bytes();xml=(EVIDENCE/(SOURCE+'.xml')).read_bytes()
    v=json.loads(raw)
    if fresh:
        for p,sha in v['sourceFiles'].items():assert digest((EVIDENCE.parents[1]/p).read_bytes())==sha
    assert digest(log)==v['logSha256'] and digest(xml)==v['reportSha256']
    assert v['nativeStockBattleObserved'] and v['mockPlayerCount']==2 and v['detachedMockPairContributionObserverMounted'] and not v['nativePairContributionAuthorityMounted'] and not v['nativeAuthenticationObserved'] and not v['authenticatedGuardianPermitObserved'] and not v['nativeRewardObserved']
    cases=ElementTree.fromstring(xml).findall('.//testcase');assert len(cases)==1 and cases[0].find('failure') is None and cases[0].find('error') is None
    lines=v['lifecycle'];pre=next(x.removeprefix('PRECLOSE ') for x in lines if x.startswith('PRECLOSE '));post=next(x.removeprefix('POSTCLOSE ') for x in lines if x.startswith('POSTCLOSE '));assert pre==post and pre.encode() in log
    m=re.fullmatch(r'IDENTITIES first='+UUID+r' second='+UUID+r' firstLead='+UUID+r' secondLead='+UUID+r' guardianEntity='+UUID+r' guardianPokemon='+UUID+r' supportEntity='+UUID+r' supportPokemon='+UUID,next(x for x in lines if x.startswith('IDENTITIES ')))
    assert m;first,second,first_lead,second_lead,guardian_entity,guardian,support_entity,support=[x.replace('-','') for x in m.groups()]
    part=re.findall(r'DirectChange\[kind=([a-z]+), actor=([a-z]+), target=([a-z]+), move=([a-z0-9_]+), turn=(\d+), before=(\d+), after=(\d+)\]',pre)
    assert '['+', '.join(f'DirectChange[kind={k}, actor={a}, target={t}, move={mv}, turn={n}, before={before}, after={after}]' for k,a,t,mv,n,before,after in part)+']'==pre
    changes=[[k,a,t,mv,int(n),int(before),int(after)] for k,a,t,mv,n,before,after in part]
    assert len(changes)==2 and {r[1] for r in changes}=={'first','second'} and {r[2] for r in changes}=={'guardian','support'} and all(r[0]=='attack' and r[-2]>r[-1]==0 for r in changes)
    done=re.fullmatch(r'COMPLETE \[started:true, ended:true, victory:false\] choices=\[([1-9][0-9]*), ([1-9][0-9]*)\] turns=([1-9][0-9]*) faints=(\d+),(\d+) battle='+UUID,next(x for x in lines if x.startswith('COMPLETE ')))
    assert done;faints=[int(done[4]),int(done[5])];battle=done[6].replace('-','');assert set(faints)=={0,1}
    entities=[[guardian_entity,guardian],[support_entity,support]];actors=[first,second];leads=[first_lead,second_lead]
    for r in changes:
        idx=['first','second'].index(r[1]);target=['guardian','support'].index(r[2])
        assert f'CAUSAL {native_id(actors[idx])} move={r[3]} hp={r[-2]}:{r[-1]} target={native_id(entities[target][1])} context={r[3]}:FAINT' in lines
    return battle,actors,leads,entities,changes,faints
class NoNativeAuthority:
    def current_authenticated(self,*_):return False
    def exclusive_native_freeze(self,*_):return False
    def independently_durable_lane_commit(self,*_):return False
class DuoRelay(StrictTest):
    def test_actual_mock_duo_both_returns_reward_auth_fence(self):
        battle,actors,leads,entities,changes,faints=actual();n=self.now;runtime='f'*64;boot=uid(900)
        sessions=[uid(2),uid(5)];seats=[[a,s,l] for a,s,l in zip(actors,sessions,leads)]
        approval,approval_tag=sign(APPROVAL,dict(scope=self.scope,physicalApproval=self.physical.approvalPin,dueKey=digest(key(74)),runtimeSha=runtime,issued=n,expires=n+9999,review='explicit-corrected-guardian-worker-no-native-dispatch'),key(75))
        worker=SelectedGuardianWorker(self.j,self.physical,approval,approval_tag,key(75),key(74),runtime,n,explicit=True)
        root=self.path.parent/'detached-native-duo-files';root.mkdir(mode=0o700);files=GuardianFileWorker(worker,root,explicit=True)
        def send(domain,raw,tag,when,*,reject=False):
            source=digest(raw);path=root/(digest(('origins-guardian-lifecycle/'+source).encode())+'.receipt')
            path.write_bytes((FILE+'\n'+runtime+'\n'+domain+'\n'+tag+'\n'+str(len(raw))+'\n').encode()+raw);path.chmod(0o600)
            dst=root/(digest(('origins-guardian-lifecycle-ack/'+source).encode())+'.receipt')
            if reject:
                with self.assertRaises(ValueError):files.process(path,when,boot)
                self.assertFalse(dst.exists());return
            self.assertEqual(files.process(path,when,boot),source);wrap=json.loads(dst.read_bytes());a=signed(bytes.fromhex(wrap['raw']),wrap['tag'],key(74),ACK);self.assertEqual(a['sourceSha'],source);return a
        reward_keys={x:key(i+50) for i,x in enumerate(('binding','member','profile','receipt'))}
        owner=CorrectedOwnerFenceJournal(self.path.parent/'no-auth-reward.sqlite',native_id(self.scope['world']),native_id(self.scope['deployment']),WOODLAND,GEOMETRY[WOODLAND],PACKSET,{k:key(i+120) for i,k in enumerate(sorted(LANES))},key(190),NoNativeAuthority())
        self.addCleanup(owner.close)
        policy=dict(scope=self.scope,review='explicit-selected-dungeon-reward-native-saved-no-item-grant',keys={x:digest(v) for x,v in reward_keys.items()},lane=digest(owner.keys['DUNGEON_REWARD']),personalXp={'3':1,'6':2,'10':0},factionHealthBasisPoints=200)
        policy_raw,policy_tag=sign(REWARD,policy,key(58));rewards=SelectedRewards(self.j,owner,policy_raw,policy_tag,key(58),reward_keys,n,explicit=True)
        def profile(i,when):
            v=dict(scope=self.scope,actor=actors[i],session=sessions[i],realm='articuno',role=6,xp=3,level=3,points=2,talents=[0,0,0,0],milestones=0,revision=1,observed=when,nativeFileSha=digest(f'TEST-ONLY MOCK FILE {i}'.encode()),nativeProfileSha=digest(f'TEST-ONLY MOCK PROFILE {i}'.encode()))
            return sign(PROFILE,v,reward_keys['profile'])
        def no_reward(when):
            for i in range(2):
                with self.assertRaises(ValueError):rewards.quote('moraine',*profile(i,when),when)
            self.assertEqual(self.j.db.execute('SELECT count(*) FROM native33_reward_claim').fetchone(),(0,))
            self.assertEqual(owner.db.execute('SELECT count(*) FROM owner_operation').fetchone(),(0,))
        common=dict(scope=self.scope,run=uid(100),nonce=uid(101),site='moraine',mode='pair')
        roster=[dict(actor=a,session=s,lead=l,realm='articuno',level=3,root=rootid,species='cobblemon:'+species,className='Guardian',profileProofSha=digest(f'TEST-ONLY MOCK PROFILE {i}'.encode())) for i,((a,s,l),rootid,species) in enumerate(zip(seats,['F026','F001'],['squirtle','geodude']))]
        marks=[[name,n+i,role] for i,(name,role) in enumerate(zip(('start','prepare','test','combine'),(1,1,2,1)),1)]
        anchors='f244f6a02348a0cb5153e71b0964b0841aa50afd4d1fe6fc01d160f18349579e'
        puzzle=digest(canonical(['ORIGINS-STAGE33-NATIVE-ORDERED-PUZZLE-V1',self.scope,common['run'],1,anchors,marks]))
        survey=dict(**common,nativeNonce=1,roster=roster,started=n,observed=n+4,expires=n+500,anchors=anchors,transitions=marks,currentPuzzleProofSha=puzzle,nativeAuthProofSha=digest(b'TEST-ONLY MOCK DUO NO AUTH'))
        sr,st=sign(SURVEY,survey,self.keys['survey']);permit=send(SURVEY,sr,st,n+5)['payload'];pr=bytes.fromhex(permit['raw']);p=signed(pr,permit['tag'],self.keys['permit'],PERMIT);self.assertEqual(p['seats'],seats)
        v=dict(**common,permitSha=digest(pr),selection=PAIR,geometry=GEOS['pair'],specimens=entities,prepared=n+6,observed=n+6)
        rr,rt=sign(PARTS['prepared'],v,self.keys['spawn']);due=send(PARTS['prepared'],rr,rt,n+6)['payload'];self.assertEqual(signed(bytes.fromhex(due['raw']),due['tag'],key(74),DUE)['due'],n+12)
        rr,rt=sign(PARTS['bound'],dict(v,observed=n+12),self.keys['spawn']);due=send(PARTS['bound'],rr,rt,n+13)['payload'];self.assertEqual(signed(bytes.fromhex(due['raw']),due['tag'],key(74),DUE)['due'],n+19)
        d={k:v[k] for k in ('scope','run','site','mode','nonce','permitSha','selection','geometry','specimens')};d.update(battle=battle,seats=seats,spawned=n+12,started=n+19,ended=n+50,observed=n+50,faints=faints,modes=['attack','attack'],changes=changes)
        for fake in (dict(d,changes=[changes[0]],modes=['attack','attack']),dict(d,seats=seats[::-1]),dict(d,specimens=entities[::-1])):
            send(TERMINAL,*sign(TERMINAL,fake,self.keys['terminal']),n+50,reject=True)
        raw,tag=sign(TERMINAL,d,self.keys['terminal']);self.assertEqual(send(TERMINAL,raw,tag,n+50)['kind'],'accepted');terminal_sha=digest(raw)
        no_reward(n+50);self.assertEqual(self.j.db.execute('SELECT count(*) FROM selected_active_seat').fetchone(),(2,))
        route=[n+50]
        for a,b in zip(ROUTES['moraine'][1],ROUTES['moraine'][1][1:]):route.append(route[-1]+max(1,math.ceil(max(math.hypot(a[0]-b[0],a[2]-b[2]),abs(a[1]-b[1]))/.8)))
        end=route[-1];base={k:d[k] for k in ('scope','run','site','seats')};base.update(terminalSha=terminal_sha,terminalTick=n+50,qualificationSha=terminal_sha,qualified=n+50,catalog=CATALOG_SHA,geometry=GEOMETRY_PROOF_SHA,marks=route,samples=route[-1]-route[0]+1,observed=end)
        first=dict(**base,role=1,traceSha=digest(b'TEST-ONLY MOCK RETURN TRACE 1'))
        second=dict(**base,role=2,traceSha=digest(b'TEST-ONLY MOCK RETURN TRACE 2'))
        # Independent auth/key, exact ordered original identity and plausible
        # geometry-clock checks. Synthetic signatures remain fixture-only.
        send(RETURN,*sign(RETURN,first,self.keys['terminal']),end,reject=True)
        send(RETURN,*sign(RETURN,dict(first,seats=seats[::-1]),self.keys['completion']),end,reject=True)
        send(RETURN,*sign(RETURN,dict(first,marks=[route[0]]*len(route)),self.keys['completion']),end,reject=True)
        self.assertEqual(send(RETURN,*sign(RETURN,first,self.keys['completion']),end)['kind'],'accepted')
        self.assertEqual(self.j.db.execute('SELECT state FROM selected_run WHERE run=?',(p['run'],)).fetchone(),('terminal',));no_reward(end)
        self.assertEqual(self.j.db.execute('SELECT count(*) FROM selected_active_seat').fetchone(),(2,))
        send(RETURN,*sign(RETURN,dict(second,terminalSha='1'*64),self.keys['completion']),end,reject=True)
        later=end+1201
        send(RETURN,*sign(RETURN,second,self.keys['completion']),later,reject=True)
        no_reward(later);self.assertEqual(self.j.db.execute('SELECT count(*) FROM selected_return').fetchone(),(1,))
        # Actual test clock remains monotonic: a new synthetic current trace
        # after stale refusal, not replaying a past timestamp as the current tick.
        second=dict(second,marks=[m+1201 for m in route],observed=later)
        self.assertEqual(send(RETURN,*sign(RETURN,second,self.keys['completion']),later)['kind'],'accepted')
        end=later
        self.assertEqual(self.j.db.execute('SELECT count(*) FROM selected_active_seat').fetchone(),(0,))
        self.assertEqual(self.j.retained_completion(p['run'],end)['purpose'],'selected-original-completion-no-reward')
        # Both synthetic detached returns allow a detached quote but the
        # actual corrected common owner auth fence refuses reservation.
        for i in range(2):
            pp,pt=profile(i,end);marker=rewards.quote('moraine',pp,pt,end)
            self.assertEqual((marker['actor'],marker['session'],marker['role'],marker['xp'],marker['milestones'],marker['afterRevision']),(actors[i],sessions[i],6,4,1,2))
            plan=rewards.Plan(WOODLAND,GEOMETRY[WOODLAND],PACKSET,owner.world,owner.deployment,native_id(actors[i]),native_id(sessions[i]),native_id(uid(50000+i)),'DUNGEON_REWARD',1,end,end+80,digest(canonical(marker)))
            with self.assertRaisesRegex(ValueError,'native owner/session not current'):rewards.prepare(plan,'moraine',pp,pt,end)
            with self.assertRaises(ValueError):rewards.dispatch(plan,end+1)
            bogus=dict(scope=self.scope,claim=marker['claim'],nonce=plan.nonce,actor=actors[i],session=sessions[i],markerSha=plan.intent,nativeFileSha=digest(b'TEST-ONLY NEVER SAVED FILE'),afterProfileSha=digest(b'TEST-ONLY NEVER SAVED PROFILE'),after={k:marker[k] for k in ('afterRevision','xp','level','points','role','milestones','talents','eggAttunement')},observed=end+2)
            with self.assertRaises(ValueError):rewards.accept(plan,*sign(RECEIPT,bogus,reward_keys['receipt']),end+2)
            with self.assertRaises(ValueError):rewards.quote('moraine',pp,pt,end+41)
        self.assertEqual(self.j.db.execute('SELECT count(*) FROM native33_reward_operation').fetchone(),(0,));self.assertEqual(owner.db.execute('SELECT count(*) FROM owner_operation').fetchone(),(0,))
        self.assertEqual(self.j.db.execute('SELECT count(*) FROM native33_reward_claim').fetchone(),(2,))
        print('PASS exact stock mock duo per-actor native HP -> strict worker both original detached returns -> two independent quotes; actual auth denies owner reservation and no reward')
