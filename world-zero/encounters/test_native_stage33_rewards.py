"""Only synthetic signed native fixtures; never a real player/grant."""
from test_native_stage33_scheduler import Native,uid,key,sign
from native_stage33_rewards import *
from stage33_owner_fence import OwnerFenceJournal,LANES
import unittest
class Host:
    def current_authenticated(self,*a):return True
    def exclusive_native_freeze(self,*a):return True
    def independently_durable_lane_commit(self,s):return self.bridge.durable_matches(s)
class RewardTests(Native):
    def test_optional_real_java_detached_reward_wire(self):
        import os
        from pathlib import Path
        directory=os.getenv("ORIGINS_DUNGEON_REWARD_WIRE_FIXTURE")
        if not directory:self.skipTest("explicit detached JDK21 fixture unavailable")
        path=Path(directory);marker=(path/"marker.json").read_bytes();raw=(path/"receipt.json").read_bytes();tag=(path/"receipt.hmac").read_text()
        m=json.loads(marker);v=signed(raw,tag,bytes([77])*32,RECEIPT)
        self.assertEqual(canonical(m),marker);self.assertEqual(v['markerSha'],digest(marker))
        self.assertEqual(v['after'],{k:m[k] for k in ('afterRevision','xp','level','points','role','milestones','talents','eggAttunement')})
        self.assertEqual((m['site'],m['beforeXp'],m['xp']),('moraine',5,6))
    def test_reward_saved_once(self):
        self.clear(uid(202),'reedglass',110,uid(301),uid(302),uid(303))
        host=Host();shared=OwnerFenceJournal(self.root/'owners.sqlite',native_id(self.scope['world']),native_id(self.scope['deployment']),{k:key(i+120) for i,k in enumerate(sorted(LANES))},key(150),host)
        k={x:key(i+50) for i,x in enumerate(('binding','member','profile','receipt'))}
        policy=dict(scope=self.scope,review='explicit-dungeon-reward-native-saved-no-item-grant',keys={x:digest(v) for x,v in k.items()},lane=digest(shared.keys['DUNGEON_REWARD']),personalXp={'3':1,'6':2,'10':0},factionHealthBasisPoints=200)
        pol,sig=sign(REWARD,policy,key(58));b=Rewards(self.s,shared,pol,sig,key(58),k,136);host.bridge=b
        profile=dict(scope=self.scope,actor=self.actor,session=self.session,realm='zapdos',role=2,xp=15,level=6,points=5,talents=[0,0,0,0],milestones=1,revision=4,observed=136,nativeFileSha='a'*64,nativeProfileSha='b'*64)
        raw,tag=sign(PROFILE,profile,k['profile'])
        marker=b.quote('reedglass',raw,tag,136)
        self.assertEqual(marker['xp'],16);self.assertEqual(marker['level'],6)
        plan=Plan(shared.world,shared.deployment,native_id(self.actor),native_id(self.session),native_id(uid(901)),'DUNGEON_REWARD',1,136,200,digest(canonical(marker)))
        b.prepare(plan,'reedglass',raw,tag,136);b.dispatch(plan,137)
        receipt=dict(scope=self.scope,claim=marker['claim'],nonce=plan.nonce,actor=self.actor,session=self.session,markerSha=plan.intent,nativeFileSha='c'*64,afterProfileSha='d'*64,after={k:marker[k] for k in ('afterRevision','xp','level','points','role','milestones','talents','eggAttunement')},observed=138)
        r,t=sign(RECEIPT,receipt,k['receipt'])
        self.assertEqual(b.accept(plan,r,t,138),'settled')
        self.assertEqual(b.accept(plan,r,t,139),'replay')
        with self.assertRaises(ValueError):b.quote('reedglass',raw,tag,139)
        current=dict(scope=self.scope,actor=self.actor,session=self.session,realm='Zapdos',role=2,characterLevel=6,xp=16,profileRevision=5,phase='DUNGEON_REWARD',observed=139,nativeProfileSha='d'*64,playerFileSha='c'*64)
        self.assertTrue(b.current_profile_matches(current));self.assertFalse(b.current_profile_matches(dict(current,xp=17)))
        self.s.db.execute("DELETE FROM native33_return_evidence WHERE run=?",(uid(202),));self.s.db.commit()
        self.assertFalse(b.current_profile_matches(current))

        shared.close()
    def test_first_service_reward_revision_one(self):
        self.roster=[dict(self.roster[0],level=3)]
        self.clear(uid(202),'reedglass',110,uid(301),uid(302),uid(303))
        host=Host();shared=OwnerFenceJournal(self.root/'owners.sqlite',native_id(self.scope['world']),native_id(self.scope['deployment']),{k:key(i+120) for i,k in enumerate(sorted(LANES))},key(150),host)
        k={x:key(i+50) for i,x in enumerate(('binding','member','profile','receipt'))}
        policy=dict(scope=self.scope,review='explicit-dungeon-reward-native-saved-no-item-grant',keys={x:digest(v) for x,v in k.items()},lane=digest(shared.keys['DUNGEON_REWARD']),personalXp={'3':1,'6':2,'10':0},factionHealthBasisPoints=200)
        pol,sig=sign(REWARD,policy,key(58));b=Rewards(self.s,shared,pol,sig,key(58),k,136);host.bridge=b
        profile=dict(scope=self.scope,actor=self.actor,session=self.session,realm='zapdos',role=2,xp=3,level=3,points=2,talents=[0,0,0,0],milestones=0,revision=0,originRevision=5,observed=136,nativeFileSha='a'*64,nativeProfileSha='b'*64)
        for corrupt in (dict(profile,originRevision=4),dict(profile,xp=4),dict(profile,revision=1)):
            with self.assertRaises(ValueError):b.quote('reedglass',*sign(PROFILE,corrupt,k['profile']),136)
        raw,tag=sign(PROFILE,profile,k['profile']);marker=b.quote('reedglass',raw,tag,136)
        self.assertEqual((marker['beforeRevision'],marker['originRevision'],marker['afterRevision'],marker['xp'],marker['milestones']),(0,5,1,4,1))
        plan=Plan(shared.world,shared.deployment,native_id(self.actor),native_id(self.session),native_id(uid(901)),'DUNGEON_REWARD',1,136,200,digest(canonical(marker)))
        b.prepare(plan,'reedglass',raw,tag,136);b.dispatch(plan,137)
        r,t=sign(RECEIPT,dict(scope=self.scope,claim=marker['claim'],nonce=plan.nonce,actor=self.actor,session=self.session,markerSha=plan.intent,nativeFileSha='c'*64,afterProfileSha='d'*64,after={x:marker[x] for x in ('afterRevision','xp','level','points','role','milestones','talents','eggAttunement')},observed=138),k['receipt'])
        self.assertEqual(b.accept(plan,r,t,138),'settled');shared.close()
    def test_original_faction_and_dual_return(self):
        self.roster=[dict(self.roster[0],level=10),dict(actor=uid(7),session=uid(8),realm='zapdos',level=10,profileProofSha='6'*64,lead=uid(9),root='F036',species='cobblemon:bulbasaur',className='Mage')]
        host=Host();shared=OwnerFenceJournal(self.root/'owners.sqlite',native_id(self.scope['world']),native_id(self.scope['deployment']),{k:key(i+120) for i,k in enumerate(sorted(LANES))},key(150),host)
        k={x:key(i+50) for i,x in enumerate(('binding','member','profile','receipt'))}
        policy=dict(scope=self.scope,review='explicit-dungeon-reward-native-saved-no-item-grant',keys={x:digest(v) for x,v in k.items()},lane=digest(shared.keys['DUNGEON_REWARD']),personalXp={'3':1,'6':2,'10':0},factionHealthBasisPoints=200,effectKey=digest(key(91)))
        pol,sig=sign(REWARD,policy,key(58));b=Rewards(self.s,shared,pol,sig,key(58),k,100,effect_key=key(91));host.bridge=b
        members=[self.actor,uid(7)]
        for run,site,start,base in [(uid(220),'reedglass',110,320),(uid(221),'fulgar',150,330),(uid(222),'thunderhead',190,340)]:
            self.assertEqual(self.act('admit',run,start,dict(dungeon=site,roster=self.roster,expires=start+300)),'native-admitted')
            if site=='thunderhead':
                admission=self.s.db.execute('SELECT event FROM native33_events WHERE run=? AND kind="admit"',(run,)).fetchone()[0]
                binding=dict(scope=self.scope,run=run,realm='zapdos',faction=uid(55),admission=admission,roster=[[x['actor'],x['session']] for x in self.roster],observed=start,memberships=['a'*64,'b'*64])
                b.bind_faction(*sign(BIND,binding,k['binding']),start)
            for i,phase in enumerate(('prepare','test','combine'),1):self.assertEqual(self.act(phase,run,start+i,dict(participants=members)),'advanced')
            bind=dict(guardianEntity=uid(base),guardianPokemon=uid(base+1),supportEntity=uid(base+100),supportPokemon=uid(base+101))
            self.assertEqual(self.act('bind',run,start+4,bind),'native-bound')
            self.assertEqual(self.act('guardian',run,start+5,dict(**bind,battle=uid(base+2),participants=members,directContributionProofSha='2'*64,leads=[x['lead'] for x in self.roster])),'advanced')
            if site=='thunderhead':self.assertEqual(self.act('egg',run,start+20,dict(participants=members)),'advanced')
            finish=start+(100 if site=='thunderhead' else 25)
            self.assertEqual(self.act('return',run,finish,dict(participant=self.actor)),'return-witnessed')
            member=dict(scope=self.scope,actor=self.actor,session=self.session,realm='zapdos',faction=uid(55),observed=finish,expires=finish+40,membershipProofSha='c'*64)
            with self.assertRaises(ValueError):b.faction_entitlement(*sign(MEMBER,member,k['member']),finish)
            self.assertEqual(self.act('return',run,finish+1,dict(participant=uid(7)),actor=uid(7),session=uid(8)),'complete')
        self.assertEqual(b.faction_entitlement(*sign(MEMBER,member,k['member']),291)['maxHealthBasisPoints'],200)
        wire,tag=b.faction_effect_wire(*sign(MEMBER,member,k['member']),291)
        self.assertEqual(signed(wire,tag,key(91),FACTION_EFFECT)['maxHealthBasisPoints'],200)
        with self.assertRaises(ValueError):b.faction_entitlement(*sign(MEMBER,dict(member,faction=uid(56)),k['member']),291)
        self.s.db.execute("DELETE FROM native33_egg_evidence WHERE run=?",(uid(222),));self.s.db.commit()
        with self.assertRaises(ValueError):b.faction_entitlement(*sign(MEMBER,member,k['member']),292)
        shared.close()
if __name__=='__main__':unittest.main()
