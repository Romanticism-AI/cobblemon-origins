from test_selected_guardian_journal import Test as SelectedFixture,uid,key,sign
from selected_scope_migration import *
from native_stage33_rewards import PROFILE,RECEIPT
from selected_guardian_rewards import SelectedRewards
from stage33_owner_fence import OwnerFenceJournal,LANES
import unittest
class Host:
    def current_authenticated(self,*a):return True
    def exclusive_native_freeze(self,*a):return True
    def independently_durable_lane_commit(self,s):return self.bridge.durable_matches(s)
class Test(SelectedFixture):
    def test_exact_old_paid_first_selected_reward_bridge(self):
        now=self.now+1;host=Host();shared=OwnerFenceJournal(self.path.parent/'owners.sqlite',native_id(self.scope['world']),native_id(self.scope['deployment']),{k:key(i+120) for i,k in enumerate(sorted(LANES))},key(150),host)
        keys={x:key(i+60) for i,x in enumerate(('old','auth','permit','receipt'))}
        prior=dict(deployment=uid(501),world=uid(502),archive=GEOMETRY,stage=STAGE,packset=OLD_PACKSET,policy=POLICY)
        approval,tag=sign(APPROVAL,dict(prior=prior,next=self.scope,keys={k:digest(v) for k,v in keys.items()},lane=digest(shared.keys['DUNGEON_REWARD']),issued=now,expires=now+500,review='explicit-selected-same-file-profile-scope-migration',installationProofSha='e'*64),key(68))
        helper=ScopeMigration(self.j,shared,approval,tag,key(68),keys,now,explicit=True);host.bridge=helper
        old=dict(scope=prior,actor=uid(1),session=uid(5010),realm='Zapdos',role=2,characterLevel=3,xp=3,profileRevision=5,phase='PAID',observed=100,nativeProfileSha='a'*64,playerFileSha='b'*64)
        auth=dict(scope=self.scope,actor=uid(1),session=uid(2),oldProfileSha='a'*64,observed=now,nativeAuthProofSha='c'*64)
        o,ot=sign(OLD,old,keys['old']);a,at=sign(AUTH,auth,keys['auth'])
        with self.assertRaises(ValueError):helper.quote(o,ot,a,at,uid(60000),now)
        with self.assertRaises(ValueError):helper.first_service_quote(o,ot,a,at,uid(60000),now)
        end=self.lower_complete('reedglass',0,100,0);auth['observed']=end;a,at=sign(AUTH,auth,keys['auth'])
        raw,tag=helper.first_service_quote(o,ot,a,at,uid(60000),end)
        self.assertEqual(helper.first_service_quote(o,ot,a,at,uid(60000),end),(raw,tag))
        with self.assertRaises(ValueError):helper.first_service_quote(o,ot,a,at,uid(60001),end)
        rd={x:key(i+50) for i,x in enumerate(('binding','member','profile','receipt'))};policy=dict(scope=self.scope,review='explicit-selected-dungeon-reward-native-saved-no-item-grant',keys={x:digest(k) for x,k in rd.items()},lane=digest(shared.keys['DUNGEON_REWARD']),personalXp={'3':1,'6':2,'10':0},factionHealthBasisPoints=200)
        from native_stage33_rewards import REWARD
        pol,sig=sign(REWARD,policy,key(58));bridge=SelectedRewards(self.j,shared,pol,sig,key(58),rd,end,migration_authority=helper,explicit=True);host.bridge=bridge
        profile=dict(scope=self.scope,actor=uid(1),session=uid(2),realm='zapdos',role=2,xp=3,level=3,points=2,talents=[0,0,0,0],milestones=0,revision=0,originRevision=5,originBridgeSha=digest(raw),observed=end,nativeFileSha='b'*64,nativeProfileSha='a'*64)
        no=dict(profile);no.pop('originBridgeSha')
        for bad in (no,dict(profile,originBridgeSha='f'*64),dict(profile,nativeFileSha='f'*64),dict(profile,session=uid(8))):
            with self.assertRaises(ValueError):bridge.quote('reedglass',*sign(PROFILE,bad,rd['profile']),end)
        p,t=sign(PROFILE,profile,rd['profile']);m=bridge.quote('reedglass',p,t,end)
        self.assertEqual((m['originBridgeSha'],m['originRevision'],m['afterRevision'],m['xp'],m['milestones']),(digest(raw),5,1,4,1))
        plan=Plan(shared.world,shared.deployment,native_id(uid(1)),native_id(uid(2)),native_id(uid(60002)),'DUNGEON_REWARD',1,end,end+80,digest(canonical(m)))
        bridge.prepare(plan,'reedglass',p,t,end);bridge.dispatch(plan,end+1)
        receipt=dict(scope=self.scope,claim=m['claim'],nonce=plan.nonce,actor=uid(1),session=uid(2),markerSha=plan.intent,nativeFileSha='c'*64,afterProfileSha='d'*64,after={k:m[k] for k in ('afterRevision','xp','level','points','role','milestones','talents','eggAttunement')},observed=end+2)
        raw2,tag2=sign(RECEIPT,receipt,rd['receipt']);self.assertEqual(bridge.accept(plan,raw2,tag2,end+2),'settled')
        self.assertEqual(bridge.accept(plan,raw2,tag2,end+3),'replay')
        with self.assertRaises(ValueError):bridge.quote('reedglass',p,t,end+3)
        shared.close()
    def test_explicit_migration_and_selected_reward(self):self._run_migration(False)
    def test_corrected_scope_migration_owner_fence(self):self._run_migration(True)
    def _run_migration(self,corrected):
        now=self.now+1;host=Host()
        if corrected:
            import corrected_owner_fence as c
            from selected_guardian_journal import DEPLOYMENT
            self.j.close();self.path.unlink();self.scope.update(stage=c.WOODLAND,archive=c.GEOMETRY[c.WOODLAND]);raw=json.loads(self.approval)[1];raw['scope']=self.scope;self.approval,self.mac=sign(DEPLOYMENT,raw,key(99));self.j=self.open()
            shared=c.CorrectedOwnerFenceJournal(self.path.parent/'owners.sqlite',native_id(self.scope['world']),native_id(self.scope['deployment']),c.WOODLAND,c.GEOMETRY[c.WOODLAND],c.PACKSET,{k:key(i+120) for i,k in enumerate(sorted(c.LANES))},key(190),host)
        else:shared=OwnerFenceJournal(self.path.parent/'owners.sqlite',native_id(self.scope['world']),native_id(self.scope['deployment']),{k:key(i+120) for i,k in enumerate(sorted(LANES))},key(150),host)
        keys={x:key(i+60) for i,x in enumerate(('old','auth','permit','receipt'))}
        prior=dict(deployment=uid(501),world=uid(502),archive=GEOMETRY,stage=STAGE,packset=OLD_PACKSET,policy=POLICY)
        approval,tag=sign(APPROVAL,dict(prior=prior,next=self.scope,keys={k:digest(v) for k,v in keys.items()},lane=digest(shared.keys['DUNGEON_REWARD']),issued=now,expires=now+500,review='explicit-selected-same-file-profile-scope-migration',installationProofSha='e'*64),key(68))
        helper=ScopeMigration(self.j,shared,approval,tag,key(68),keys,now,explicit=True);host.bridge=helper
        old=dict(scope=prior,actor=uid(1),session=uid(5010),realm='Zapdos',role=2,characterLevel=3,xp=3,profileRevision=5,phase='HUNT_XP',observed=100,nativeProfileSha='a'*64,playerFileSha='b'*64)
        auth=dict(scope=self.scope,actor=uid(1),session=uid(2),oldProfileSha='a'*64,observed=now,nativeAuthProofSha='c'*64)
        o,ot=sign(OLD,old,keys['old']);a,at=sign(AUTH,auth,keys['auth'])
        with self.assertRaises(ValueError):helper.quote(*sign(OLD,dict(old,xp=15,characterLevel=6),keys['old']),a,at,uid(60000),now)
        raw,tag=helper.quote(o,ot,a,at,uid(60000),now);v=json.loads(raw)[1]
        plan=helper.Plan(*((c.WOODLAND,c.GEOMETRY[c.WOODLAND],c.PACKSET) if corrected else ()),shared.world,shared.deployment,native_id(uid(1)),native_id(uid(2)),native_id(uid(60000)),'DUNGEON_REWARD',1,now,now+80,digest(raw))
        helper.prepare(plan,o,ot,a,at,raw,tag,now);helper.dispatch(plan,now+1)
        receipt=dict(scope=self.scope,actor=uid(1),session=uid(2),nonce=plan.nonce,permitSha=plan.intent,oldProfileSha='a'*64,nativeFileSha='d'*64,afterProfileSha='e'*64,xp=3,level=3,role=2,profileRevision=6,milestones=0,observed=now+2)
        r,t=sign(SAVED,receipt,keys['receipt']);self.assertEqual(helper.accept(plan,r,t,now+2),'settled')
        self.assertEqual(helper.accept(plan,r,t,now+3),'replay')
        end=self.lower_complete('reedglass',0,100,30)
        profile=dict(scope=self.scope,actor=uid(1),session=uid(2),realm='zapdos',role=2,xp=3,level=3,points=2,talents=[0,0,0,0],milestones=0,revision=6,migrationProofSha=plan.intent,observed=end,nativeFileSha='d'*64,nativeProfileSha='e'*64)
        self.assertTrue(helper.current_profile_matches(profile,end))
        rd={x:key(i+50) for i,x in enumerate(('binding','member','profile','receipt'))};policy=dict(scope=self.scope,review='explicit-selected-dungeon-reward-native-saved-no-item-grant',keys={x:digest(k) for x,k in rd.items()},lane=digest(shared.keys['DUNGEON_REWARD']),personalXp={'3':1,'6':2,'10':0},factionHealthBasisPoints=200)
        from native_stage33_rewards import REWARD
        pol,sig=sign(REWARD,policy,key(58));bridge=SelectedRewards(self.j,shared,pol,sig,key(58),rd,end,migration_authority=helper,explicit=True);host.bridge=bridge
        p,t=sign(PROFILE,profile,rd['profile']);self.assertEqual(bridge.quote('reedglass',p,t,end)['xp'],4)
        with self.assertRaises(ValueError):bridge.quote('reedglass',*sign(PROFILE,dict(profile,migrationProofSha='1'*64),rd['profile']),end)
        shared.close()
if __name__=='__main__':unittest.main()
