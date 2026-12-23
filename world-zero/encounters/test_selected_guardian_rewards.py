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
    def test_fresh_corrected_first_service_native_proof(self):
        from native_stage33_rewards import REWARD
        from selected_guardian_rewards import FRESH
        end=self.lower_complete('reedglass',0,100,0)
        host=Host();shared=OwnerFenceJournal(self.path.parent/'owners.sqlite',native_id(self.scope['world']),native_id(self.scope['deployment']),{k:key(i+120) for i,k in enumerate(sorted(LANES))},key(150),host)
        keys={x:key(i+50) for i,x in enumerate(('binding','member','profile','receipt'))};freshkey=key(89)
        policy=dict(scope=self.scope,review='explicit-selected-dungeon-reward-native-saved-no-item-grant',keys={x:digest(v) for x,v in keys.items()},lane=digest(shared.keys['DUNGEON_REWARD']),personalXp={'3':1,'6':2,'10':0},factionHealthBasisPoints=200,freshOriginKey=digest(freshkey))
        raw,tag=sign(REWARD,policy,key(58));bridge=SelectedRewards(self.j,shared,raw,tag,key(58),keys,end,fresh_origin_key=freshkey,explicit=True);host.bridge=bridge
        fields=dict(scope=self.scope,actor=uid(1),session=uid(2),realm='zapdos',role=6,xp=3,level=3,points=1,talents=[2,0,0,0],originRevision=5,phase='PAID',observed=end,markerSavedTick=end-10,nativeFileSha='a'*64,nativeProfileSha='b'*64,originAttachment='origins:corrected_origin_profile',paidReceiptSha='c'*64)
        proof,proof_tag=sign(FRESH,fields,freshkey)
        profile={k:fields[k] for k in ('scope','actor','session','realm','role','xp','level','points','talents','originRevision','observed','nativeFileSha','nativeProfileSha')};profile.update(revision=0,milestones=0,originFreshSha=digest(proof))
        p,t=sign(PROFILE,profile,keys['profile'])
        with self.assertRaises(ValueError):bridge.quote('reedglass',p,t,end)
        with self.assertRaises(ValueError):bridge.register_fresh_origin(*sign(FRESH,fields,keys['profile']),end)
        with self.assertRaises(ValueError):bridge.register_fresh_origin(*sign(FRESH,dict(fields,originAttachment='origins:fifty_origin_profile'),freshkey),end)
        self.assertEqual(bridge.register_fresh_origin(proof,proof_tag,end),digest(proof))
        self.assertEqual(bridge.register_fresh_origin(proof,proof_tag,end),digest(proof))
        for bad in (dict(profile,originBridgeSha='e'*64),dict(profile,role=2),dict(profile,session=uid(20)),dict(profile,originFreshSha='e'*64)):
            with self.assertRaises(ValueError):bridge.quote('reedglass',*sign(PROFILE,bad,keys['profile']),end)
        m=bridge.quote('reedglass',p,t,end);self.assertEqual((m['originFreshSha'],m['role'],m['afterRevision'],m['xp'],m['talents']),(digest(proof),6,1,4,[2,0,0,0]))
        plan=Plan(shared.world,shared.deployment,native_id(uid(1)),native_id(uid(2)),native_id(uid(50000)),'DUNGEON_REWARD',1,end,end+80,digest(canonical(m)))
        bridge.prepare(plan,'reedglass',p,t,end);bridge.dispatch(plan,end+1)
        r=dict(scope=self.scope,claim=m['claim'],nonce=plan.nonce,actor=uid(1),session=uid(2),markerSha=plan.intent,nativeFileSha='d'*64,afterProfileSha='e'*64,after={k:m[k] for k in ('afterRevision','xp','level','points','role','milestones','talents','eggAttunement')},observed=end+2)
        raw,tag=sign(RECEIPT,r,keys['receipt']);self.assertEqual(bridge.accept(plan,raw,tag,end+2),'settled')
        self.assertEqual(bridge.accept(plan,raw,tag,end+3),'replay')
        with self.assertRaises(ValueError):bridge.quote('reedglass',p,t,end+3)
        shared.close()
    def test_corrected_selected_reward_once(self):self._run_selected_reward(False)
    def test_actual_corrected_owner_reward_once(self):self._run_selected_reward(True)
    def _run_selected_reward(self,corrected):
        from native_stage33_rewards import REWARD
        if corrected:
            import corrected_owner_fence as c
            from selected_guardian_journal import DEPLOYMENT
            self.j.close();self.path.unlink();self.scope.update(stage=c.WOODLAND,archive=c.GEOMETRY[c.WOODLAND]);raw=__import__('json').loads(self.approval)[1];raw['scope']=self.scope;self.approval,self.mac=sign(DEPLOYMENT,raw,key(99));self.j=self.open()
        end=self.lower_complete('reedglass',0,100,0)
        host=Host()
        if corrected:shared=c.CorrectedOwnerFenceJournal(self.path.parent/'owners.sqlite',native_id(self.scope['world']),native_id(self.scope['deployment']),c.WOODLAND,c.GEOMETRY[c.WOODLAND],c.PACKSET,{k:key(i+120) for i,k in enumerate(sorted(c.LANES))},key(190),host)
        else:shared=OwnerFenceJournal(self.path.parent/'owners.sqlite',native_id(self.scope['world']),native_id(self.scope['deployment']),{k:key(i+120) for i,k in enumerate(sorted(LANES))},key(150),host)
        keys={x:key(i+50) for i,x in enumerate(('binding','member','profile','receipt'))}
        policy=dict(scope=self.scope,review='explicit-selected-dungeon-reward-native-saved-no-item-grant',keys={x:digest(v) for x,v in keys.items()},lane=digest(shared.keys['DUNGEON_REWARD']),personalXp={'3':1,'6':2,'10':0},factionHealthBasisPoints=200)
        raw,tag=sign(REWARD,policy,key(58));bridge=SelectedRewards(self.j,shared,raw,tag,key(58),keys,end,explicit=True);host.bridge=bridge
        profile=dict(scope=self.scope,actor=uid(1),session=uid(2),realm='zapdos',role=2,xp=3,level=3,points=2,talents=[0,0,0,0],milestones=0,revision=1,observed=end,nativeFileSha='a'*64,nativeProfileSha='b'*64)
        p,t=sign(PROFILE,profile,keys['profile']);m=bridge.quote('reedglass',p,t,end)
        self.assertEqual((m['xp'],m['milestones'],m['afterRevision']),(4,1,2))
        plan=bridge.Plan(*((c.WOODLAND,c.GEOMETRY[c.WOODLAND],c.PACKSET) if corrected else ()),shared.world,shared.deployment,native_id(uid(1)),native_id(uid(2)),native_id(uid(50000)),'DUNGEON_REWARD',1,end,end+80,digest(canonical(m)))
        bridge.prepare(plan,'reedglass',p,t,end);bridge.dispatch(plan,end+1)
        r=dict(scope=self.scope,claim=m['claim'],nonce=plan.nonce,actor=uid(1),session=uid(2),markerSha=plan.intent,nativeFileSha='c'*64,afterProfileSha='d'*64,after={k:m[k] for k in ('afterRevision','xp','level','points','role','milestones','talents','eggAttunement')},observed=end+2)
        raw,tag=sign(RECEIPT,r,keys['receipt'])
        self.assertEqual(bridge.accept(plan,raw,tag,end+2),'settled');self.assertEqual(bridge.accept(plan,raw,tag,end+3),'replay')
        with self.assertRaises(ValueError):bridge.quote('reedglass',p,t,end+3)
        shared.close()
    def test_corrected_original_faction_lease(self):
        from native_stage33_rewards import REWARD,BIND,MEMBER,FACTION_EFFECT
        from selected_guardian_journal import TERMINAL,EGG,RETURN,CONTACTS,CONTACTS_SHA,CONTACT_GEOMETRY_SHA,ROUTES,CATALOG_SHA,GEOMETRY_PROOF_SHA
        import math
        host=Host();shared=OwnerFenceJournal(self.path.parent/'owners.sqlite',native_id(self.scope['world']),native_id(self.scope['deployment']),{k:key(i+120) for i,k in enumerate(sorted(LANES))},key(150),host)
        keys={x:key(i+50) for i,x in enumerate(('binding','member','profile','receipt'))}
        policy=dict(scope=self.scope,review='explicit-selected-dungeon-reward-native-saved-no-item-grant',keys={x:digest(v) for x,v in keys.items()},lane=digest(shared.keys['DUNGEON_REWARD']),personalXp={'3':1,'6':2,'10':0},factionHealthBasisPoints=200,effectKey=digest(key(85)))
        raw,tag=sign(REWARD,policy,key(58));bridge=SelectedRewards(self.j,shared,raw,tag,key(58),keys,self.now,effect_key=key(85),explicit=True);host.bridge=bridge
        self.lower_complete('reedglass',0,100,0);self.lower_complete('fulgar',0,200,60)
        def bind(p,a,raw,now):
            v=dict(scope=self.scope,run=p['run'],realm='zapdos',faction=uid(5999),admissionSha=digest(raw),roster=[x[:2] for x in p['seats']],observed=now,memberships=['a'*64,'b'*64])
            bridge.bind_faction(*sign(BIND,v,keys['binding']),now)
        v=self.prepare('thunderhead','pair',0,300,120,on_admit=bind);r,t=sign(TERMINAL,v,self.keys['terminal']);self.j.terminal(r,t,v['observed'])
        common={k:v[k] for k in ('scope','run','site','seats')};common.update(terminalSha=digest(r),terminalTick=v['observed'])
        q=v['observed']+10;target,_,pads=CONTACTS[v['site']]
        e=dict(**common,catalog=CONTACTS_SHA,geometry=CONTACT_GEOMETRY_SHA,contacts=[[i+1,q+i,list(pads[i]),list(target),'UP'] for i in range(2)],observed=q+1)
        er,et=sign(EGG,e,self.keys['completion']);self.j.egg(er,et,q+1)
        marks=[q+1]
        for a,b in zip(ROUTES[v['site']][1],ROUTES[v['site']][1][1:]):marks.append(marks[-1]+max(1,math.ceil(max(math.hypot(a[0]-b[0],a[2]-b[2]),abs(a[1]-b[1]))/.8)))
        member=dict(scope=self.scope,actor=uid(1),session=uid(2),realm='zapdos',faction=uid(5999),observed=marks[-1],expires=marks[-1]+40,membershipProofSha='c'*64)
        for role in (1,2):
            r=dict(**common,role=role,qualificationSha=digest(er),qualified=q+1,catalog=CATALOG_SHA,geometry=GEOMETRY_PROOF_SHA,marks=marks,samples=marks[-1]-marks[0]+1,traceSha=digest(str(role).encode()),observed=marks[-1])
            self.j.return_seat(*sign(RETURN,r,self.keys['completion']),marks[-1])
            if role==1:
                with self.assertRaises(ValueError):bridge.faction_effect_wire(*sign(MEMBER,member,keys['member']),marks[-1])
        raw,tag=bridge.faction_effect_wire(*sign(MEMBER,member,keys['member']),marks[-1])
        from native_stage33_scheduler import signed
        self.assertEqual(signed(raw,tag,key(85),FACTION_EFFECT)['maxHealthBasisPoints'],200)
        with self.assertRaises(ValueError):bridge.faction_effect_wire(*sign(MEMBER,dict(member,faction=uid(5998)),keys['member']),marks[-1])
        shared.close()
if __name__=='__main__':unittest.main()
