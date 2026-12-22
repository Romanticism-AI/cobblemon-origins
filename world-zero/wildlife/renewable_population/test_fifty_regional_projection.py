"""Synthetic independent signed native profile + actual SQLite scheduler reducer tests."""
import tempfile,unittest,hmac,json
from hashlib import md5
from pathlib import Path
from uuid import UUID
from fifty_regional_projection import *
from fifty_scope import FiftyScope
from native_stage33_scheduler import (NativeStage33Scheduler,DEPLOYMENT_DOMAIN,EVENT_DOMAIN,FAMILY,PURPOSE,CATALOG,digest,canonical as schcanonical)
from scheduler import catalog
from synthetic_stage33_guardian_fixture import proof as synthetic_guardian
from stage33_return_routes import CATALOG_SHA,GEOMETRY_PROOF_SHA
def uid(i):return f'{i:032x}'
def key(i):return bytes([i])*32
def sign(domain,obj,k):
    raw=schcanonical([domain,obj]);return raw,hmac.digest(k,raw,'sha256').hex()
class Test(unittest.TestCase):
 def setUp(self):
    self.t=tempfile.TemporaryDirectory();self.s=FiftyScope(UUID(int=100),UUID(int=101));self.actor=uid(1);self.session=uid(2);self.keys={k:key(i+10) for i,k in enumerate(sorted(FAMILY))};self.c=1000
    a=dict(scope=self.s.fields(),keys={k:digest(v) for k,v in self.keys.items()},issued=100,expires=10000,review='explicit-native-stage33-canonical-scheduler-no-reward',catalogSha=CATALOG,installationProofSha='3'*64,nativeHostProofSha='4'*64)
    raw,mac=sign(DEPLOYMENT_DOMAIN,a,key(99))
    self.scheduler=NativeStage33Scheduler(Path(self.t.name)/'scheduler.sqlite',catalog(),raw,mac,key(99),digest(key(99)),self.keys,100,explicit=True);self.p=ProjectionIssuer(self.s,self.scheduler,key(90),key(91))
 def tearDown(self):self.scheduler.close();self.t.cleanup()
 def profile(self,phase,xp,lv,revision,t,**changes):
    p=dict(scope=self.s.fields(),actor=self.actor,session=self.session,realm='Zapdos',role=1,characterLevel=lv,xp=xp,profileRevision=revision,phase=phase,observed=t,nativeProfileSha='a'*64,playerFileSha='b'*64)|changes
    raw=canonical(p);tag=hmac.digest(key(90),canonical([PROFILE,p]),'sha256')
    return raw,tag
 def test_pre_paid_levels_and_wrong_scope(self):
    for phase,xp,lv,rev in [('CLASS',0,1,2),('MOUTH',1,2,3),('FIELD',2,2,4),('PAID',3,3,5)]:
        result=self.p.join(*self.profile(phase,xp,lv,rev,100))
        self.assertIsNotNone(result);self.assertEqual(result[0]['regionalMilestoneLevel'],0);self.assertEqual(result[0]['characterLevel'],lv)
        self.assertEqual(result[1],hmac.digest(key(91),canonical([PROJECTION,result[0]]),'sha256'))
    self.assertIsNone(self.p.join(*self.profile('HOME',0,1,1,100)))
    self.assertIsNone(self.p.join(*self.profile('CLASS',0,2,2,100)))
    self.assertIsNone(self.p.join(*self.profile('CLASS',0,1,2,100,scope={**self.s.fields(),'stage':'f'*64})))
 def act(self,k,run,t,payload):
    self.c+=1;v=dict(scope=self.s.fields(),kind=k,run=run,event=uid(self.c),actor=self.actor,session=self.session,observed=t,payload=payload,nativeProofSha=digest(uid(self.c).encode()))
    if k=='guardian':
        v,evidence=synthetic_guardian(self.scheduler,v,self.keys['guardian']);raw,tag=sign(EVENT_DOMAIN,v,self.keys['guardian'])
        return self.scheduler.ingest(raw,tag,'guardian',t,guardian_evidence=evidence)
    if k=='return':
        # Explicit synthetic signed native route wire only; never bypass
        # real Stage33 ingress or derive a qualification from client data.
        row=self.scheduler.db.execute("SELECT raw FROM native33_events WHERE run=? AND kind='guardian'",(run,)).fetchone()
        qualifying=json.loads(row[0])[1]
        original=self.scheduler._roster(run,t)
        event=UUID(bytes=md5(('ORIGINS-STAGE33-NATIVE-RETURN-V1\n'+run+'\n'+self.actor+'\n'+self.session+'\n'+qualifying['event']).encode('ascii'),usedforsecurity=False).digest(),version=3).hex
        marks=[qualifying['observed']+1,t] # actual Reedglass 15-edge route needs elapsed travel
        evidence=schcanonical(['ORIGINS-STAGE33-NATIVE-RETURN-EVIDENCE-V1',self.s.fields(),run,'reedglass',CATALOG_SHA,GEOMETRY_PROOF_SHA,
            digest(b'synthetic test permit'), 'guardian',qualifying['event'],qualifying['observed'],
            [[r['actor'],r['session'],r['lead']] for r in original],1,marks,marks[-1]-marks[0]+1,digest(b'synthetic test native trace')])
        v.update(event=event,nativeProofSha=digest(evidence))
        raw,tag=sign(EVENT_DOMAIN,v,self.keys['return'])
        return self.scheduler.ingest(raw,tag,'return',t,return_evidence=(evidence,hmac.digest(self.keys['return'],evidence,'sha256').hex()))
    raw,tag=sign(EVENT_DOMAIN,v,self.keys[PURPOSE[k]]);return self.scheduler.ingest(raw,tag,PURPOSE[k],t)
 def test_real_committed_milestone_lineage_required_for_later_level(self):
    self.assertIsNone(self.p.join(*self.profile('HUNT_XP',6,4,1,101)))
    run=uid(202);roster=[dict(actor=self.actor,session=self.session,realm='zapdos',level=6,profileProofSha='5'*64,lead=uid(3),root='F003',species='cobblemon:magikarp',className='Warrior')]
    self.assertEqual(self.act('admit',run,110,dict(dungeon='reedglass',roster=roster,expires=200)),'native-admitted')
    for i,k in enumerate(('prepare','test','combine'),1):self.assertEqual(self.act(k,run,110+i,dict(participants=[self.actor])),'advanced')
    self.assertEqual(self.act('bind',run,114,dict(guardianEntity=uid(301),guardianPokemon=uid(302))),'native-bound')
    self.assertEqual(self.act('guardian',run,115,dict(guardianEntity=uid(301),guardianPokemon=uid(302),battle=uid(303),participants=[self.actor],directContributionProofSha='2'*64,leads=[uid(3)])),'advanced')
    self.assertIsNone(self.p.join(*self.profile('HUNT_XP',6,4,1,115)))
    self.assertEqual(self.act('return',run,116,dict(participant=self.actor)),'rejected')
    self.assertEqual(self.act('return',run,132,dict(participant=self.actor)),'complete')
    self.assertEqual(self.p.join(*self.profile('HUNT_XP',6,4,1,132))[0]['regionalMilestoneLevel'],3)
    self.assertIsNone(self.p.join(*self.profile('HUNT_XP',21,7,1,132)))
    self.scheduler.db.execute('DELETE FROM native33_return_evidence WHERE run=?',(run,));self.scheduler.db.commit()
    self.assertIsNone(self.p.join(*self.profile('HUNT_XP',6,4,1,133)))
if __name__=='__main__':unittest.main()
