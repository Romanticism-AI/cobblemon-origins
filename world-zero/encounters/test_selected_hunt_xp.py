"""Detached signed proofs, real SQLite + common XP owner fence; no native play."""
import tempfile,unittest
from pathlib import Path
from test_selected_guardian_journal import Test as Fixture,uid,key,sign
from selected_guardian_journal import PACKSET,POLICY as GUARDIAN_POLICY,GEOMETRY,PAIR,SOLO,DEPLOYMENT,SelectedJournal
from selected_hunt_xp import *
from selected_ordinary_population import SelectedOrdinaryPopulation,POLICY_PATH,POLICY_PIN,APPROVAL,PREPARED,RESERVE,ABSENCE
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
        pk=dict(prepared=key(70),generation=keys['generation'],reservation=key(71),engagement=keys['engagement'],absence=key(72))
        policy_raw=POLICY_PATH.read_bytes();guard=json.loads(policy_raw)['nativeGuardProof']
        pop_approval,pop_tag=sign(APPROVAL,dict(scope=self.scope,review='explicit-corrected-static-ordinary-candidate-no-auto-spawn',keys={k:digest(v) for k,v in pk.items()},policySha=POLICY_PIN,geometryRetentionSha=guard,nativeHostSha='c'*64,issued=self.now,expires=self.now+10000),key(73))
        pop=SelectedOrdinaryPopulation(self.j,policy_raw,pop_approval,pop_tag,key(73),pk,end,explicit=True)
        a=dict(scope=self.scope,review='explicit-corrected-ordinary-native-hunt-xp-no-spawn',keys={k:digest(v) for k,v in keys.items()},lane=digest(shared.keys['XP']),sitePolicy=SITES_PIN,retentionSha=guard,nativeHostSha='b'*64,issued=self.now,expires=self.now+10000)
        approval,atag=sign(POLICY,a,key(59));xp=SelectedHuntXP(self.j,shared,approval,atag,key(59),keys,end,population=pop,explicit=True);host.bridge=xp
        slot='reedlock-fen-floodgate/bed-01';site=xp.sites[slot];common=dict(scope=self.scope,slot=slot,generation=1,entity=uid(5001),pokemon=uid(5002))
        with self.j.txn():regional=digest(canonical(self.j._milestones(uid(1),'zapdos',end)))
        gate=dict(actor=uid(1),session=uid(2),characterLevel=3,regionalMilestoneLevel=3,profileProofSha='a'*64,authProofSha='b'*64,regionalProofSha=regional)
        prepared=dict(**common,**{k:site[k] for k in ('species','family','realm','level','region','witness')},mode='ordinary-battle-v2',observed=end+1,dayTime=1000,retentionProofSha=guard,**gate)
        pr,prt=sign(PREPARED,prepared,pk['prepared']);prepared_sha=pop.prepare(pr,prt,end+1)
        pop.start_insertion(slot,1,prepared_sha,end+2)
        generation={k:prepared[k] for k in ('scope','slot','generation','entity','pokemon','species','family','realm','level','region','witness','mode','retentionProofSha')};generation.update(observed=end+3,insertionProofSha='a'*64)
        g,gt=sign(GEN,generation,keys['generation'])
        with self.assertRaises(ValueError):pop.bound(*sign(GEN,dict(generation,observed=end+2),keys['generation']),end+2)
        self.assertEqual(pop.bound(g,gt,end+3),digest(g))
        reservation=dict(**common,**gate,lead=uid(3),observed=end+4,expires=end+40,generationSha=digest(g))
        re,ret=sign(RESERVE,reservation,pk['reservation']);reservation_sha=pop.reserve(re,ret,end+4)
        seat=dict(**common,actor=uid(1),session=uid(2),lead=uid(3),battle=uid(5003))
        eng=dict(**seat,generationSha=digest(g),observed=end+5,authProofSha=gate['authProofSha'],regionalProofSha=regional,reservationProofSha=reservation_sha)
        e,et=sign(ENG,eng,keys['engagement']);v=dict(**seat,generationSha=digest(g),engagementSha=digest(e),started=end+5,ended=end+7,observed=end+8,reason='NATIVE_PVW_DEFEAT',faintedAt=1,faced=True)
        t,tt=sign(TERM,v,keys['terminal'])
        with self.assertRaises(ValueError):xp.terminal(g,gt,e,et,t,tt,end+8) # raw signature alone is not retained native engagement
        with self.assertRaises(ValueError):pop.engage(*sign(ENG,dict(eng,observed=end+4),keys['engagement']),end+4)
        self.assertEqual(pop.engage(e,et,end+5),digest(e))
        with self.assertRaises(ValueError):xp.terminal(g,gt,e,et,*sign(TERM,dict(v,faced=False),keys['terminal']),end+8)
        with self.assertRaises(ValueError):xp.terminal(*sign(GEN,dict(generation,mode='capture-only-v2'),keys['generation']),e,et,t,tt,end+8)
        terminal=xp.terminal(g,gt,e,et,t,tt,end+8);self.assertEqual(xp.terminal(g,gt,e,et,t,tt,end+9),terminal)
        p=dict(scope=self.scope,actor=uid(1),session=uid(2),realm='zapdos',role=2,xp=5,level=3,points=2,talents=[0,0,0,0],milestones=1,revision=2,observed=end+9,nativeFileSha='d'*64,nativeProfileSha='e'*64)
        profile,pt=sign(PROFILE,p,keys['profile']);m=xp.quote(terminal,profile,pt,end+9)
        self.assertEqual((m['outcome'],m['xp'],m['level'],m['points'],m['afterRevision']),('EARNED',6,4,3,3))
        blocked=xp.quote(terminal,*sign(PROFILE,dict(p,milestones=0),keys['profile']),end+9)
        self.assertEqual((blocked['outcome'],blocked['xp'],blocked['level']),('MILESTONE_REQUIRED',5,3))
        with self.assertRaises(ValueError):xp.quote(terminal,*sign(PROFILE,dict(p,session=uid(999)),keys['profile']),end+9)
        plan=Plan(shared.world,shared.deployment,native_id(uid(1)),native_id(uid(2)),native_id(uid(60000)),'XP',1,end+9,end+80,digest(canonical(m)))
        xp.prepare(plan,terminal,profile,pt,end+9);xp.dispatch(plan,end+10)
        r=dict(scope=self.scope,claim=m['claim'],terminal=terminal,nonce=plan.nonce,actor=uid(1),session=uid(2),markerSha=plan.intent,nativeFileSha='f'*64,afterProfileSha='a'*64,after={k:m[k] for k in ('afterRevision','xp','level','points','role','milestones','talents','outcome')},observed=end+11)
        rr,rt=sign(SAVED,r,keys['receipt']);self.assertEqual(xp.accept(plan,rr,rt,end+11),'settled');self.assertEqual(xp.accept(plan,rr,rt,end+12),'replay')
        with self.assertRaises(ValueError):xp.quote(terminal,profile,pt,end+12)
        # Actual detached native-shaped online export scanner: an old Pokemon UUID
        # in saved entity NBT refuses despite signed flush and export.
        from selected_ordinary_saved_absence import CorrectedOrdinarySavedAbsence,FLUSH,STAGE as LIVE_STAGE
        from test_saved_absence import root,compound,integer,long,region,ordinary,pokemon
        from uuid import UUID
        import gzip
        live=self.path.parent/'live';live.mkdir(mode=0o700);(live/'entities').mkdir();region_path=live/'entities/r.0.0.mca'
        (live/'level.dat').write_bytes(gzip.compress(root(compound('Data',integer('DataVersion',3955)+long('Time',end+11)))))
        f=dict(scope=self.scope,slot=slot,generation=1,entity=uid(5001),pokemon=uid(5002),terminalSha=terminal,terminalTick=end+8,flushTick=end+11,boot=uid(70000))
        fk,sk,ek=key(74),key(75),key(76);fr,ft=sign(FLUSH,f,fk)
        st=live.stat();stage=dict(scope=self.scope,boot=f['boot'],policySha=POLICY_PIN,rootPathSha=digest(str(live).encode()),rootDevice=str(st.st_dev),rootInode=str(st.st_ino),issuedTick=end+10,expiresTick=end+80,nativeInstallationProofSha='a'*64);sr,stg=sign(LIVE_STAGE,stage,sk)
        absence=CorrectedOrdinarySavedAbsence(pop,fk,sk,ek,pk['absence'],explicit=True)
        region_path.write_bytes(region([pokemon(UUID(hex=uid(9001)),UUID(hex=uid(5002)))]))
        bad=absence.export(live,self.path.parent/'alias-export',fr,ft,sr,stg,end+12)
        with self.assertRaises(ValueError):absence.issue(bad,end+12)
        region_path.write_bytes(region([ordinary(UUID(hex=uid(9001)))]))
        good=absence.export(live,self.path.parent/'good-export',fr,ft,sr,stg,end+12)
        raw_abs,tag_abs=absence.issue(good,end+12)
        # Complete empty actual entity roster is also legal, not an artificial
        # positive-count requirement. Still exact independently signed stage/save.
        region_path.unlink();empty=absence.export(live,self.path.parent/'empty-export',fr,ft,sr,stg,end+12);self.assertIsNotNone(absence.issue(empty,end+12))
        ready=pop.retire(raw_abs,tag_abs,end+12);self.assertTrue(end+12+site['cooldownMinTicks']<=ready<=end+12+site['cooldownMaxTicks'])
        next_p=dict(prepared,generation=2,entity=uid(5101),pokemon=uid(5102),observed=ready-1)
        with self.assertRaises(ValueError):pop.prepare(*sign(PREPARED,next_p,pk['prepared']),ready-1)
        next_p['observed']=ready;self.assertIsNotNone(pop.prepare(*sign(PREPARED,next_p,pk['prepared']),ready))
        self.j.db.execute('DELETE FROM corrected_hunt_identity WHERE id=?',(uid(5002),))
        with self.assertRaises(ValueError):xp.terminal(g,gt,e,et,t,tt,end+12)
        shared.close()
if __name__=='__main__':unittest.main()
