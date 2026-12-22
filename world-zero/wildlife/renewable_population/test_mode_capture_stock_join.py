"""Actual v7 stock/shared SQLite join into separate actual V2 wildlife terminal ledger.
The upstream stock journey's native bytes are synthetic signed exact fixtures.
"""
import hmac,json,sys,tempfile,unittest
from dataclasses import replace
from hashlib import sha256
from pathlib import Path
from uuid import UUID
from unittest.mock import patch
from cadence import Refused
from capture_generation_scope import (CaptureStageScope,CaptureModeAuthority,ModePopulation,ModeOutcomeAuthority,OutcomeEnvelope,ModeEnvelope,NAME,POLICY,CAPTURE,OUTCOME,DOMAIN,REGION,BALL)
from mode_capture_stock_join import CaptureStockTerminalVerifier,CALLBACK,IDLE
from mode_capture_paid_debit import PaidDebitAuthority,DOMAIN as DEBIT_DOMAIN,KIND as DEBIT_KIND
from mode_v2_worker import ModeV2Worker,CAPTURED,FAILED
from fifty_scope import canonical,read_policy
import test_capture_generation_scope as fx
E=Path(__file__).resolve().parents[2]/'economy'
if str(E) not in sys.path:sys.path.append(str(E))
original_path=list(sys.path)
try:
    from capture_stock_v2_journal import CaptureSupplyV2,SCHEMA
    import test_capture_stock_v2_journal as stock_test
    from capture_stock_throw_correlation import Seat
except ImportError:
    CaptureSupplyV2=None;SCHEMA=None
finally:sys.path[:]=original_path
def projected_custody(scope,binding,projection,site,t,keys=(fx.N,fx.R,fx.K)):
    sc=CaptureStageScope(UUID(scope.deployment),UUID(scope.world));actor=UUID(scope.owner).hex;session=UUID(scope.session).hex;entity=UUID(binding.entity).hex;mon=UUID(binding.pokemon).hex;ball=UUID(scope.nonce).hex
    now=t-20;planned=t-10;g=1
    p=dict(slot=site.slot,generation=g,entity=entity,pokemon=mon,now=now,day=6000,planned=planned,species=site.species,realm=site.realm,level=site.level,region=site.region,witness=site.witness,mode=CAPTURE,capture_actor=actor,capture_session=session,ball_reservation=ball)
    gate=dict(schema=REGION,scope=sc.fields(),purpose='SAFE_NATIVE_CAPTURE_PREPARE',slot=site.slot,generation=g,actor=actor,session=session,realm=site.realm,characterLevel=site.level,regionalMilestoneLevel=6,observed=now,expires=t+10,nativeRegionalProofSha='e'*64)
    paid=dict(schema=BALL,scope=sc.fields(),slot=site.slot,generation=g,actor=actor,session=session,reservation=ball,ballItem='cobblemon:poke_ball',paidBallProofSha=binding.seat.paidBallProofSha,unitFingerprint=binding.seat.modeUnitFingerprint,observed=now,expires=t+10)
    ps=sha256(canonical([DOMAIN,'SAFE_NATIVE_CAPTURE_PREPARE',sc.fields(),p,sha256(canonical(gate)).hexdigest(),sha256(canonical(paid)).hexdigest()])).hexdigest()
    b={k:v for k,v in p.items() if k not in ('day','planned')};b.update(now=planned,event_tick=planned,family=site.family)
    bs=sha256(canonical([DOMAIN,'EXACT_NATIVE_ADD_AND_LOAD',sc.fields(),b,None,None])).hexdigest()
    from cadence import _digest
    return _digest([sc.fields(),ps,bs,paid['paidBallProofSha']])
@unittest.skipUnless(SCHEMA=='origins/capture-supply-ledger/7/cb094-v2-head-paid-target-throw','exact separate v7 stock fixture optional in historical checkout')
class Cases(unittest.TestCase):
    def exercise(self,stock,plan,binding,native,settled,debit_raw,success=True):
        sc=CaptureStageScope(UUID(plan.deployment),UUID(plan.world));v9=hasattr(stock,'_debit_authority');keys=(b'N'*32,b'R'*32,b'K'*32) if v9 else (fx.N,fx.R,fx.K);a=CaptureModeAuthority(fx.F,*keys);site=a.slots[binding.seat.slot]
        def fixture(kind,s,e,g=None,b=None):
            n,r,k=keys;rg=canonical(g) if g else None;bg=canonical(b) if b else None
            raw=canonical([DOMAIN,kind,s.fields(),e,sha256(rg).hexdigest() if rg else None,sha256(bg).hexdigest() if bg else None])
            return ModeEnvelope(hmac.digest(n,raw,'sha256'),rg,hmac.digest(r,rg,'sha256') if rg else None,bg,hmac.digest(k,bg,'sha256') if bg else None)
        with tempfile.TemporaryDirectory() as tmp:
            base=Path(tmp);db=base/'db';db.mkdir(mode=0o700);spool=base/'spool';spool.mkdir(mode=0o700);debits=base/'debits';debits.mkdir(mode=0o700)
            debit_path=debits/(native.independentNativeProof+'.receipt')
            if not v9:debit_path.write_bytes(debit_raw);debit_path.chmod(0o600)
            verifier=CaptureStockTerminalVerifier(stock,stock._debit_authority if v9 else PaidDebitAuthority(debits,b'j'*32));from mode_capture_saved_absence import ModeCaptureSavedAbsenceAuthority
            from mode_capture_online_saved import ModeCaptureOnlineSavedAuthority
            saved=ModeCaptureSavedAbsenceAuthority(b'F'*32,b'T'*32,b'J'*32,b'M'*32) if v9 else None
            online=ModeCaptureOnlineSavedAuthority(saved,b'X'*32,b'Y'*32) if v9 else None
            outcomes=ModeOutcomeAuthority(b'o'*32,b'c'*32,b's'*32,capture_stock=verifier,capture_saved=saved,capture_online=online)
            ns=dict(slots=sorted(a.slots),candidateRates=POLICY,namespace=NAME)
            pop=ModePopulation(db,sc,fx.F,a,fresh=True,review=fixture('FRESH_NAMESPACE',sc,ns),outcomes=outcomes)
            try:
                actor,session,entity,pokemon,ball=map(UUID,(plan.owner,plan.session,binding.entity,binding.pokemon,plan.nonce));t=native.actualTick
                now=t-20;planned=t-10;day=6000
                e=dict(slot=site.slot,generation=1,entity=entity.hex,pokemon=pokemon.hex,now=now,day=day,planned=planned,species=site.species,realm=site.realm,level=site.level,region=site.region,witness=site.witness,mode=CAPTURE,capture_actor=actor.hex,capture_session=session.hex,ball_reservation=ball.hex)
                gate=dict(schema=REGION,scope=sc.fields(),purpose='SAFE_NATIVE_CAPTURE_PREPARE',slot=site.slot,generation=1,actor=actor.hex,session=session.hex,realm=site.realm,characterLevel=site.level,regionalMilestoneLevel=6,observed=now,expires=t+10,nativeRegionalProofSha='e'*64)
                paid=dict(schema=BALL,scope=sc.fields(),slot=site.slot,generation=1,actor=actor.hex,session=session.hex,reservation=ball.hex,ballItem='cobblemon:poke_ball',paidBallProofSha=binding.seat.paidBallProofSha,unitFingerprint=binding.seat.modeUnitFingerprint,observed=now,expires=t+10)
                pop.reserve_capture(site.slot,entity,pokemon,actor,session,ball,now,day,planned,fixture('SAFE_NATIVE_CAPTURE_PREPARE',sc,e,gate,paid))
                b=pop._context(pop._slot(pop.db,site.slot),planned,event_tick=planned);pop.bind_spawn(site.slot,1,entity,pokemon,planned,planned,fixture('EXACT_NATIVE_ADD_AND_LOAD',sc,b))
                actual=dict(scope=sc.fields(),slot=site.slot,generation=1,actor=actor.hex,session=session.hex,entity=entity.hex,pokemon=pokemon.hex,ballReservation=ball.hex,paidBallProofSha=binding.seat.paidBallProofSha,unitFingerprint=binding.seat.modeUnitFingerprint,ballItem='cobblemon:poke_ball',witness=binding.seat.modeWitness,projectile=UUID(native.projectile).hex,paidDebitProofSha=native.independentNativeProof,throwTick=t,hitTick=t+4,eventTick=t+20,outcome='CAPTURED' if success else 'FAILED_ROLL',location='PARTY' if success else 'WILD_RELEASED')
                kind=CAPTURED if success else FAILED
                def write(ev,fields=None):
                    term=pop._context(pop._slot(pop.db,site.slot),t+20,event_tick=t+20,reason='NATIVE_CAPTURE' if success else 'NATIVE_CAPTURE_FAILED',actor=actor.hex,session=session.hex,paidBallProofSha=actual['paidBallProofSha'])
                    cb=sha256(canonical([CALLBACK,ev])).hexdigest()
                    term['captureCallbackProofSha' if success else 'actualFailureProofSha']=cb
                    if not success:term['releasedOriginalIdleProof']=sha256(canonical([IDLE,ev,'OWNER_ABSENT','PARTY_PC_BACKUP_ABSENT','NATIVE_LOCK_RELEASED'])).hexdigest()
                    if fields:term.update(fields)
                    raw=canonical([OUTCOME,kind,sc.fields(),term]);serial=sha256(raw).hexdigest();tag=hmac.digest(b'c'*32,raw,'sha256')
                    doc=dict(kind=kind,scope=sc.fields(),fields=term,captureEvidence=ev,nativeTag=tag.hex(),regionalPayload=None,regionalTag=None,ballPayload=None,ballTag=None)
                    path=spool/(serial+'.receipt');path.write_bytes(canonical(doc));path.chmod(0o600);return serial,term,tag
                worker=ModeV2Worker(pop,spool,b'a'*32,b'd'*32)
                serial,term,tag=write(actual)
                # configured native terminal cannot bypass stock by calling DB direct with bare outcome HMAC
                self.assertIsNone(outcomes.review(kind,sc,term,OutcomeEnvelope(tag)))
                if not settled:
                    with self.assertRaises(Refused):worker.apply(serial)
                    self.assertEqual(pop.snapshot(site.slot)['state'],'BOUND');self.assertFalse((spool/(serial+'.ack')).exists());return
                for tampered in (dict(actual,projectile=UUID(int=9999).hex),dict(actual,paidDebitProofSha='f'*64),dict(actual,throwTick=t+1),dict(actual,ballReservation=UUID(int=9998).hex)):
                    bad,_,_=write(tampered)
                    with self.assertRaises(Refused):worker.apply(bad)
                if v9:
                    old=stock.db.execute('SELECT tag FROM signed_stock_debit WHERE nonce=?',(plan.nonce,)).fetchone()[0]
                    stock.db.execute('UPDATE signed_stock_debit SET tag=? WHERE nonce=?',(b'x'*32,plan.nonce))
                    with self.assertRaises(Refused):worker.apply(serial)
                    stock.db.execute('UPDATE signed_stock_debit SET tag=? WHERE nonce=?',(old,plan.nonce))
                else:
                    debit_path.write_bytes(debit_raw+b' ')
                    with self.assertRaises(Refused):worker.apply(serial)
                    debit_path.write_bytes(debit_raw)
                self.assertEqual(worker.apply(serial),'DURABLY_COMMITTED');self.assertEqual(worker.apply(serial),'ALREADY_DURABLE')
                j=pop.db.execute('SELECT * FROM capture_terminal_stock').fetchone()
                self.assertEqual(j['terminal_serial'],serial);self.assertEqual(j['projectile'],actual['projectile'])
                self.assertEqual(j['evidence'],canonical(actual));self.assertEqual(j['paid_reservation'],str(ball))
                self.assertEqual(pop.snapshot(site.slot)['state'],'TERMINAL')
                if v9:self.online_retire(pop,base,online,site,actor,session,entity,pokemon,ball,t+20,serial,success)
            finally:pop.close()
    def online_retire(self,pop,base,online,site,actor,session,entity,pokemon,ball,tick,serial,success):
        import gzip
        from cadence import _digest
        from mode_capture_saved_absence import DOMAIN as FLUSH_DOMAIN,REMOVAL
        from mode_capture_online_saved import STAGE,STORE,drain_online_captures
        from test_saved_absence import root,compound,integer,long,region,ordinary
        from test_capture_save_artifact import member,party,pc,field as nfield,num
        world=base/'world';world.mkdir(mode=0o700);(world/'entities').mkdir();spool=base/'save-evidence';spool.mkdir(mode=0o700)
        st=tick+5;sc=pop.scope_fields;lvl=gzip.compress(root(compound('Data',integer('DataVersion',3955)+long('Time',st))));(world/'level.dat').write_bytes(lvl)
        (world/'entities/r.0.0.mca').write_bytes(region([ordinary(UUID(int=9999))]))
        mon=member(specimen=pokemon,species=site.species,trainer=actor).replace(nfield('Level',3,num(2)),nfield('Level',3,num(site.level)))
        pins={}
        for typ,data in [('playerpartystore',party(nfield('Slot0',10,mon)) if success else party()),('pcstore',pc())]:
            name=str(actor);p0=world/'pokemon'/typ/name[:2]/(name+'.dat');p0.parent.mkdir(parents=True,exist_ok=True);p0.write_bytes(data);pins[typ]=sha256(data).hexdigest()
        fields=dict(slot=site.slot,generation=1,entity=entity.hex,pokemon=pokemon.hex,terminal_serial=serial,terminal_tick=tick,reason='NATIVE_CAPTURE' if success else 'NATIVE_CAPTURE_FAILED',saved_tick=st,boot=UUID(int=7777).hex,capture_actor=actor.hex,capture_session=session.hex,ball_reservation=ball.hex)
        ctx=_digest(['NATIVE_SAVE_FLUSH',sc,fields]);fs=sha256((FLUSH_DOMAIN+'\x00'+ctx).encode()).hexdigest();body='\t'.join((FLUSH_DOMAIN,fs,ctx,str(st))).encode();fl=body+b'\t'+hmac.digest(online.stopped.keys[0],body,'sha256').hex().encode()+b'\n'
        def put(kind,fields,tag,serial):
            p=spool/(serial+'.receipt');p.write_bytes(canonical(dict(kind=kind,scope=sc,fields=fields,nativeTag=tag.hex(),regionalPayload=None,regionalTag=None,ballPayload=None,ballTag=None)));p.chmod(0o600)
        put('NATIVE_CAPTURE_SAVE_FLUSH',fields,fl,fs)
        common=dict(scope=sc,slot=site.slot,generation=1,entity=entity.hex,pokemon=pokemon.hex,actor=actor.hex,terminalSerial=serial,session=session.hex);follow=[]
        if success:
            for store,typ in [('PARTY','playerpartystore'),('PC','pcstore')]:
                f=dict(common,schema=STORE,terminalTick=tick,queuedTick=tick,location='PARTY',store=store,presence='PRESENT' if store=='PARTY' else 'ABSENT',serializedPrimarySha=pins[typ]);raw=canonical(f);rs=sha256(raw).hexdigest();put('NATIVE_CAPTURE_ONLINE_STORE_SAVE',f,hmac.digest(online.independent_keys[1],raw,'sha256'),rs);follow.append(rs)
        else:
            f=dict(common,schema=REMOVAL,observedTick=tick+1,removed='ORIGINAL_DISCARDED',noOwnedReadbackSha='a'*64);raw=canonical(f);rs=sha256(raw).hexdigest();put('EXACT_RELEASED_ORIGINAL_REMOVAL',f,hmac.digest(online.stopped.keys[3],raw,'sha256'),rs);follow.append(rs)
        stat=world.stat();stage=canonical([STAGE,dict(scope={k:v for k,v in sc.items() if k!='modeSchema'},rootPathSha=sha256(str(world).encode()).hexdigest(),rootDevice=str(stat.st_dev),rootInode=str(stat.st_ino),orderedEnabled=['vanilla'],issuedTick=st-1,expiresTick=st+5)])
        export=base/'online';export.mkdir(mode=0o700);sk=b'Z'*32;stg=hmac.digest(sk,stage,'sha256')
        pop.db.execute('UPDATE clock SET tick=? WHERE id=1',(st+1,))
        result=drain_online_captures(pop,world,export,spool,stage,stg,sk,st,b's'*32);self.assertEqual(len(result['applied']),1,result);self.assertGreater(result['applied'][0][1],st+1);audit=Path(result['applied'][0][2]);self.assertFalse((audit/'world').exists());self.assertTrue(world.exists());self.assertEqual(sha256((audit/'manifest.json').read_bytes()+(audit/'manifest.hmac').read_bytes()).hexdigest(),result['applied'][0][3]);self.assertEqual(hmac.digest(b's'*32,(audit/'retirement.json').read_bytes(),'sha256'),(audit/'retirement.hmac').read_bytes());self.assertTrue(all((spool/(n+'.receipt')).is_file() for n in [fs]+follow))
        self.assertEqual(drain_online_captures(pop,world,export,spool,stage,stg,sk,st,b's'*32)['applied'],())
        self.assertEqual(pop.snapshot(site.slot)['state'],'COOLDOWN')
        from mode_capture_spawn_ack import signed_capture_retirement
        bs=pop.db.execute('SELECT insert_serial FROM generations').fetchone()[0];ack=signed_capture_retirement(pop,site.slot,1,entity,pokemon,bs,st+1,st+10,b'd'*32)
        self.assertEqual(json.loads(ack.payload)[1]['reason'],fields['reason'])

    def test_actual_stock_shared_settlement_is_mandatory(self):
        orig=CaptureSupplyV2.durable_paid_throw;orig_bind=CaptureSupplyV2.bind_paid_throw_target;seen=[];inside=False;prepared={};debits={}
        def hook(stock,plan):
            nonlocal inside
            if inside:return orig(stock,plan)
            inside=True
            try:
                order=stock._order(plan.nonce,throw=True);native=order[-1];binding=stock._bound_target(order[2],plan)[1]
                try:result=orig(stock,plan)
                except ValueError:
                    self.exercise(stock,plan,binding,native,False,debits[native.independentNativeProof]);seen.append('pending');raise
                self.exercise(stock,plan,binding,native,True,debits[native.independentNativeProof],True);self.exercise(stock,plan,binding,native,True,debits[native.independentNativeProof],False);seen.append('settled');return result
            finally:inside=False
        def seat(slot,generation,scope,fingerprint,paid,witness):
            sites,_=read_policy(fx.F)
            return Seat(slot,1,scope,fingerprint,paid,sites[slot].witness)
        def bind(stock,host,event,scope,binding):
            from capture_ball_throw_journal import unpack as unpack_throw
            projection=unpack_throw(stock.db.execute('SELECT payload FROM throws WHERE nonce=?',(event,)).fetchone()[0])
            site=read_policy(fx.F)[0][binding.seat.slot]
            if event not in prepared:
                # Actual stock reservation and retained EMPTY slot authorize
                # only a read-only independently signed native preview first.
                from mode_capture_paid_preview import signed_stock_preview,signed_paid_reservation,PREVIEW,SOURCE
                sc=CaptureStageScope(UUID(scope.deployment),UUID(scope.world));ma=CaptureModeAuthority(fx.F,fx.N,fx.R,fx.K)
                with tempfile.TemporaryDirectory() as temp:
                    base=Path(temp);db=base/'db';db.mkdir(mode=0o700);source=base/'source';source.mkdir(mode=0o700)
                    ns=dict(slots=sorted(ma.slots),candidateRates=POLICY,namespace=NAME)
                    pop=ModePopulation(db,sc,fx.F,ma,fresh=True,review=fx.fixture('FRESH_NAMESPACE',sc,ns))
                    try:
                        now=scope.observed;permit=signed_stock_preview(pop,stock,scope,binding.seat.slot,1,now,now+20,6000,b'd'*32,fx.K)
                        f=json.loads(permit.payload)[1];native=dict(f,modeUnitFingerprint=binding.seat.modeUnitFingerprint,previewTick=now,previewPermitSha=sha256(permit.payload).hexdigest())
                        raw=canonical([PREVIEW,native]);proof=sha256(raw).hexdigest();tag=hmac.digest(b'P'*32,raw,'sha256')
                        path=source/(proof+'.receipt')
                        data=canonical(dict(kind=SOURCE,scope=sc.fields(),fields=native,nativeTag=tag.hex(),regionalPayload=None,regionalTag=None,ballPayload=None,ballTag=None));path.write_bytes(data);path.chmod(0o600)
                        path.write_bytes(data+b' ')
                        with self.assertRaises(Refused):signed_paid_reservation(pop,stock,scope,permit,source,proof,now,now+40,6000,b'd'*32,fx.K,b'P'*32)
                        path.write_bytes(data)
                        paid=signed_paid_reservation(pop,stock,scope,permit,source,proof,now,now+40,6000,b'd'*32,fx.K,b'P'*32)
                        approved=json.loads(paid.payload);self.assertEqual(approved['unitFingerprint'],binding.seat.modeUnitFingerprint)
                        self.assertEqual(stock.shared.outstanding(scope.owner)[1],'reserved')
                        binding=replace(binding,seat=replace(binding.seat,paidBallProofSha=approved['paidBallProofSha']))
                    finally:pop.close()
                binding=replace(binding,seat=replace(binding.seat,modeWitness=projected_custody(scope,binding,projection,site,projection.request.tick+1)))
                host.projected=binding
            from mode_v2_native_control import signed_stock_selection
            paid=dict(schema=BALL,scope=CaptureStageScope(UUID(scope.deployment),UUID(scope.world)).fields(),slot=binding.seat.slot,generation=binding.seat.generation,actor=UUID(scope.owner).hex,session=UUID(scope.session).hex,reservation=UUID(scope.nonce).hex,ballItem='cobblemon:poke_ball',paidBallProofSha=binding.seat.paidBallProofSha,unitFingerprint=binding.seat.modeUnitFingerprint,observed=scope.observed,expires=scope.observed+40)
            raw=canonical(paid);tag=hmac.digest(b'K'*32,raw,'sha256')
            permit=signed_stock_selection(stock,scope,raw,tag,scope.observed,scope.observed+20,b'K'*32)
            self.assertEqual(json.loads(permit.payload)[3],'RESERVED')
            self.assertEqual(permit.tag,hmac.digest(b'K'*32,permit.payload,'sha256'))
            result=orig_bind(stock,host,event,scope,binding)
            from capture_ball_throw_journal import unpack as unpack_throw
            projection=unpack_throw(stock.db.execute('SELECT payload FROM throws WHERE nonce=?',(event,)).fetchone()[0])
            prepared[event]=(scope,binding,projection);return result
        from capture_ball_throw_journal import ThrowStarted
        def actual_start(event,projectile,entity,pokemon,tick,_old):
            scope,binding,p=prepared[event];sc=CaptureStageScope(UUID(scope.deployment),UUID(scope.world))
            selected=p.request.slot;before=p.before.cells[selected].count;after=p.after.cells[selected]
            f=dict(scope=sc.fields(),slot=binding.seat.slot,generation=binding.seat.generation,actor=UUID(scope.owner).hex,session=UUID(scope.session).hex,entity=UUID(entity).hex,pokemon=UUID(pokemon).hex,
              ballReservation=UUID(event).hex,paidBallProofSha=binding.seat.paidBallProofSha,unitFingerprint=binding.seat.modeUnitFingerprint,ballItem='cobblemon:poke_ball',witness=binding.seat.modeWitness,
              projectile=UUID(projectile).hex,throwTick=tick,selected=selected,beforeCount=before,afterCount=0 if after is None else after.count)
            raw=canonical([DEBIT_DOMAIN,f]);proof=sha256(raw).hexdigest();tag=hmac.digest(b'j'*32,raw,'sha256')
            debits[proof]=canonical(dict(kind=DEBIT_KIND,scope=sc.fields(),fields=f,nativeTag=tag.hex(),regionalPayload=None,regionalTag=None,ballPayload=None,ballTag=None))
            return ThrowStarted(event,projectile,entity,pokemon,tick,proof)
        with patch.object(stock_test,'Seat',seat),patch.object(stock_test,'ThrowStarted',actual_start),patch.object(CaptureSupplyV2,'bind_paid_throw_target',bind),patch.object(CaptureSupplyV2,'durable_paid_throw',hook):
            stock_test.V2Test('test_complete_earned_stock_pair_continuation_and_throw').test_complete_earned_stock_pair_continuation_and_throw()
        self.assertIn('pending',seen);self.assertIn('settled',seen)
    def test_actual_v9_native_debit_durable_after_detached_source_removed(self):
        try:
            import test_capture_stock_signed_debit as signed_test
            from capture_stock_signed_debit import CaptureSupplySignedDebit
        except ImportError:self.skipTest('v9 actual stock fixture unavailable')
        outer=self;seen=[];orig=CaptureSupplySignedDebit.bind_paid_throw_target;prepared=set()
        class Fixture(signed_test.SignedDebitTest):
            def after_first_throw(self,f,j,host,scope,rev,tag,settle_tag):
                proof=host.throw.independentNativeProof;(j._debit_authority.root/(proof+'.receipt')).unlink()
                actual=j.durable_paid_throw(scope)
                outer.exercise(j,scope,actual.binding,actual.actual,True,None,True)
                outer.exercise(j,scope,actual.binding,actual.actual,True,None,False);seen.append(True)
            def after_final(self,*args):pass
        def seat(slot,generation,scope,fingerprint,paid,witness):
            sites,_=read_policy(fx.F);return Seat(slot,1,scope,fingerprint,paid,sites[slot].witness)
        def bind(j,host,event,scope,binding):
            if event not in prepared:
                from capture_ball_throw_journal import unpack
                p=unpack(j.db.execute('SELECT payload FROM throws WHERE nonce=?',(event,)).fetchone()[0]);site=read_policy(fx.F)[0][binding.seat.slot]
                binding=replace(binding,seat=replace(binding.seat,modeWitness=projected_custody(scope,binding,p,site,p.request.tick+1,(b'N'*32,b'R'*32,b'K'*32))));host.projected=binding;prepared.add(event)
            return orig(j,host,event,scope,binding)
        with patch.object(stock_test,'Seat',seat),patch.object(CaptureSupplySignedDebit,'bind_paid_throw_target',bind):Fixture('test_complete_earned_stock_pair_continuation_and_throw').test_complete_earned_stock_pair_continuation_and_throw()
        self.assertTrue(seen)
if __name__=='__main__':unittest.main()
