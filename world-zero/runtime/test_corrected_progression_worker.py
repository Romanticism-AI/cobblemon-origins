"""Detached native-shaped signed frames; actual selected guardian/ordinary
SQLite journal, common owner fence and its exact original terminal ingress."""
import json,unittest
from uuid import UUID
from test_selected_hunt_xp import Test as HuntFixture
from test_selected_guardian_journal import uid,key,sign
from native_stage33_rewards import REWARD,PROFILE,RECEIPT,canonical,digest,native_id
from selected_guardian_rewards import SelectedRewards,FRESH
from selected_hunt_xp import PROFILE as XP_PROFILE,SAVED
from corrected_progression_worker import CorrectedProgressionWorker,FRAME,ACK
from corrected_progression_mailbox import ProgressionMailbox,CONTROL
from corrected_ordinary_worker import CLOCK,CLOCK_FILE
from native_stage33_scheduler import signed

class Test(HuntFixture):
    def test_progression_worker_exact_dual_lane(self):
        def hook(shared,ingress,legacy_host,terminal,runtime,now):
            xp=ingress.xp
            keys={x:key(i+80) for i,x in enumerate(('binding','member','profile','receipt'))}
            fresh_key=key(89);frame_key=key(88);boot=native_id(uid(45000))
            approval,tag=sign(REWARD,dict(scope=self.scope,review='explicit-selected-dungeon-reward-native-saved-no-item-grant',keys={k:digest(v) for k,v in keys.items()},lane=digest(shared.keys['DUNGEON_REWARD']),personalXp={'3':1,'6':2,'10':0},factionHealthBasisPoints=200,freshOriginKey=digest(fresh_key)),key(87))
            rewards=SelectedRewards(self.j,shared,approval,tag,key(87),keys,now,fresh_origin_key=fresh_key,explicit=True)
            work=CorrectedProgressionWorker(rewards,xp,boot,frame_key,explicit=True)
            from corrected_owner_runtime_mux import CorrectedOwnerRuntimeMux
            mux=CorrectedOwnerRuntimeMux(boot,explicit=True);shared.host=mux;mux.attach(shared);mux.bind_progression(work)
            with self.assertRaises(ValueError):mux.seal({'DROP'})
            self.assertEqual(mux.seal({'XP','DUNGEON_REWARD'}),frozenset(('XP','DUNGEON_REWARD')))
            def wire(raw,tag):return dict(raw=raw.hex(),tag=tag)
            owner,session=native_id(uid(1)),native_id(uid(2))
            first=dict(scope=self.scope,actor=uid(1),session=uid(2),realm='zapdos',role=2,xp=3,level=3,points=2,talents=[0,0,0,0],originRevision=5,phase='PAID',observed=now,markerSavedTick=now-10,nativeFileSha='a'*64,nativeProfileSha='b'*64,originAttachment='origins:corrected_origin_profile',paidReceiptSha='c'*64)
            fr,ft=sign(FRESH,first,fresh_key)
            p={k:first[k] for k in ('scope','actor','session','realm','role','level','xp','points','talents','originRevision','observed','nativeProfileSha','nativeFileSha')};p.update(revision=0,milestones=0,originFreshSha=digest(fr))
            v=dict(scope=self.scope,boot=boot,owner=owner,session=session,observed=now,reward=wire(*sign(PROFILE,p,keys['profile'])),ordinaryXp=None,freshOrigin=wire(fr,ft))
            with self.assertRaises(ValueError):work.ingest_frame(*sign(FRAME,v,key(40)),now)
            with self.assertRaises(ValueError):work.ingest_frame(*sign(FRAME,dict(v,session=native_id(uid(3))),frame_key),now)
            with self.assertRaises(ValueError):work.ingest_frame(*sign(FRAME,v,frame_key),now+16)
            root=self.path.parent/'progression';clockroot=self.path.parent/'progression-clock'
            root.mkdir(mode=0o700);clockroot.mkdir(mode=0o700)
            control_key,clock_key=key(86),key(85)
            mb=ProgressionMailbox(work,root,clockroot,clock_key,control_key,explicit=True)
            def write(path,value):path.write_bytes(canonical(value));path.chmod(0o600)
            def clock(t,bootid=UUID(boot).hex):
                write(clockroot/'current.clock',[CLOCK_FILE,wire(*sign(CLOCK,dict(scope=self.scope,boot=bootid,tick=t,callbackTick=12),clock_key))])
            def control():
                w=json.loads((root/'current.progression-control').read_bytes())
                return signed(bytes.fromhex(w['raw']),w['tag'],control_key,CONTROL)
            def evt(raw,tag):write(root/(digest(raw)+'.progression-in'),wire(raw,tag))
            write(root/(owner+'.progression-profile'),wire(*sign(FRAME,v,frame_key)))
            clock(now,uid(5555))
            with self.assertRaises(ValueError):mb.step()
            clock(now);self.assertEqual(mb.step(),1);self.assertIsNone(mb.step())
            self.assertEqual(control()['sequence'],1)
            q=next(iter(work.proposals.values()));reserved=shared.recovery_permit(q.plan)
            self.assertEqual(q.plan.lane,'DUNGEON_REWARD');self.assertEqual(q.target,'reedglass')
            self.assertIsNone(work.propose(owner,now))
            self.assertFalse(work.exclusive_native_freeze(q.plan,now+1))
            a=dict(scope=self.scope,boot=boot,phase='FROZEN',plan=q.plan.body(),observed=now+1,permit=wire(reserved.payload,reserved.tag.hex()))
            with self.assertRaises(ValueError):work.ingest_ack(*sign(ACK,dict(a,boot=native_id(uid(9999))),frame_key),now+1)
            evt(*sign(ACK,a,frame_key));clock(now+1);self.assertEqual(mb.step(),2)
            started=shared.recovery_permit(q.plan);self.assertEqual(json.loads(started.payload)['phase'],'STARTED')
            self.assertEqual(json.loads(bytes.fromhex(control()['rows'][0]['permit']['raw']))['phase'],'STARTED')
            m=json.loads(q.marker)
            r=dict(scope=self.scope,claim=m['claim'],nonce=q.plan.nonce,actor=uid(1),session=uid(2),markerSha=q.plan.intent,nativeFileSha='d'*64,afterProfileSha='e'*64,after={k:m[k] for k in ('afterRevision','xp','level','points','role','milestones','talents','eggAttunement')},observed=now+2)
            rr,rt=sign(RECEIPT,r,keys['receipt'])
            evt(rr,rt);clock(now+2);self.assertEqual(mb.step(),3)
            release=shared.release_permit(q.plan);self.assertEqual(json.loads(release.payload)['phase'],'SETTLED');self.assertEqual(work.accept(rr,rt,now+3),release)
            self.assertEqual(json.loads(bytes.fromhex(control()['rows'][0]['permit']['raw']))['phase'],'SETTLED')
            earned=dict(scope=self.scope,actor=uid(1),session=uid(2),realm='zapdos',role=2,xp=4,level=3,points=2,talents=[0,0,0,0],milestones=1,revision=1,observed=now+4,nativeFileSha='d'*64,nativeProfileSha='e'*64)
            v2=dict(v,observed=now+4,reward=wire(*sign(PROFILE,earned,keys['profile'])),ordinaryXp=wire(*sign(XP_PROFILE,earned,xp.keys['profile'])),freshOrigin=None)
            work.ingest_frame(*sign(FRAME,v2,frame_key),now+4)
            with self.assertRaises(ValueError):work.ingest_frame(*sign(FRAME,v,frame_key),now+4)
            q2,reserved2=work.propose(owner,now+4);self.assertEqual((q2.plan.lane,q2.plan.revision,q2.target),('XP',2,terminal))
            # A genuine positive no-dispatch ACK is required; early or absent
            # expiry cannot release a common reserved owner. We exercise a
            # detached separate expiry below instead of changing this STARTED case.
            a2=dict(a,plan=q2.plan.body(),observed=now+5,permit=wire(reserved2.payload,reserved2.tag.hex()))
            with self.assertRaises(ValueError):work.ingest_ack(*sign(ACK,dict(a2,phase='UNSTARTED'),frame_key),now+5)
            work.ingest_ack(*sign(ACK,a2,frame_key),now+5)
            m2=json.loads(q2.marker)
            r2=dict(scope=self.scope,claim=m2['claim'],terminal=terminal,nonce=q2.plan.nonce,actor=uid(1),session=uid(2),markerSha=q2.plan.intent,nativeFileSha='f'*64,afterProfileSha='1'*64,after={k:m2[k] for k in ('afterRevision','xp','level','points','role','milestones','talents','outcome')},observed=now+6)
            self.assertEqual(m2['xp'],5)
            rr2,rt2=sign(SAVED,r2,xp.keys['receipt'])
            with self.assertRaises(ValueError):work.accept(rr2,rt,now+6)
            self.assertEqual(json.loads(work.accept(rr2,rt2,now+6).payload)['phase'],'SETTLED')
            self.assertIsNone(shared.outstanding(owner))
            self.assertIsNone(work.propose(owner,now+6))
            with self.assertRaises(ValueError):work.ingest_frame(*sign(FRAME,v2,frame_key),now+7) # old signed earned revision cannot mint another terminal

        self._run_hunt(True,hook)
if __name__=='__main__':unittest.main()
