"""Selected corrected completion reward through actual common owner journal.
Synthetic signed data, never a player or live native grant."""
from test_selected_guardian_journal import Test as SelectedFixture,uid,key,sign
from selected_guardian_rewards import SelectedRewards
from native_stage33_rewards import PROFILE,RECEIPT,canonical,digest,native_id
from stage33_owner_fence import OwnerFenceJournal,LANES,Plan
import unittest
class Host:
    def current_authenticated(self,*a):return True
    def exclusive_native_freeze(self,*a):return True
    def independently_durable_lane_commit(self,s):return self.bridge.durable_matches(s)
class Reward(SelectedFixture):
    def test_corrected_selected_reward_once(self):
        from native_stage33_rewards import REWARD
        end=self.lower_complete('reedglass',0,100,0)
        host=Host();shared=OwnerFenceJournal(self.path.parent/'owners.sqlite',native_id(self.scope['world']),native_id(self.scope['deployment']),{k:key(i+120) for i,k in enumerate(sorted(LANES))},key(150),host)
        keys={x:key(i+50) for i,x in enumerate(('binding','member','profile','receipt'))}
        policy=dict(scope=self.scope,review='explicit-selected-dungeon-reward-native-saved-no-item-grant',keys={x:digest(v) for x,v in keys.items()},lane=digest(shared.keys['DUNGEON_REWARD']),personalXp={'3':1,'6':2,'10':0},factionHealthBasisPoints=200)
        raw,tag=sign(REWARD,policy,key(58));bridge=SelectedRewards(self.j,shared,raw,tag,key(58),keys,end,explicit=True);host.bridge=bridge
        profile=dict(scope=self.scope,actor=uid(1),session=uid(2),realm='zapdos',role=2,xp=3,level=3,points=2,talents=[0,0,0,0],milestones=0,revision=1,observed=end,nativeFileSha='a'*64,nativeProfileSha='b'*64)
        p,t=sign(PROFILE,profile,keys['profile']);m=bridge.quote('reedglass',p,t,end)
        self.assertEqual((m['xp'],m['milestones'],m['afterRevision']),(4,1,2))
        plan=Plan(shared.world,shared.deployment,native_id(uid(1)),native_id(uid(2)),native_id(uid(50000)),'DUNGEON_REWARD',1,end,end+80,digest(canonical(m)))
        bridge.prepare(plan,'reedglass',p,t,end);bridge.dispatch(plan,end+1)
        r=dict(scope=self.scope,claim=m['claim'],nonce=plan.nonce,actor=uid(1),session=uid(2),markerSha=plan.intent,nativeFileSha='c'*64,afterProfileSha='d'*64,after={k:m[k] for k in ('afterRevision','xp','level','points','role','milestones','talents','eggAttunement')},observed=end+2)
        raw,tag=sign(RECEIPT,r,keys['receipt'])
        self.assertEqual(bridge.accept(plan,raw,tag,end+2),'settled');self.assertEqual(bridge.accept(plan,raw,tag,end+3),'replay')
        with self.assertRaises(ValueError):bridge.quote('reedglass',p,t,end+3)
        shared.close()
if __name__=='__main__':unittest.main()
