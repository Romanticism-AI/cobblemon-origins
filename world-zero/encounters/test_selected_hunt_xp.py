"""Detached signed proofs, real SQLite + common XP owner fence; no native play."""
import tempfile,unittest
from pathlib import Path
from test_selected_guardian_journal import Test as Fixture,uid,key,sign
from selected_guardian_journal import PACKSET,POLICY as GUARDIAN_POLICY,GEOMETRY,PAIR,SOLO,DEPLOYMENT,SelectedJournal
from selected_hunt_xp import *
from stage33_owner_fence import OwnerFenceJournal,LANES
class Host:
    def current_authenticated(self,*a):return True
    def exclusive_native_freeze(self,*a):return True
    def independently_durable_lane_commit(self,s):return self.bridge.durable_matches(s)
class Test(Fixture):
    def setUp(self):
        self.t=tempfile.TemporaryDirectory();self.path=Path(self.t.name)/'selected.sqlite';self.now=2**34
        self.scope=dict(deployment=uid(90),world=uid(91),archive=ARCHIVE,stage=STAGE,packset=PACKSET,policy=GUARDIAN_POLICY,geometryBasis=GEOMETRY,pairSelection=PAIR,soloSelection=SOLO)
        self.keys={k:key(i+10) for i,k in enumerate(('permit','admission','spawn','terminal','completion'))}
        self.approval,self.mac=sign(DEPLOYMENT,dict(scope=self.scope,keys={k:digest(v) for k,v in self.keys.items()},issued=self.now,expires=self.now+10000,review='explicit-selected-corrected-native-guardian-terminal-no-reward',installationProofSha='1'*64,rawWitnessRetentionSha='2'*64,puzzleInstallationSha='3'*64,nativeHostProofSha='4'*64),key(99));self.j=self.open()
    def test_corrected_hunt_earned_level4_and_replay(self):
        end=self.lower_complete('reedglass',0,100,0)
        host=Host();shared=OwnerFenceJournal(self.path.parent/'owners.sqlite',native_id(self.scope['world']),native_id(self.scope['deployment']),{k:key(i+120) for i,k in enumerate(sorted(LANES))},key(150),host)
        keys={k:key(i+50) for i,k in enumerate(('generation','engagement','terminal','profile','receipt'))}
        a=dict(scope=self.scope,review='explicit-corrected-ordinary-native-hunt-xp-no-spawn',keys={k:digest(v) for k,v in keys.items()},lane=digest(shared.keys['XP']),sitePolicy=SITES_PIN,retentionSha='a'*64,nativeHostSha='b'*64,issued=self.now,expires=self.now+10000)
        approval,atag=sign(POLICY,a,key(59));xp=SelectedHuntXP(self.j,shared,approval,atag,key(59),keys,end,explicit=True);host.bridge=xp
        slot='reedlock-fen-floodgate/bed-01';site=xp.sites[slot];common=dict(scope=self.scope,slot=slot,generation=1,entity=uid(5001),pokemon=uid(5002))
        generation=dict(**common,**{k:site[k] for k in ('species','family','realm','level','region','witness')},mode='ordinary-battle-v2',observed=end+1,insertionProofSha='a'*64,retentionProofSha='b'*64)
        g,gt=sign(GEN,generation,keys['generation']);seat=dict(**common,actor=uid(1),session=uid(2),lead=uid(3),battle=uid(5003))
        eng=dict(**seat,generationSha=digest(g),observed=end+2,authProofSha='a'*64,regionalProofSha='b'*64,reservationProofSha='c'*64)
        e,et=sign(ENG,eng,keys['engagement']);v=dict(**seat,generationSha=digest(g),engagementSha=digest(e),started=end+3,ended=end+6,observed=end+7,reason='NATIVE_PVW_DEFEAT',faintedAt=1,faced=True)
        t,tt=sign(TERM,v,keys['terminal'])
        with self.assertRaises(ValueError):xp.terminal(g,gt,e,et,*sign(TERM,dict(v,faced=False),keys['terminal']),end+7)
        with self.assertRaises(ValueError):xp.terminal(*sign(GEN,dict(generation,mode='capture-only-v2'),keys['generation']),e,et,t,tt,end+7)
        terminal=xp.terminal(g,gt,e,et,t,tt,end+7);self.assertEqual(xp.terminal(g,gt,e,et,t,tt,end+8),terminal)
        p=dict(scope=self.scope,actor=uid(1),session=uid(2),realm='zapdos',role=2,xp=5,level=3,points=2,talents=[0,0,0,0],milestones=1,revision=2,observed=end+8,nativeFileSha='d'*64,nativeProfileSha='e'*64)
        profile,pt=sign(PROFILE,p,keys['profile']);m=xp.quote(terminal,profile,pt,end+8)
        self.assertEqual((m['outcome'],m['xp'],m['level'],m['points'],m['afterRevision']),('EARNED',6,4,3,3))
        blocked=xp.quote(terminal,*sign(PROFILE,dict(p,milestones=0),keys['profile']),end+8)
        self.assertEqual((blocked['outcome'],blocked['xp'],blocked['level']),('MILESTONE_REQUIRED',5,3))
        with self.assertRaises(ValueError):xp.quote(terminal,*sign(PROFILE,dict(p,session=uid(999)),keys['profile']),end+8)
        plan=Plan(shared.world,shared.deployment,native_id(uid(1)),native_id(uid(2)),native_id(uid(60000)),'XP',1,end+8,end+80,digest(canonical(m)))
        xp.prepare(plan,terminal,profile,pt,end+8);xp.dispatch(plan,end+9)
        r=dict(scope=self.scope,claim=m['claim'],terminal=terminal,nonce=plan.nonce,actor=uid(1),session=uid(2),markerSha=plan.intent,nativeFileSha='f'*64,afterProfileSha='a'*64,after={k:m[k] for k in ('afterRevision','xp','level','points','role','milestones','talents','outcome')},observed=end+10)
        rr,rt=sign(SAVED,r,keys['receipt']);self.assertEqual(xp.accept(plan,rr,rt,end+10),'settled');self.assertEqual(xp.accept(plan,rr,rt,end+11),'replay')
        with self.assertRaises(ValueError):xp.quote(terminal,profile,pt,end+11)
        self.j.db.execute('DELETE FROM corrected_hunt_identity WHERE id=?',(uid(5002),))
        with self.assertRaises(ValueError):xp.terminal(g,gt,e,et,t,tt,end+11)
        shared.close()
if __name__=='__main__':unittest.main()
