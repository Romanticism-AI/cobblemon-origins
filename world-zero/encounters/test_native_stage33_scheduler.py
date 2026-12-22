import hashlib,hmac,sqlite3,tempfile,unittest,os,math
from pathlib import Path
from native_stage33_scheduler import *
from scheduler import catalog,Scheduler
from native_stage33_event_spool import HEADER,ingest_exact
from synthetic_stage33_guardian_fixture import proof as synthetic_guardian

def uid(i):return f'{i:032x}'
def key(i):return bytes([i])*32
def sign(domain,value,k):
    raw=canonical([domain,value]);return raw,hmac.digest(k,raw,'sha256').hex()
class Native(unittest.TestCase):
    def setUp(self):
        self.t=tempfile.TemporaryDirectory();self.root=Path(self.t.name);self.path=self.root/'stage33-native.sqlite'
        self.scope=dict(deployment=uid(100),world=uid(101),archive=GEOMETRY,policy=POLICY,stage=STAGE,packset=PACKSET)
        self.keys={k:key(i+10) for i,k in enumerate(sorted(FAMILY))}
        self.auth=dict(scope=self.scope,keys={k:digest(v) for k,v in self.keys.items()},issued=100,expires=10000,review='explicit-native-stage33-canonical-scheduler-no-reward',catalogSha=CATALOG,installationProofSha='3'*64,nativeHostProofSha='4'*64)
        self.k=key(99);self.approval,self.mac=sign(DEPLOYMENT_DOMAIN,self.auth,self.k)
        self.s=self.open();self.counter=1000
        self.actor=uid(1);self.session=uid(2);self.roster=[dict(actor=self.actor,session=self.session,realm='zapdos',level=6,profileProofSha='5'*64,lead=uid(3),root='F003',species='cobblemon:magikarp',className='Warrior')]
    def tearDown(self):self.s.close();self.t.cleanup()
    def open(self,now=100,path=None):
        return NativeStage33Scheduler(path or self.path,catalog(),self.approval,self.mac,self.k,digest(self.k),self.keys,now,explicit=True)
    def pkt(self,kind,run,t,payload,*,actor=None,session=None,scope=None):
        self.counter+=1
        v=dict(scope=scope or self.scope,kind=kind,run=run,event=uid(self.counter),actor=actor or self.actor,session=session or self.session,observed=t,payload=payload,nativeProofSha=digest(uid(self.counter).encode()))
        return (*sign(EVENT_DOMAIN,v,self.keys[PURPOSE[kind]]),PURPOSE[kind])
    def guardian_packet(self,run,t,payload,**kw):
        p=self.pkt('guardian',run,t,payload,**kw);v,evidence=synthetic_guardian(self.s,json.loads(p[0])[1],self.keys['guardian'])
        return (*sign(EVENT_DOMAIN,v,self.keys['guardian']),'guardian'),evidence
    def return_packet(self,run,t,payload,*,actor=None,session=None,scope=None):
        # Explicit synthetic only: independent route wire fixture, not a
        # native player/callback. Test can deliberately produce wrong data.
        actor=actor or self.actor;session=session or self.session;scope=scope or self.scope
        site=self.s.db.execute('SELECT dungeon FROM runs WHERE id=?',(run,)).fetchone()[0]
        kind,pads=ROUTES[site]
        terminal=self.s.db.execute('SELECT raw FROM native33_events WHERE run=? AND kind=?',(run,kind)).fetchone()
        if terminal is None:return self.pkt('return',run,t,payload,actor=actor,session=session,scope=scope),None
        q=json.loads(terminal[0])[1];roster=self.s._roster(run,t);wire=[[p['actor'],p['session'],p['lead']] for p in roster]
        role=next(i+1 for i,p in enumerate(roster) if p['actor']==actor)
        original_session=wire[role-1][1]
        event=uuid.UUID(bytes=md5(('ORIGINS-STAGE33-NATIVE-RETURN-V1\n'+run+'\n'+actor+'\n'+original_session+'\n'+q['event']).encode('ascii'),usedforsecurity=False).digest(),version=3).hex
        marks=[t]
        for a,b in reversed(list(zip(pads,pads[1:]))):
            marks.append(marks[-1]-max(1,math.ceil(max(math.hypot(a[0]-b[0],a[2]-b[2]),abs(a[1]-b[1]))/.8)))
        marks.reverse()
        evidence=canonical(['ORIGINS-STAGE33-NATIVE-RETURN-EVIDENCE-V1',scope,run,site,CATALOG_SHA,GEOMETRY_PROOF_SHA,
            digest((run+actor+'synthetic-permit').encode()),kind,q['event'],q['observed'],wire,role,marks,marks[-1]-marks[0]+1,digest((run+actor+'synthetic-trace').encode())])
        evidence_mac=hmac.digest(self.keys['return'],evidence,'sha256').hex()
        v=dict(scope=scope,kind='return',run=run,event=event,actor=actor,session=session,observed=t,payload=payload,nativeProofSha=digest(evidence))
        return (*sign(EVENT_DOMAIN,v,self.keys['return']),'return'),(evidence,evidence_mac)
    def egg_packet(self,run,t,payload,*,actor=None,session=None,scope=None):
        # Explicit synthetic only. No genuine native interaction minted.
        actor=actor or self.actor;session=session or self.session;scope=scope or self.scope
        site=self.s.db.execute('SELECT dungeon FROM runs WHERE id=?',(run,)).fetchone()[0]
        terminal=self.s.db.execute("SELECT raw FROM native33_events WHERE run=? AND kind='guardian'",(run,)).fetchone()
        if terminal is None or site not in CONTACTS:return self.pkt('egg',run,t,payload,actor=actor,session=session,scope=scope),None
        g=json.loads(terminal[0])[1];roster=self.s._roster(run,t);wire=[[x['actor'],x['session'],x['lead']] for x in roster]
        event=uuid.UUID(bytes=md5(('ORIGINS-STAGE33-NATIVE-EGG-V1\n'+run+'\n'+g['event']).encode('ascii'),usedforsecurity=False).digest(),version=3).hex
        target,_,pads=CONTACTS[site]
        contacts=[[*seat,t-i,list(pad),list(target),'UP'] for i,(seat,pad) in enumerate(zip(wire,pads,strict=True))]
        evidence=canonical(['ORIGINS-STAGE33-NATIVE-EGG-CONTACTS-V1',scope,run,site,CONTACTS_SHA,CONTACT_GEOMETRY_SHA,
            digest((run+'synthetic-capstone-permit').encode()),g['event'],g['observed'],wire,contacts,2])
        v=dict(scope=scope,kind='egg',run=run,event=event,actor=actor,session=session,observed=t,payload=payload,nativeProofSha=digest(evidence))
        return (*sign(EVENT_DOMAIN,v,self.keys['egg']),'egg'),(evidence,hmac.digest(self.keys['egg'],evidence,'sha256').hex())
    def act(self,kind,run,t,payload,**kw):
        if kind=='guardian':
            pkt,evidence=self.guardian_packet(run,t,payload,**kw)
            return self.s.ingest(*pkt,t,guardian_evidence=evidence)
        if kind=='return':
            pkt,evidence=self.return_packet(run,t,payload,**kw)
            return self.s.ingest(*pkt,t,return_evidence=evidence)
        if kind=='egg':
            pkt,evidence=self.egg_packet(run,t,payload,**kw)
            return self.s.ingest(*pkt,t,egg_evidence=evidence)
        return self.s.ingest(*self.pkt(kind,run,t,payload,**kw),t)
    def clear(self,run,dungeon,start,guardian,mon,battle):
        self.assertEqual(self.act('admit',run,start,dict(dungeon=dungeon,roster=self.roster,expires=start+100)),'native-admitted')
        for i,kind in enumerate(('prepare','test','combine'),1):
            self.assertEqual(self.act(kind,run,start+i,dict(participants=[self.actor])),'advanced')
        self.assertEqual(self.act('bind',run,start+4,dict(guardianEntity=guardian,guardianPokemon=mon)),'native-bound')
        v,evidence=self.guardian_packet(run,start+5,dict(guardianEntity=guardian,guardianPokemon=mon,battle=battle,participants=[self.actor],directContributionProofSha='2'*64,leads=[x['lead'] for x in self.roster]))
        self.assertEqual(self.s.ingest(*v,start+5),'rejected')
        self.assertEqual(self.s.ingest(*v,start+5,guardian_evidence=evidence),'advanced')
        self.assertEqual(self.s.ingest(*v,start+6,guardian_evidence=evidence),'repeat')
        self.assertEqual(self.act('return',run,start+25,dict(participant=self.actor)),'complete')
        return v,evidence
    def test_nonfixture_stage3_6_restart_projection(self):
        self.assertFalse(self.s.fixture)
        with self.assertRaises(PermissionError):self.s.open('reedglass',WORLD,[],100,300)
        self.assertEqual(self.s.milestone(self.actor,'zapdos',100)['regionalMilestoneLevel'],0)
        self.assertEqual(self.act('admit',uid(201),101,dict(dungeon='fulgar',roster=self.roster,expires=200)),'rejected')
        v,evidence=self.clear(uid(202),'reedglass',110,uid(301),uid(302),uid(303))
        self.assertEqual(self.s.milestone(self.actor,'zapdos',135)['regionalMilestoneLevel'],3)
        self.s.close();self.s=self.open(136)
        self.assertEqual(self.s.ingest(*v,136,guardian_evidence=evidence),'repeat')
        self.clear(uid(203),'fulgar',140,uid(304),uid(305),uid(306))
        m=self.s.milestone(self.actor,'zapdos',165)
        self.assertEqual(m['regionalMilestoneLevel'],6);self.assertEqual(m['realm'],'Zapdos');self.assertEqual(len(m['nativeLineage']),2)
        self.assertEqual(self.s.db.execute('SELECT count(*) FROM outbox').fetchone(),(0,))
        self.s.close();self.s=self.open(166);self.assertEqual(self.s.milestone(self.actor,'zapdos',166)['schedulerMilestoneProofSha'],m['schedulerMilestoneProofSha'])
        self.s.db.execute('DELETE FROM proofs WHERE id=?',('cobblemon:'+native_id(uid(303)),));self.s.db.commit()
        self.assertIsNone(self.s.milestone(self.actor,'zapdos',167))
    def test_saved_clock_and_exact_return_evidence_restart(self):
        self.s.close()
        now=2**32+100
        self.auth=dict(self.auth,issued=now,expires=now+10000)
        self.approval,self.mac=sign(DEPLOYMENT_DOMAIN,self.auth,self.k)
        self.s=self.open(now)
        self.clear(uid(250),'reedglass',now+10,uid(501),uid(502),uid(503))
        finished=now+35
        before=self.s.milestone(self.actor,'zapdos',finished)
        self.assertEqual(before['regionalMilestoneLevel'],3)
        event,raw,mac=self.s.db.execute("SELECT event,raw,mac FROM native33_events WHERE kind='return'").fetchone()
        proof=self.s.db.execute('SELECT raw,mac FROM native33_return_evidence WHERE event=?',(event,)).fetchone()
        self.s.close();self.s=self.open(finished+1)
        self.assertEqual(self.s.ingest(raw,mac,'return',finished+1),'rejected')
        self.assertEqual(self.s.ingest(raw,mac,'return',finished+1,return_evidence=proof),'repeat')
        self.assertEqual(self.s.milestone(self.actor,'zapdos',finished+1)['schedulerMilestoneProofSha'],before['schedulerMilestoneProofSha'])
        self.assertEqual(ticks(2**63-1),2**63-1)
        for x in (2**63,-1,True,1.0):
            with self.assertRaises(ValueError):ticks(x)
        self.s.db.execute('DELETE FROM native33_return_evidence WHERE event=?',(event,));self.s.db.commit()
        self.assertIsNone(self.s.milestone(self.actor,'zapdos',finished+2))
        self.assertEqual(self.s.ingest(raw,mac,'return',finished+2,return_evidence=proof),'rejected')
    def test_fresh_exact_same_site_clear_repairs_only_invalid_native_pointer(self):
        one=uid(660);two=uid(661)
        self.clear(one,'reedglass',110,uid(701),uid(702),uid(703))
        self.clear(two,'fulgar',150,uid(704),uid(705),uid(706))
        self.assertEqual(self.s.milestone(self.actor,'zapdos',175)['regionalMilestoneLevel'],6)
        self.s.db.execute('DELETE FROM native33_guardian_evidence WHERE run=?',(one,));self.s.db.commit()
        self.assertIsNone(self.s.milestone(self.actor,'zapdos',176))
        # New fresh valid L3 receipt replaces only the invalid pointer; the
        # earlier separately verified L6 can't project before the new L3.
        recovered=uid(662);self.clear(recovered,'reedglass',190,uid(707),uid(708),uid(709))
        self.assertEqual(self.s.db.execute("SELECT run FROM milestone_clears WHERE dungeon='reedglass'").fetchone(),(recovered,))
        self.assertEqual(self.s.milestone(self.actor,'zapdos',215)['regionalMilestoneLevel'],3)
        # A repeated valid L3 clear must preserve its original valid pointer.
        self.clear(uid(663),'reedglass',230,uid(710),uid(711),uid(712))
        self.assertEqual(self.s.db.execute("SELECT run FROM milestone_clears WHERE dungeon='reedglass'").fetchone(),(recovered,))
        new_two=uid(664);self.clear(new_two,'fulgar',270,uid(713),uid(714),uid(715))
        self.assertEqual(self.s.db.execute("SELECT run FROM milestone_clears WHERE dungeon='fulgar'").fetchone(),(new_two,))
        self.assertEqual(self.s.milestone(self.actor,'zapdos',295)['regionalMilestoneLevel'],6)
        self.s.close();self.s=self.open(296)
        self.assertEqual(self.s.milestone(self.actor,'zapdos',296)['regionalMilestoneLevel'],6)
        # Original historical canonical proof remains readable, unrepaired
        # terminal raw is never invented, and no duplicate reward.
        self.assertEqual(self.s.db.execute("SELECT count(*) FROM runs WHERE status='complete'").fetchone(),(5,))
        self.assertIsNone(self.s.db.execute('SELECT raw FROM native33_guardian_evidence WHERE run=?',(one,)).fetchone())
        self.assertEqual(self.s.db.execute('SELECT count(*) FROM outbox').fetchone(),(0,))
    def test_scope_auth_stale_identity_and_fixture_refusal(self):
        run=uid(210)
        p=self.pkt('admit',run,110,dict(dungeon='reedglass',roster=self.roster,expires=200))
        self.assertEqual(self.s.ingest(*p,151),'rejected')
        self.assertEqual(self.s.ingest(p[0],'0'*64,p[2],110),'rejected')
        self.assertEqual(self.s.ingest(p[0],p[1],'guardian',110),'rejected')
        scope=dict(self.scope,packset='0'*64)
        self.assertEqual(self.s.ingest(*self.pkt('admit',run,110,dict(dungeon='reedglass',roster=self.roster,expires=200),scope=scope),110),'rejected')
        wrong=[dict(self.roster[0],className='Mage')]
        self.assertEqual(self.act('admit',uid(211),110,dict(dungeon='reedglass',roster=wrong,expires=200)),'rejected')
        self.assertEqual(self.s.ingest(*p,110),'native-admitted')
        self.assertEqual(self.act('prepare',run,111,dict(participants=[self.actor]),session=uid(88)),'rejected')
        self.assertEqual(self.act('guardian',run,111,dict(guardianEntity=uid(301),guardianPokemon=uid(302),battle=uid(303),participants=[self.actor],directContributionProofSha='2'*64,leads=[x['lead'] for x in self.roster])),'rejected')
        fixture=self.root/'fixture.sqlite';q=Scheduler(fixture,catalog(),fixture=True);q.close()
        with self.assertRaises(ValueError):self.open(110,fixture)
        self.assertEqual(self.s.db.execute('SELECT stage FROM runs').fetchall(),[(0,)])
    def test_monotonic_approval_renewal_and_old_receipts(self):
        v,evidence=self.clear(uid(202),'reedglass',110,uid(301),uid(302),uid(303))
        before=self.s.milestone(self.actor,'zapdos',135)
        self.s.close()
        old=(self.approval,self.mac)
        new=dict(self.auth,issued=9000,expires=20000)
        self.approval,self.mac=sign(DEPLOYMENT_DOMAIN,new,self.k)
        self.s=self.open(10001)
        after=self.s.milestone(self.actor,'zapdos',10001)
        self.assertEqual(before['schedulerMilestoneProofSha'],after['schedulerMilestoneProofSha'])
        self.assertEqual(self.s.ingest(*v,10001,guardian_evidence=evidence),'repeat')
        self.assertEqual(self.s.db.execute('SELECT count(*) FROM native33_approvals').fetchone(),(2,))
        self.approval,self.mac=old
        with self.assertRaises(ValueError):self.open(9001)
        self.s.db.execute('DELETE FROM native33_approvals WHERE digest=?',(digest(old[0]),));self.s.db.commit()
        self.assertIsNone(self.s.milestone(self.actor,'zapdos',10002))
    def test_unique_native_proof_and_expiry_release_original_seat(self):
        run=uid(205);p=self.pkt('admit',run,110,dict(dungeon='reedglass',roster=self.roster,expires=120))
        self.assertEqual(self.s.ingest(*p,110),'native-admitted')
        raw,mac,purpose=self.pkt('prepare',run,111,dict(participants=[self.actor]))
        other=json.loads(raw)[1];other['nativeProofSha']=json.loads(p[0])[1]['nativeProofSha']
        self.assertEqual(self.s.ingest(*sign(EVENT_DOMAIN,other,self.keys[purpose]),purpose,111),'rejected')
        self.assertEqual(self.s.ingest(raw,mac,purpose,111),'advanced')
        self.assertEqual(self.act('admit',uid(206),121,dict(dungeon='reedglass',roster=self.roster,expires=200)),'native-admitted')
        self.assertEqual(self.s.db.execute('SELECT status FROM runs WHERE id=?',(run,)).fetchone(),('expired',))
        self.assertEqual(self.s.db.execute('SELECT count(*) FROM native33_proof_burn').fetchone(),(3,))
    def test_pair_requires_both_original_actors_and_returns(self):
        self.roster.append(dict(actor=uid(7),session=uid(8),realm='zapdos',level=6,profileProofSha='6'*64,lead=uid(9),root='F036',species='cobblemon:bulbasaur',className='Mage'))
        run=uid(207);members=[self.actor,uid(7)]
        self.assertEqual(self.act('admit',run,110,dict(dungeon='reedglass',roster=self.roster,expires=200)),'native-admitted')
        for i,k in enumerate(('prepare','test','combine'),1):
            self.assertEqual(self.act(k,run,110+i,dict(participants=members)),'advanced')
        self.assertEqual(self.act('bind',run,114,dict(guardianEntity=uid(301),guardianPokemon=uid(302),supportEntity=uid(401),supportPokemon=uid(402))),'native-bound')
        p=dict(guardianEntity=uid(301),guardianPokemon=uid(302),supportEntity=uid(401),supportPokemon=uid(402),battle=uid(303),participants=[self.actor],directContributionProofSha='2'*64,leads=[x['lead'] for x in self.roster])
        self.assertEqual(self.act('guardian',run,115,p),'rejected')
        p['participants']=members
        self.assertEqual(self.act('guardian',run,115,p),'advanced')
        self.assertEqual(self.s.ingest(*self.pkt('return',run,130,dict(participant=self.actor)),130),'rejected') # no exact path capability
        self.assertEqual(self.act('return',run,116,dict(participant=self.actor)),'rejected') # too fast
        self.assertEqual(self.act('return',run,130,dict(participant=self.actor)),'return-witnessed')
        self.assertEqual(self.s.milestone(self.actor,'zapdos',130)['regionalMilestoneLevel'],0)
        self.assertEqual(self.act('return',run,131,dict(participant=uid(7)),actor=uid(7),session=uid(99)),'rejected')
        self.assertEqual(self.act('return',run,131,dict(participant=uid(7)),actor=uid(7),session=uid(8)),'complete')
        self.assertEqual(self.s.milestone(self.actor,'zapdos',131)['regionalMilestoneLevel'],3)
        self.assertEqual(self.s.milestone(uid(7),'zapdos',131)['regionalMilestoneLevel'],3)
        self.assertEqual(self.s.db.execute('SELECT count(*) FROM outbox').fetchone(),(0,))
    def test_capstone_requires_original_pair_and_native_egg(self):
        self.roster=[dict(self.roster[0],level=10),dict(actor=uid(7),session=uid(8),realm='zapdos',level=10,profileProofSha='6'*64,lead=uid(9),root='F036',species='cobblemon:bulbasaur',className='Mage')]
        members=[self.actor,uid(7)]
        def complete_pair(run,dungeon,start,base,egg=False):
            self.assertEqual(self.act('admit',run,start,dict(dungeon=dungeon,roster=self.roster,expires=start+300)),'native-admitted')
            for i,k in enumerate(('prepare','test','combine'),1):
                self.assertEqual(self.act(k,run,start+i,dict(participants=members)),'advanced')
            self.assertEqual(self.act('bind',run,start+4,dict(guardianEntity=uid(base),guardianPokemon=uid(base+1),supportEntity=uid(base+100),supportPokemon=uid(base+101))),'native-bound')
            p=dict(guardianEntity=uid(base),guardianPokemon=uid(base+1),supportEntity=uid(base+100),supportPokemon=uid(base+101),battle=uid(base+2),participants=members,directContributionProofSha='2'*64,leads=[x['lead'] for x in self.roster])
            self.assertEqual(self.act('guardian',run,start+5,p),'advanced')
            if egg:
                self.assertEqual(self.act('return',run,start+6,dict(participant=self.actor)),'rejected')
                self.assertEqual(self.s.ingest(*self.pkt('egg',run,start+20,dict(participants=members)),start+20),'rejected')
                self.assertEqual(self.act('egg',run,start+20,dict(participants=[self.actor])),'rejected')
                packet,evidence=self.egg_packet(run,start+20,dict(participants=members));raw,mac=evidence
                altered=json.loads(raw);altered[10][1]=list(altered[10][0]);proof=canonical(altered)
                event=json.loads(packet[0])[1];event['nativeProofSha']=digest(proof)
                self.assertEqual(self.s.ingest(*sign(EVENT_DOMAIN,event,self.keys['egg']),'egg',start+20,
                    egg_evidence=(proof,hmac.digest(self.keys['egg'],proof,'sha256').hex())),'rejected') # one actor twice
                altered=json.loads(raw);altered[5]='f'*64;proof=canonical(altered);event['nativeProofSha']=digest(proof)
                self.assertEqual(self.s.ingest(*sign(EVENT_DOMAIN,event,self.keys['egg']),'egg',start+20,
                    egg_evidence=(proof,hmac.digest(self.keys['egg'],proof,'sha256').hex())),'rejected') # changed source geometry

                self.assertEqual(self.act('egg',run,start+20,dict(participants=members)),'advanced')
            finish=start+(100 if egg else 25)
            self.assertEqual(self.act('return',run,finish,dict(participant=self.actor)),'return-witnessed')
            self.assertEqual(self.act('return',run,finish+1,dict(participant=uid(7)),actor=uid(7),session=uid(8)),'complete')
        self.assertEqual(self.act('admit',uid(201),101,dict(dungeon='thunderhead',roster=self.roster[:1],expires=200)),'rejected')
        complete_pair(uid(220),'reedglass',110,320)
        complete_pair(uid(221),'fulgar',150,323)
        complete_pair(uid(222),'thunderhead',190,326,True)
        self.assertEqual(self.s.db.execute('SELECT sealed FROM egg_seals WHERE run=?',(uid(222),)).fetchone(),(1,))
        self.assertEqual(self.s.db.execute('SELECT count(*) FROM milestone_clears WHERE run=?',(uid(222),)).fetchone(),(2,))
        self.assertEqual(self.s.db.execute('SELECT count(*) FROM outbox').fetchone(),(0,))
        self.assertEqual(self.s.db.execute('SELECT count(*) FROM realm_ownership').fetchone(),(0,))
        self.assertEqual(self.s.milestone(self.actor,'zapdos',291)['regionalMilestoneLevel'],6)
        event,raw,mac=self.s.db.execute("SELECT event,raw,mac FROM native33_events WHERE run=? AND kind='return' ORDER BY rowid LIMIT 1",(uid(222),)).fetchone()
        proof=self.s.db.execute('SELECT raw,mac FROM native33_return_evidence WHERE event=?',(event,)).fetchone()
        self.assertEqual(self.s.ingest(raw,mac,'return',292,return_evidence=proof),'repeat')
        self.s.db.execute('DELETE FROM native33_egg_evidence WHERE run=?',(uid(222),));self.s.db.commit()
        self.assertEqual(self.s.ingest(raw,mac,'return',293,return_evidence=proof),'rejected')
    def test_guardian_terminal_rejects_malformed_or_changed_signed_evidence(self):
        run=uid(650)
        self.assertEqual(self.act('admit',run,110,dict(dungeon='reedglass',roster=self.roster,expires=200)),'native-admitted')
        for i,kind in enumerate(('prepare','test','combine'),1):self.assertEqual(self.act(kind,run,110+i,dict(participants=[self.actor])),'advanced')
        binding=dict(guardianEntity=uid(301),guardianPokemon=uid(302))
        self.assertEqual(self.act('bind',run,114,binding),'native-bound')
        packet,evidence=self.guardian_packet(run,115,dict(**binding,battle=uid(303),participants=[self.actor],leads=[uid(3)],directContributionProofSha='2'*64))
        v=json.loads(packet[0])[1];raw,mac=evidence
        for corrupt in (b'{}',b'{"0":1,"1":2,"2":3}',b'[0,1,2]',b'["ORIGINS-STAGE33-SOLO-GUARDIAN-EVIDENCE-V1",{},{}]',raw+b'x'):
            self.assertEqual(self.s.ingest(*packet,115,guardian_evidence=(corrupt,hmac.digest(self.keys['guardian'],corrupt,'sha256').hex())),'rejected')
        doc=json.loads(raw);doc[1][8]=[[1,'tackle',12,12]]
        doc[2][-1]=digest(canonical(doc[1]));v['payload']['directContributionProofSha']=doc[2][-1];v['nativeProofSha']=digest(canonical(doc[2]))
        invalid=canonical(doc)
        self.assertEqual(self.s.ingest(*sign(EVENT_DOMAIN,v,self.keys['guardian']),'guardian',115,
            guardian_evidence=(invalid,hmac.digest(self.keys['guardian'],invalid,'sha256').hex())),'rejected')
        self.assertEqual(self.s.db.execute('SELECT count(*) FROM native33_guardian_evidence').fetchone(),(0,))
        self.assertEqual(self.s.ingest(*packet,115,guardian_evidence=evidence),'advanced')
        self.assertEqual(self.s.ingest(*packet,116,guardian_evidence=(raw,'0'*64)),'rejected')
        self.assertEqual(self.s.ingest(*packet,116,guardian_evidence=evidence),'repeat')
    def test_long_native_guardian_evidence_cannot_expand_other_transport(self):
        run=uid(670)
        self.assertEqual(self.act('admit',run,110,dict(dungeon='reedglass',roster=self.roster,expires=200)),'native-admitted')
        for i,k in enumerate(('prepare','test','combine'),1):self.assertEqual(self.act(k,run,110+i,dict(participants=[self.actor])),'advanced')
        bind=dict(guardianEntity=uid(801),guardianPokemon=uid(802))
        self.assertEqual(self.act('bind',run,114,bind),'native-bound')
        packet,evidence=self.guardian_packet(run,115,dict(**bind,battle=uid(803),participants=[self.actor],leads=[uid(3)],directContributionProofSha='2'*64))
        v=json.loads(packet[0])[1];doc=json.loads(evidence[0])
        # Explicit stress-wire fixture, not a claim that a low-level stock
        # guardian has this much HP or an actual native battle occurred.
        doc[1][7]=256;doc[1][8]=[[i,'tackle',257-i,256-i] for i in range(1,257)]
        doc[2][-1]=digest(canonical(doc[1]));v['payload']['directContributionProofSha']=doc[2][-1];v['nativeProofSha']=digest(canonical(doc[2]))
        raw=canonical(doc);self.assertGreater(len(raw),4096)
        packet,mac=sign(EVENT_DOMAIN,v,self.keys['guardian']);ev=v['event'];spool=self.root/'long-guardian';spool.mkdir(mode=0o700)
        eventpath=spool/f'native33-event-{ev}.review';evidencepath=spool/f'native33-guardian-evidence-{ev}.review'
        eventpath.write_bytes(HEADER+b'\nguardian\n'+str(len(packet)).encode()+b'\n'+mac.encode()+b'\n'+packet);eventpath.chmod(0o600)
        f=b'ORIGINS-STAGE33-SOLO-GUARDIAN-EVIDENCE-SPOOL-1\n'+str(len(raw)).encode()+b'\n'+hmac.digest(self.keys['guardian'],raw,'sha256').hex().encode()+b'\n'+raw
        evidencepath.write_bytes(f);evidencepath.chmod(0o600)
        self.assertEqual(ingest_exact(self.s,spool,ev,115),'advanced')
        self.assertEqual(ingest_exact(self.s,spool,ev,116),'repeat')
        eventpath.write_bytes(f)
        self.assertEqual(ingest_exact(self.s,spool,ev,116),'rejected')
        self.assertEqual(self.s.db.execute('SELECT length(raw) FROM native33_guardian_evidence').fetchone(),(len(raw),))
    def test_all_stage33_guardian_terminal_scopes_and_durable_revocation(self):
        # Every canonical pairing, every allowed solo (6), plus no synthetic
        # generic shortcut. First/second roster slots are distinct per realm.
        realm_sites={'articuno':('moraine','iceglass','whiteout'),'zapdos':('reedglass','fulgar','thunderhead'),'moltres':('cinderline','blackglass','ashencrown')}
        count=0;start=110;first_pair=None
        for ri,(realm,sites) in enumerate(realm_sites.items()):
            for pair in (False,True):
                off=10000+ri*1000+(100 if pair else 0)
                self.actor=uid(off+1);self.session=uid(off+2)
                self.roster=[dict(actor=self.actor,session=self.session,realm=realm,level=10,profileProofSha='5'*64,lead=uid(off+3),root='F001',species='cobblemon:geodude',className='Guardian')]
                if pair:self.roster.append(dict(actor=uid(off+7),session=uid(off+8),realm=realm,level=10,profileProofSha='6'*64,lead=uid(off+9),root='F004',species='cobblemon:pidgey',className='Hunter'))
                members=[x['actor'] for x in self.roster]
                for ix,site in enumerate(sites if pair else sites[:2]):
                    count+=1;run=uid(off+20+ix);base=off+30+ix*10
                    self.assertEqual(self.act('admit',run,start,dict(dungeon=site,roster=self.roster,expires=start+500)),'native-admitted',site)
                    for n,k in enumerate(('prepare','test','combine'),1):self.assertEqual(self.act(k,run,start+n,dict(participants=members)),'advanced')
                    bind=dict(guardianEntity=uid(base),guardianPokemon=uid(base+1))
                    if pair:bind.update(supportEntity=uid(base+2),supportPokemon=uid(base+3))
                    self.assertEqual(self.act('bind',run,start+4,bind),'native-bound')
                    packet,evidence=self.guardian_packet(run,start+5,dict(**bind,battle=uid(base+4),participants=members,leads=[x['lead'] for x in self.roster],directContributionProofSha='2'*64))
                    self.assertEqual(self.s.ingest(*packet,start+5),'rejected')
                    self.assertEqual(self.s.ingest(*packet,start+5,guardian_evidence=evidence),'advanced',site)
                    self.assertEqual(self.s.ingest(*packet,start+6,guardian_evidence=evidence),'repeat')
                    if ix==2:self.assertEqual(self.act('egg',run,start+20,dict(participants=members)),'advanced')
                    finish=start+300
                    for n,seat in enumerate(self.roster):
                        self.assertEqual(self.act('return',run,finish+n,dict(participant=seat['actor']),actor=seat['actor'],session=seat['session']),'complete' if n==len(members)-1 else 'return-witnessed',site)
                    if pair and first_pair is None:first_pair=(run,packet,evidence,self.actor,realm)
                    start+=500
        self.assertEqual(count,15)
        self.assertEqual(self.s.db.execute('SELECT count(*) FROM native33_guardian_evidence').fetchone(),(15,))
        self.assertEqual(self.s.db.execute('SELECT count(*) FROM outbox').fetchone(),(0,))
        run,packet,evidence,actor,realm=first_pair
        now=start
        self.assertEqual(self.s.milestone(actor,realm,now)['regionalMilestoneLevel'],6)
        ev=self.s.db.execute("SELECT raw,mac FROM native33_events WHERE run=? AND kind='return' ORDER BY rowid LIMIT 1",(run,)).fetchone()
        e0=json.loads(ev[0])[1]['event'];route=self.s.db.execute('SELECT raw,mac FROM native33_return_evidence WHERE event=?',(e0,)).fetchone()
        self.s.close();self.s=self.open(now)
        self.assertEqual(self.s.ingest(*packet,now,guardian_evidence=evidence),'repeat')
        self.s.db.execute('DELETE FROM native33_guardian_evidence WHERE run=?',(run,));self.s.db.commit()
        self.assertEqual(self.s.ingest(*packet,now,guardian_evidence=evidence),'rejected')
        self.assertEqual(self.s.ingest(*ev,'return',now,return_evidence=route),'rejected')
        self.assertIsNone(self.s.milestone(actor,realm,now))
    def test_exact_private_event_spool(self):
        raw,mac,purpose=self.pkt('admit',uid(210),110,dict(dungeon='reedglass',roster=self.roster,expires=200))
        event=json.loads(raw)[1]['event'];root=self.root/'spool';root.mkdir(mode=0o700)
        p=root/f'native33-event-{event}.review'
        def write(data):
            p.write_bytes(data);p.chmod(0o600)
        exact=b'\n'.join((HEADER,purpose.encode(),str(len(raw)).encode(),mac.encode(),raw))
        write(exact);self.assertEqual(ingest_exact(self.s,root,event,110),'native-admitted')
        self.assertEqual(ingest_exact(self.s,root,event,110),'repeat')
        p.chmod(0o644);self.assertEqual(ingest_exact(self.s,root,event,110),'rejected')
        write(exact.replace(b'\nadmission\n',b'\nguardian\n',1));self.assertEqual(ingest_exact(self.s,root,event,110),'rejected')
        write(exact);p.unlink();p.symlink_to(self.path)
        self.assertEqual(ingest_exact(self.s,root,event,110),'rejected')
    @unittest.skipUnless(os.getenv('ORIGINS_NATIVE33_SPOOL_FIXTURE'),'exact compiled Java synthetic transport not supplied')
    def test_compiled_java_cross_language_event(self):
        root=Path(os.environ['ORIGINS_NATIVE33_SPOOL_FIXTURE']).resolve()
        self.assertEqual(ingest_exact(self.s,root,uid(1001),110),'native-admitted')
        self.assertEqual(ingest_exact(self.s,root,uid(1001),110),'repeat')
        self.assertEqual(self.s.db.execute('SELECT stage,native_entity FROM runs WHERE id=?',(uid(210),)).fetchone(),(0,None))
        # Actual Java synthetic solo terminal event + independent direct evidence.
        self.counter=2000;run=uid(210)
        for i,kind in enumerate(('prepare','test','combine'),1):
            self.assertEqual(self.act(kind,run,110+i,dict(participants=[self.actor])),'advanced')
        self.assertEqual(self.act('bind',run,114,dict(guardianEntity=uid(301),guardianPokemon=uid(302))),'native-bound')
        wrong=dict(guardianEntity=uid(301),guardianPokemon=uid(302),battle=uid(303),participants=[self.actor],leads=[uid(99)],directContributionProofSha='2'*64)
        self.assertEqual(self.act('guardian',run,115,wrong),'rejected')
        files=[p for p in root.glob('native33-guardian-evidence-*.review') if p.read_bytes().startswith(b'ORIGINS-STAGE33-SOLO-GUARDIAN-EVIDENCE-SPOOL-1')]
        if not files:self.skipTest('separate exact Java synthetic guardian exporter fixture not supplied')
        self.assertEqual(len(files),1);evidence=files[0];event=evidence.name.removeprefix('native33-guardian-evidence-').removesuffix('.review')
        packet=root/f'native33-event-{event}.review';local=self.root/'guardian-spool';local.mkdir(mode=0o700)
        (local/packet.name).write_bytes(packet.read_bytes());(local/packet.name).chmod(0o600)
        self.assertEqual(ingest_exact(self.s,local,event,115),'rejected')
        ep=local/evidence.name;ep.write_bytes(evidence.read_bytes()+b'x');ep.chmod(0o600)
        self.assertEqual(ingest_exact(self.s,local,event,115),'rejected')
        ep.write_bytes(evidence.read_bytes());self.assertEqual(ingest_exact(self.s,local,event,115),'advanced')
        self.assertEqual(ingest_exact(self.s,local,event,116),'repeat')
        self.assertEqual(self.act('return',run,130,dict(participant=self.actor)),'complete')
        self.assertEqual(self.s.milestone(self.actor,'zapdos',130)['regionalMilestoneLevel'],3)

    def test_exact_reedglass_native_pair_scope_and_original_returns(self):
        # Synthetic signatures explicitly exercise the real named pair spool
        # parser and scheduler; no native terminal or player is manufactured.
        run=uid(615);members=[self.actor,uid(7)]
        self.roster=[dict(self.roster[0],level=3,root='F056',species='cobblemon:shinx',className='Rogue'),
            dict(actor=uid(7),session=uid(8),realm='zapdos',level=3,profileProofSha='6'*64,lead=uid(9),root='F036',species='cobblemon:bulbasaur',className='Mage')]
        self.assertEqual(self.act('admit',run,110,dict(dungeon='reedglass',roster=self.roster,expires=200)),'native-admitted')
        for i,k in enumerate(('prepare','test','combine'),1):
            self.assertEqual(self.act(k,run,110+i,dict(participants=members)),'advanced')
        ids=[uid(x) for x in (401,402,403,404)];binding=dict(zip(('guardianEntity','guardianPokemon','supportEntity','supportPokemon'),ids))
        self.assertEqual(self.act('bind',run,114,binding),'native-bound')
        event=uid(405);battle=uid(406);leads=[x['lead'] for x in self.roster]
        direct=['ORIGINS-STAGE33-NATIVE-PAIR-DIRECT-HP-V1',self.scope,run,'reedglass',battle,*leads,ids[1],ids[3],'attack','attack',
                [['attack','first','guardian','tackle',1,15,0],['attack','second','support','vinewhip',1,16,0]]]
        direct_sha=digest(canonical(direct));spool=self.root/'reedglass-pair';spool.mkdir(mode=0o700)
        evpath=spool/f'native33-event-{event}.review';proofpath=spool/f'native33-guardian-evidence-{event}.review'
        def write(manifest):
            native=['ORIGINS-STAGE33-NATIVE-PAIR-POST-CLOSE-V1',self.scope,run,'reedglass',manifest,'1'*64,battle,
                self.actor,self.session,uid(7),uid(8),*ids,115,1,1,direct_sha]
            evidence=canonical(['ORIGINS-STAGE33-PAIR-GUARDIAN-EVIDENCE-V1',direct,native])
            v=dict(scope=self.scope,kind='guardian',run=run,event=event,actor=self.actor,session=self.session,observed=115,
                nativeProofSha=digest(canonical(native)),payload=dict(**binding,battle=battle,participants=members,leads=leads,directContributionProofSha=direct_sha))
            raw,mac=sign(EVENT_DOMAIN,v,self.keys['guardian'])
            evpath.write_bytes(HEADER+b'\nguardian\n'+str(len(raw)).encode()+b'\n'+mac.encode()+b'\n'+raw);evpath.chmod(0o600)
            proofpath.write_bytes(b'ORIGINS-STAGE33-PAIR-GUARDIAN-EVIDENCE-SPOOL-1\n'+str(len(evidence)).encode()+b'\n'+hmac.digest(self.keys['guardian'],evidence,'sha256').hex().encode()+b'\n'+evidence);proofpath.chmod(0o600)
        write('cd2d52ad92b1693426a4cf3f20204461dd5ab0f7e0d75ae4cde488f96b7ab12d')
        self.assertEqual(ingest_exact(self.s,spool,event,115),'rejected')
        write('bf9b66ed3b5122c2945f2461b8383ab8bec8a286db79e36c9864eaaafcbb868b')
        self.assertEqual(ingest_exact(self.s,spool,event,115),'advanced')
        self.assertEqual(self.act('return',run,145,dict(participant=self.actor)),'return-witnessed')
        self.assertEqual(self.s.milestone(self.actor,'zapdos',145)['regionalMilestoneLevel'],0)
        self.assertEqual(self.act('return',run,147,dict(participant=uid(7)),actor=uid(7),session=uid(8)),'complete')
        self.assertEqual(self.s.milestone(self.actor,'zapdos',147)['regionalMilestoneLevel'],3)
        self.assertEqual(self.s.milestone(uid(7),'zapdos',147)['regionalMilestoneLevel'],3)

    @unittest.skipUnless(os.getenv('ORIGINS_NATIVE33_SPOOL_FIXTURE'),'exact compiled Java synthetic transport not supplied')
    def test_compiled_java_pair_terminal_transport(self):
        root=Path(os.environ['ORIGINS_NATIVE33_SPOOL_FIXTURE']).resolve()
        files=[p for p in root.glob('native33-guardian-evidence-*.review') if p.read_bytes().startswith(b'ORIGINS-STAGE33-PAIR-GUARDIAN-EVIDENCE-SPOOL-1')]
        if not files:self.skipTest('separate exact Java synthetic pair exporter fixture not supplied')
        self.assertEqual(len(files),1);evidence=files[0];event=evidence.name.removeprefix('native33-guardian-evidence-').removesuffix('.review')
        self.actor=uid(11);self.session=uid(12);self.counter=3000;run=uid(220);members=[self.actor,uid(17)]
        self.roster=[dict(actor=self.actor,session=self.session,realm='moltres',level=3,profileProofSha='5'*64,lead=uid(13),root='F001',species='cobblemon:geodude',className='Guardian'),dict(actor=uid(17),session=uid(18),realm='moltres',level=3,profileProofSha='6'*64,lead=uid(19),root='F065',species='cobblemon:charmander',className='Mage')]
        self.assertEqual(self.act('admit',run,110,dict(dungeon='cinderline',roster=self.roster,expires=200)),'native-admitted')
        for i,k in enumerate(('prepare','test','combine'),1):
            self.assertEqual(self.act(k,run,110+i,dict(participants=members)),'advanced')
        self.assertEqual(self.act('bind',run,114,dict(guardianEntity=uid(401),guardianPokemon=uid(402),supportEntity=uid(403),supportPokemon=uid(404))),'native-bound')
        packet=root/f'native33-event-{event}.review';local=self.root/'guardian-pair-spool';local.mkdir(mode=0o700)
        (local/packet.name).write_bytes(packet.read_bytes());(local/packet.name).chmod(0o600)
        self.assertEqual(ingest_exact(self.s,local,event,115),'rejected')
        ep=local/evidence.name;ep.write_bytes(evidence.read_bytes()+b'x');ep.chmod(0o600)
        self.assertEqual(ingest_exact(self.s,local,event,115),'rejected')
        ep.write_bytes(evidence.read_bytes())
        self.assertEqual(ingest_exact(self.s,local,event,115),'advanced')
        self.assertEqual(ingest_exact(self.s,local,event,116),'repeat')
        returns=list(root.glob('native33-return-evidence-*.review'))
        self.assertEqual(len(returns),2)
        by_role={}
        for source in returns:
            raw=source.read_bytes();body=json.loads(raw.split(b'\n',3)[3]);role=body[11];self.assertNotIn(role,by_role)
            event=source.name.removeprefix('native33-return-evidence-').removesuffix('.review')
            packet=root/f'native33-event-{event}.review';local_event=local/packet.name
            local_event.write_bytes(packet.read_bytes());local_event.chmod(0o600)
            by_role[role]=(event,local/source.name,raw)
        first,first_file,first_raw=by_role[1];second,second_file,second_raw=by_role[2]
        self.assertEqual(ingest_exact(self.s,local,first,117),'rejected') # no raw return proof
        first_file.write_bytes(second_raw);first_file.chmod(0o600)
        self.assertEqual(ingest_exact(self.s,local,first,117),'rejected') # other original seat
        first_file.write_bytes(first_raw+b'x')
        self.assertEqual(ingest_exact(self.s,local,first,117),'rejected')
        first_file.write_bytes(first_raw)
        self.assertEqual(ingest_exact(self.s,local,first,117),'return-witnessed')
        self.assertEqual(ingest_exact(self.s,local,first,117),'repeat')
        self.assertEqual(self.s.milestone(self.actor,'moltres',117)['regionalMilestoneLevel'],0)
        # The first already-returned original actor can independently leave.
        self.assertEqual(self.act('leave',run,117,dict(participant=self.actor,reason='native-disconnect')),'native-left')
        second_file.write_bytes(second_raw);second_file.chmod(0o600)
        self.assertEqual(ingest_exact(self.s,local,second,118),'complete')
        for actor in members:self.assertEqual(self.s.milestone(actor,'moltres',118)['regionalMilestoneLevel'],3)
        self.assertEqual(self.s.db.execute('SELECT count(*) FROM outbox').fetchone(),(0,))

    @unittest.skipUnless(os.getenv('ORIGINS_NATIVE33_SPOOL_FIXTURE'),'exact compiled Java synthetic contact transport not supplied')
    def test_compiled_java_egg_dual_contact_transport(self):
        fixture=Path(os.environ['ORIGINS_NATIVE33_SPOOL_FIXTURE']).resolve()
        files=list(fixture.glob('native33-egg-evidence-*.review'));self.assertEqual(len(files),1)
        source=files[0];event=source.name.removeprefix('native33-egg-evidence-').removesuffix('.review')
        self.roster=[dict(self.roster[0],level=10),dict(actor=uid(7),session=uid(8),realm='zapdos',level=10,profileProofSha='6'*64,lead=uid(9),root='F036',species='cobblemon:bulbasaur',className='Mage')]
        members=[self.actor,uid(7)]
        def qualify(run,dungeon,start,base,finish):
            self.assertEqual(self.act('admit',run,start,dict(dungeon=dungeon,roster=self.roster,expires=start+300)),'native-admitted')
            for i,k in enumerate(('prepare','test','combine'),1):self.assertEqual(self.act(k,run,start+i,dict(participants=members)),'advanced')
            self.assertEqual(self.act('bind',run,start+4,dict(guardianEntity=uid(base),guardianPokemon=uid(base+1),supportEntity=uid(base+100),supportPokemon=uid(base+101))),'native-bound')
            p=dict(guardianEntity=uid(base),guardianPokemon=uid(base+1),supportEntity=uid(base+100),supportPokemon=uid(base+101),battle=uid(base+2),participants=members,directContributionProofSha='2'*64,leads=[x['lead'] for x in self.roster])
            if finish:
                self.assertEqual(self.act('guardian',run,start+5,p),'advanced')
                self.assertEqual(self.act('return',run,finish,dict(participant=self.actor)),'return-witnessed')
                self.assertEqual(self.act('return',run,finish+1,dict(participant=uid(7)),actor=uid(7),session=uid(8)),'complete')
            else:
                pkt,evidence=self.guardian_packet(run,start+5,p);packet=json.loads(pkt[0])[1];packet['event']=uid(4242)
                self.assertEqual(self.s.ingest(*sign(EVENT_DOMAIN,packet,self.keys['guardian']),'guardian',start+5,guardian_evidence=evidence),'advanced')
        qualify(uid(240),'reedglass',110,520,135)
        qualify(uid(241),'fulgar',150,523,175)
        run=uid(242);qualify(run,'thunderhead',190,526,None)
        local=self.root/'egg-spool';local.mkdir(mode=0o700)
        packet=fixture/f'native33-event-{event}.review';(local/packet.name).write_bytes(packet.read_bytes());(local/packet.name).chmod(0o600)
        self.assertEqual(ingest_exact(self.s,local,event,206),'rejected')
        evidence=local/source.name;evidence.write_bytes(source.read_bytes()+b'x');evidence.chmod(0o600)
        self.assertEqual(ingest_exact(self.s,local,event,206),'rejected')
        evidence.write_bytes(source.read_bytes())
        self.assertEqual(ingest_exact(self.s,local,event,206),'advanced')
        self.assertEqual(ingest_exact(self.s,local,event,207),'repeat')
        self.assertEqual(self.act('return',run,290,dict(participant=self.actor)),'return-witnessed')
        self.assertEqual(self.act('return',run,291,dict(participant=uid(7)),actor=uid(7),session=uid(8)),'complete')
        self.assertEqual(self.s.db.execute('SELECT count(*) FROM native33_egg_evidence').fetchone(),(1,))
        self.assertEqual(self.s.db.execute('SELECT count(*) FROM outbox').fetchone(),(0,))
    def test_signed_presence_departure_original_pair(self):
        self.roster.append(dict(actor=uid(7),session=uid(8),realm='zapdos',level=6,profileProofSha='6'*64,lead=uid(9),root='F036',species='cobblemon:bulbasaur',className='Mage'))
        members=[self.actor,uid(7)]
        run=uid(230);self.assertEqual(self.act('admit',run,110,dict(dungeon='reedglass',roster=self.roster,expires=200)),'native-admitted')
        left=self.pkt('leave',run,111,dict(participant=uid(7),reason='native-disconnect'),actor=uid(7),session=uid(8))
        self.assertEqual(self.s.ingest(left[0],left[1],'return',111),'rejected')
        self.assertEqual(self.s.ingest(*left,111),'native-left')
        self.assertEqual(self.s.ingest(*left,112),'repeat')
        self.assertEqual(self.s.db.execute('SELECT status FROM runs WHERE id=?',(run,)).fetchone(),('abandoned',))
        self.assertEqual(self.act('prepare',run,112,dict(participants=members)),'rejected')
        run=uid(231);self.assertEqual(self.act('admit',run,120,dict(dungeon='reedglass',roster=self.roster,expires=200)),'native-admitted')
        for i,k in enumerate(('prepare','test','combine'),1):
            self.assertEqual(self.act(k,run,120+i,dict(participants=members)),'advanced')
        self.assertEqual(self.act('bind',run,124,dict(guardianEntity=uid(301),guardianPokemon=uid(302),supportEntity=uid(401),supportPokemon=uid(402))),'native-bound')
        self.assertEqual(self.act('guardian',run,125,dict(guardianEntity=uid(301),guardianPokemon=uid(302),supportEntity=uid(401),supportPokemon=uid(402),battle=uid(303),participants=members,directContributionProofSha='2'*64,leads=[x['lead'] for x in self.roster])),'advanced')
        self.assertEqual(self.act('return',run,140,dict(participant=self.actor)),'return-witnessed')
        self.assertEqual(self.act('leave',run,141,dict(participant=self.actor,reason='voluntary-leave')),'native-left')
        self.assertEqual(self.s.db.execute('SELECT present FROM roster WHERE run=? AND player=?',(run,native_id(self.actor))).fetchone(),(0,))
        self.assertEqual(self.act('return',run,142,dict(participant=uid(7)),actor=uid(7),session=uid(8)),'complete')
        self.assertEqual(self.s.milestone(self.actor,'zapdos',142)['regionalMilestoneLevel'],3)
        self.assertEqual(self.s.milestone(uid(7),'zapdos',142)['regionalMilestoneLevel'],3)
        self.s.db.execute('DELETE FROM native33_binding WHERE run=?',(run,));self.s.db.commit()
        self.assertIsNone(self.s.milestone(self.actor,'zapdos',143))
if __name__=='__main__':unittest.main()
