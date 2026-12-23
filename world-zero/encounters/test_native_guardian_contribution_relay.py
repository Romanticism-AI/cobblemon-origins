"""OFF strict SQLite receipt relay using actual stock mock GameTest HP witnesses.

The native battle UUID, mock actor UUID, original lead UUID, opponent Pokemon
UUID and all direct HP/turn/move rows are preserved verbatim. Survey, session,
entity ID, world/permit/time and signatures are *detached test-only* fixtures,
not an authenticated native admission. No return or reward is ever issued.
"""
import json,re,os
from pathlib import Path
from xml.etree import ElementTree
from test_selected_guardian_schedule import Test as StrictTest
from test_selected_guardian_journal import uid,key,sign
from selected_guardian_journal import PERMIT,PARTS,TERMINAL,SOLO,GEOS,canonical,digest,signed
from selected_guardian_worker import SelectedGuardianWorker,GuardianFileWorker,APPROVAL,FILE,ACK,SURVEY,DUE,ROOM
EVIDENCE=Path(__file__).resolve().parents[1]/'qa/evidence'
SOURCE='Dec23-Native-Guardian-Moraine-Stock-Continuity-GameTest-OFF'
PIN='566036ccff300fc596fbf6d34abae3c708dbc01db2e5fb1b0f287f548337e25b'
UUID=r'([a-f0-9]{8}-[a-f0-9]{4}-[a-f0-9]{4}-[a-f0-9]{4}-[a-f0-9]{12})'
def fixture():
    fresh=os.environ.get('ORIGINS_GUARDIAN_RELAY_FIXTURE')
    if fresh:
        root=Path(fresh).resolve(strict=True);raw=(root/'receipt.json').read_bytes();log=(root/'native-gametest.log').read_bytes();xml=(root/'gametest.xml').read_bytes()
    else:
        raw=(EVIDENCE/(SOURCE+'.json')).read_bytes();assert digest(raw)==PIN;log=(EVIDENCE/(SOURCE+'.log')).read_bytes();xml=(EVIDENCE/(SOURCE+'.xml')).read_bytes()
    v=json.loads(raw)
    if fresh:
        for p,sha in v['sourceFiles'].items():assert digest((EVIDENCE.parents[1]/p).read_bytes())==sha
    assert digest(log)==v['logSha256'] and digest(xml)==v['reportSha256']
    assert v['nativeStockBattleObserved'] and v['vanillaGameTestMockPlayer'] and not v['nativeAuthenticationObserved'] and not v['authenticatedGuardianPermitObserved'] and not v['nativeRewardObserved']
    cases=ElementTree.fromstring(xml).findall('.//testcase');assert len(cases)==1 and cases[0].find('failure') is None and cases[0].find('error') is None
    lines=v['lifecycle'];pre=next(x.removeprefix('PRECLOSE ') for x in lines if x.startswith('PRECLOSE '));post=next(x.removeprefix('POSTCLOSE ') for x in lines if x.startswith('POSTCLOSE '))
    assert pre==post and pre.encode() in log and 'NEGATIVE premature/foreign/duplicate denied' in lines
    m=re.fullmatch(r'Contribution\[battle='+UUID+r', player='+UUID+r', originalLead='+UUID+r', guardianPokemon='+UUID+r', total=(\d+), hits=\[(.+)\]\]',pre)
    assert m
    battle,actor,lead,guardian=[x.replace('-','') for x in m.groups()[:4]]
    total=int(m[5]);parts=re.findall(r'Hit\[turn=(\d+), move=([a-z0-9_]+), before=(\d+), after=(\d+)\]',m[6])
    assert ', '.join(f'Hit[turn={i}, move={move}, before={before}, after={after}]' for i,move,before,after in parts)==m[6]
    hits=[['attack','first','guardian',move,int(i),int(before),int(after)] for i,move,before,after in parts]
    assert len(hits)>=2 and hits[0][-2]==total==14 and hits[-1][-1]==0 and sum(x[-2]-x[-1] for x in hits)==total and all(hits[i][-1]==hits[i+1][-2] for i in range(len(hits)-1))
    assert any(re.fullmatch(r'COMPLETE \[started:true, ended:true, victory:false\] choices=[1-9][0-9]* turns=[1-9][0-9]* faint=0',x) for x in lines)
    return battle,actor,lead,guardian,hits,[0]
class Relay(StrictTest):
    def test_recorded_mock_battle_to_strict_worker_terminal_only(self):
        battle,actor,lead,guardian,hits,faints=fixture();n=self.now
        # No stock authenticated session, native map, puzzle, permit or writer
        # proof exists. Only this private temporary test has synthetic keys.
        runtime='f'*64;boot=uid(900);session=uid(2);entity=uid(100000)
        approval,approval_tag=sign(APPROVAL,dict(scope=self.scope,physicalApproval=self.physical.approvalPin,dueKey=digest(key(74)),runtimeSha=runtime,issued=n,expires=n+9999,review='explicit-corrected-guardian-worker-no-native-dispatch'),key(75))
        w=SelectedGuardianWorker(self.j,self.physical,approval,approval_tag,key(75),key(74),runtime,n,explicit=True)
        root=self.path.parent/'detached-recorded-guardian-files';root.mkdir(mode=0o700)
        files=GuardianFileWorker(w,root,explicit=True)
        def send(domain,raw,tag,when,*,reject=False):
            source=digest(raw);path=root/(digest(('origins-guardian-lifecycle/'+source).encode())+'.receipt')
            path.write_bytes((FILE+'\n'+runtime+'\n'+domain+'\n'+tag+'\n'+str(len(raw))+'\n').encode()+raw);path.chmod(0o600)
            dst=root/(digest(('origins-guardian-lifecycle-ack/'+source).encode())+'.receipt')
            if reject:
                with self.assertRaises(ValueError):files.process(path,when,boot)
                self.assertFalse(dst.exists());return
            self.assertEqual(files.process(path,when,boot),source)
            d=json.loads(dst.read_bytes());q=signed(bytes.fromhex(d['raw']),d['tag'],key(74),ACK);self.assertEqual(q['sourceSha'],source);return q
        common=dict(scope=self.scope,run=uid(100),nonce=uid(101),site='moraine',mode='solo')
        roster=[dict(actor=actor,session=session,lead=lead,realm='articuno',level=6,root='F026',species='cobblemon:squirtle',className='Guardian',profileProofSha=digest(b'TEST-ONLY MOCK PROFILE NO AUTH'))];seats=[[actor,session,lead]]
        transitions=[[s,n+i,1] for i,s in enumerate(('start','prepare','test','combine'),1)]
        anchors='f244f6a02348a0cb5153e71b0964b0841aa50afd4d1fe6fc01d160f18349579e'
        proof=digest(canonical(['ORIGINS-STAGE33-NATIVE-ORDERED-PUZZLE-V1',self.scope,common['run'],1,anchors,transitions]))
        s=dict(**common,nativeNonce=1,roster=roster,started=n,observed=n+4,expires=n+120,anchors=anchors,transitions=transitions,currentPuzzleProofSha=proof,nativeAuthProofSha=digest(b'TEST-ONLY MOCK SURVEY NO AUTH'))
        sr,st=sign(SURVEY,s,self.keys['survey']);permit=send(SURVEY,sr,st,n+5)['payload'];pr=bytes.fromhex(permit['raw']);p=signed(pr,permit['tag'],self.keys['permit'],PERMIT)
        self.assertEqual(p['seats'],seats)
        v=dict(**common,permitSha=digest(pr),selection=SOLO,geometry=GEOS['solo'],specimens=[[entity,guardian]],prepared=n+6,observed=n+6)
        r,t=sign(PARTS['prepared'],v,self.keys['spawn']);due=send(PARTS['prepared'],r,t,n+6)['payload'];q=signed(bytes.fromhex(due['raw']),due['tag'],key(74),DUE);self.assertEqual(q['due'],n+12)
        b,bt=sign(PARTS['bound'],dict(v,observed=n+12),self.keys['spawn']);due=send(PARTS['bound'],b,bt,n+13)['payload'];q=signed(bytes.fromhex(due['raw']),due['tag'],key(74),DUE);self.assertEqual(q['due'],n+19)
        d={k:v[k] for k in ('scope','run','site','mode','nonce','permitSha','selection','geometry','specimens')}
        d.update(battle=battle,seats=seats,spawned=n+12,started=n+19,ended=n+50,observed=n+50,faints=faints,modes=['attack'],changes=hits)
        for wrong in (dict(d,started=n+20),dict(d,faints=[-1]),dict(d,changes=[['attack','second','guardian','tackle',1,14,8]]),dict(d,specimens=[[entity,uid(100001)]])):
            send(TERMINAL,*sign(TERMINAL,wrong,self.keys['terminal']),n+50,reject=True)
        self.assertEqual(self.j.db.execute('SELECT state,terminal FROM selected_run WHERE run=?',(p['run'],)).fetchone(),('started',None))
        raw,tag=sign(TERMINAL,d,self.keys['terminal']);self.assertEqual(send(TERMINAL,raw,tag,n+50)['kind'],'accepted')
        self.assertEqual(self.j.retained_terminal(p['run'],n+50)['nativeTerminalProofSha'],digest(raw))
        self.j.close();self.j=self.open();self.physical=self.open_physical();w=SelectedGuardianWorker(self.j,self.physical,approval,approval_tag,key(75),key(74),runtime,n+51,explicit=True);files=GuardianFileWorker(w,root,explicit=True)
        self.assertEqual(send(TERMINAL,raw,tag,n+51)['kind'],'accepted')
        self.assertEqual(self.j.retained_terminal(p['run'],n+51)['nativeTerminalProofSha'],digest(raw))
        self.assertEqual(signed(*w.room_frame(n+51,boot),key(74),ROOM)['rows'],[[actor,session,p['run'],'terminal']])
        with self.assertRaises(ValueError):self.j.retained_completion(p['run'],n+51)
        self.assertEqual(self.j.db.execute('SELECT count(*) FROM selected_return').fetchone(),(0,))
        self.assertEqual(self.j.db.execute('SELECT count(*) FROM selected_active_seat').fetchone(),(1,))
        print('PASS stock mock native recorded exact HP chain -> separately keyed strict worker terminal, detached survey/session/entity; no return/reward')
