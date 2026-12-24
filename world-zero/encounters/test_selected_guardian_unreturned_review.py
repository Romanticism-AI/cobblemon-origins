"""Detached strict corrected terminal-only review; no native authorization."""
from test_selected_guardian_schedule import Test as StrictFixture,uid,key,sign
from selected_guardian_journal import *
from corrected_physical_mode_fence import CorrectedPhysicalModeFence,APPROVAL as PHYSICAL,MODES,POLICY as FENCE_POLICY
from selected_guardian_worker import SelectedGuardianWorker,APPROVAL as WORKER
from selected_guardian_online_retirement import OnlineRetirement
from selected_guardian_retirement_lane import GuardianSavedRetirementLane,APPROVAL as LANE
from selected_guardian_failure_review import GuardianFailureReview,APPROVAL as FAILURE
from selected_guardian_unreturned_review import GuardianUnreturnedReview,APPROVAL as UNRETURNED,DOMAIN
import unittest

class Test(StrictFixture):
    def open_physical(self):
        n=self.now;r,t=sign(PHYSICAL,dict(scope=self.scope,policySha=FENCE_POLICY,review='explicit-corrected-physical-mode-fence-no-activation',fenceKey=digest(key(71)),modes=sorted(MODES),issued=n,expires=n+25000),key(70))
        return CorrectedPhysicalModeFence(self.j,r,t,key(70),key(71),n,explicit=True)
    def _review(self):
        n=self.now;rt='f'*64
        wa,wt=sign(WORKER,dict(scope=self.scope,physicalApproval=self.physical.approvalPin,dueKey=digest(key(74)),runtimeSha=rt,issued=n,expires=n+25000,review='explicit-corrected-guardian-worker-no-native-dispatch'),key(75))
        w=SelectedGuardianWorker(self.j,self.physical,wa,wt,key(75),key(74),rt,n,explicit=True)
        a=OnlineRetirement(self.j,key(81),key(82),key(83),explicit=True)
        la,lt=sign(LANE,dict(scope=self.scope,runtimeSha=rt,workerApprovalSha=digest(wa),flushKey=digest(key(81)),stageKey=digest(key(82)),exportKey=digest(key(83)),issued=n,expires=n+25000,review='explicit-native-guardian-saved-retirement-no-reward'),key(84))
        lane=GuardianSavedRetirementLane(w,a,la,lt,key(84),n,explicit=True)
        fa,ft=sign(FAILURE,dict(scope=self.scope,runtimeSha=rt,retirementLaneSha=digest(la),reviewKey=digest(key(86)),issued=n,expires=n+25000,review='explicit-native-guardian-failure-review-no-removal-or-release'),key(85))
        f=GuardianFailureReview(lane,fa,ft,key(85),key(86),n,explicit=True)
        ua,ut=sign(UNRETURNED,dict(scope=self.scope,runtimeSha=rt,retirementLaneSha=digest(la),failureReviewSha=digest(fa),reviewKey=digest(key(88)),issued=n,expires=n+25000,review='explicit-native-guardian-unreturned-review-no-removal-or-release'),key(87))
        u=GuardianUnreturnedReview(f,ua,ut,key(87),key(88),n,explicit=True)
        return w,f,u,ua,ut
    def test_terminal_only_review_no_release(self):
        n=self.now;boot=uid(901);w,f,u,ua,ut=self._review()
        with self.assertRaises(ValueError):GuardianUnreturnedReview(f,ua,ut,key(87),key(86),n,explicit=True)
        v,prep,seats=self.fixture(w);run=v['run'];w.due('insertion',run,prep,n+6,n+8)
        b,bt=sign(PARTS['bound'],dict(v,observed=n+8),self.keys['spawn']);w.accept_bound(b,bt,n+9);w.due('battle',run,digest(b),n+9,n+11)
        with self.assertRaises(ValueError):u.issue(run,boot,n+11,n+12)
        terminal={k:v[k] for k in ('scope','run','site','mode','nonce','permitSha','selection','geometry','specimens')}
        terminal.update(battle=uid(200000),seats=seats,spawned=n+8,started=n+11,ended=n+20,observed=n+20,faints=[1],modes=['attack'],changes=[['attack','first','guardian','tackle',1,20,0]])
        raw,tag=sign(TERMINAL,terminal,self.keys['terminal']);self.j.terminal(raw,tag,n+20,physical=self.physical)
        deadline=n+20+13200
        for args in ((run,boot,deadline-1,deadline),(run,boot,deadline,deadline+121),(run,seats[0][1],deadline,deadline+20)):
            with self.assertRaises(ValueError):u.issue(*args)
        with self.assertRaises(ValueError):f.issue(run,'disconnect',boot,deadline,deadline+20)
        wire,mac=u.issue(run,boot,deadline,deadline+100);fields=signed(wire,mac,key(88),DOMAIN)
        self.assertEqual((fields['deadline'],fields['terminalSha'],fields['terminalTick'],fields['seats'],fields['specimens']),(deadline,digest(raw),n+20,seats,v['specimens']))
        self.assertEqual(self.j.db.execute('SELECT count(*) FROM selected_active_seat').fetchone(),(1,))
        self.assertEqual(self.j.db.execute('SELECT count(*) FROM selected_milestone').fetchone(),(0,))
        self.assertEqual(self.j.db.execute('SELECT count(*) FROM selected_abandoned_unreturned').fetchone(),(0,))
        self.j.db.execute('DELETE FROM selected_specimen WHERE run=?',(run,))
        with self.assertRaises(ValueError):u.issue(run,boot,deadline+1,deadline+100)
    def _pair_terminal(self,w,site,offset):
        n=self.now+offset;roster=[dict(actor=uid(1),session=uid(2),lead=uid(3),realm='zapdos',level=10,root='F003',species='cobblemon:magikarp',className='Warrior',profileProofSha='5'*64),dict(actor=uid(4),session=uid(5),lead=uid(6),realm='zapdos',level=10,root='F036',species='cobblemon:bulbasaur',className='Mage',profileProofSha='6'*64)]
        seats=[[r[x] for x in ('actor','session','lead')] for r in roster]
        common=dict(scope=self.scope,run=uid(1000+offset),nonce=uid(1001+offset),site=site,mode='pair')
        transitions=[[s,n+i,role] for i,(s,role) in enumerate(zip(('start','prepare','test','combine'),(1,1,2,1)),1)];anchors='f244f6a02348a0cb5153e71b0964b0841aa50afd4d1fe6fc01d160f18349579e'
        proof=digest(canonical(['ORIGINS-STAGE33-NATIVE-ORDERED-PUZZLE-V1',self.scope,common['run'],offset+1,anchors,transitions]))
        sv=dict(**common,nativeNonce=offset+1,roster=roster,started=n,observed=n+4,expires=n+120,anchors=anchors,transitions=transitions,currentPuzzleProofSha=proof,nativeAuthProofSha=digest(str(offset).encode()))
        pr,pt=w.accept_survey(*sign('ORIGINS-STAGE33-CORRECTED-GUARDIAN-SURVEY-V1',sv,self.keys['survey']),n+5)
        specimens=[[uid(100000+offset*10+i*2),uid(100001+offset*10+i*2)] for i in range(2)]
        v=dict(**common,permitSha=digest(pr),selection=PAIR,geometry=GEOS['reed-pair' if site=='reedglass' else 'pair'],specimens=specimens,prepared=n+6,observed=n+6)
        rr,rt=sign(PARTS['prepared'],v,self.keys['spawn']);w.accept_prepared(rr,rt,n+6);w.due('insertion',v['run'],digest(rr),n+6,n+8)
        rr,rt=sign(PARTS['bound'],dict(v,observed=n+8),self.keys['spawn']);w.accept_bound(rr,rt,n+9);w.due('battle',v['run'],digest(rr),n+9,n+11)
        t={k:v[k] for k in ('scope','run','site','mode','nonce','permitSha','selection','geometry','specimens')}
        t.update(battle=uid(200000+offset),seats=seats,spawned=n+8,started=n+11,ended=n+20,observed=n+20,faints=[1,1],modes=['attack','attack'],changes=[['attack','first','guardian','tackle',1,20,0],['attack','second','support','vinewhip',1,20,0]])
        raw,tag=sign(TERMINAL,t,self.keys['terminal']);self.j.terminal(raw,tag,n+20,physical=self.physical)
        return t,digest(raw)
    def _complete_lower(self,w,site,offset):
        import math
        t,sha=self._pair_terminal(w,site,offset);qualified=t['observed'];marks=[qualified]
        for a,b in zip(ROUTES[site][1],ROUTES[site][1][1:]):marks.append(marks[-1]+max(1,math.ceil(max(math.hypot(a[0]-b[0],a[2]-b[2]),abs(a[1]-b[1]))/.8)))
        common={k:t[k] for k in ('scope','run','site','seats')};common.update(terminalSha=sha,terminalTick=qualified)
        for role in (1,2):
            r=dict(**common,role=role,qualificationSha=sha,qualified=qualified,catalog=CATALOG_SHA,geometry=GEOMETRY_PROOF_SHA,marks=marks,samples=marks[-1]-marks[0]+1,traceSha=digest((site+str(role)).encode()),observed=marks[-1])
            self.j.return_seat(*sign(RETURN,r,self.keys['completion']),marks[-1])
    def _capstone(self,egg):
        w,f,u,_,_=self._review();self._complete_lower(w,'reedglass',0);self._complete_lower(w,'fulgar',200)
        t,sha=self._pair_terminal(w,'thunderhead',400);terminal=t['observed'];deadline=terminal+2400
        if egg:
            target,_,pads=CONTACTS[t['site']];at=terminal+10
            common={k:t[k] for k in ('scope','run','site','seats')};common.update(terminalSha=sha,terminalTick=terminal)
            er=dict(**common,catalog=CONTACTS_SHA,geometry=CONTACT_GEOMETRY_SHA,contacts=[[i+1,at+i,list(pads[i]),list(target),'UP'] for i in range(2)],observed=at+1)
            self.j.egg(*sign(EGG,er,self.keys['completion']),at+1);deadline=at+1+13200
            with self.assertRaises(ValueError):u.issue(t['run'],uid(901),terminal+2400,terminal+2410)
        with self.assertRaises(ValueError):u.issue(t['run'],uid(901),deadline-1,deadline+20)
        r,tag=u.issue(t['run'],uid(901),deadline,deadline+30);fields=signed(r,tag,key(88),DOMAIN)
        self.assertEqual((fields['deadline'],fields['terminalSha'],fields['seats']),(deadline,sha,t['seats']))
        self.assertEqual(self.j.db.execute('SELECT count(*) FROM selected_active_seat').fetchone(),(2,))
        self.assertEqual(self.j.db.execute("SELECT count(*) FROM selected_milestone WHERE site='thunderhead'").fetchone(),(0,))
    def test_capstone_without_egg_receipt_deadline(self):self._capstone(False)
    def test_capstone_with_egg_receipt_deadline(self):self._capstone(True)
if __name__=='__main__':unittest.main()
