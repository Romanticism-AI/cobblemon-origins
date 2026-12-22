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
from capture_generation_scope import (CaptureStageScope,CaptureModeAuthority,ModePopulation,ModeOutcomeAuthority,OutcomeEnvelope,NAME,POLICY,CAPTURE,OUTCOME,DOMAIN,REGION,BALL)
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
        sc=CaptureStageScope(UUID(plan.deployment),UUID(plan.world));a=CaptureModeAuthority(fx.F,fx.N,fx.R,fx.K);site=a.slots[binding.seat.slot]
        with tempfile.TemporaryDirectory() as tmp:
            base=Path(tmp);db=base/'db';db.mkdir(mode=0o700);spool=base/'spool';spool.mkdir(mode=0o700);debits=base/'debits';debits.mkdir(mode=0o700)
            debit_path=debits/(native.independentNativeProof+'.receipt');debit_path.write_bytes(debit_raw);debit_path.chmod(0o600)
            verifier=CaptureStockTerminalVerifier(stock,PaidDebitAuthority(debits,b'j'*32));outcomes=ModeOutcomeAuthority(b'o'*32,b'c'*32,b's'*32,capture_stock=verifier)
            ns=dict(slots=sorted(a.slots),candidateRates=POLICY,namespace=NAME)
            pop=ModePopulation(db,sc,fx.F,a,fresh=True,review=fx.fixture('FRESH_NAMESPACE',sc,ns),outcomes=outcomes)
            try:
                actor,session,entity,pokemon,ball=map(UUID,(plan.owner,plan.session,binding.entity,binding.pokemon,plan.nonce));t=native.actualTick
                now=t-20;planned=t-10;day=6000
                e=dict(slot=site.slot,generation=1,entity=entity.hex,pokemon=pokemon.hex,now=now,day=day,planned=planned,species=site.species,realm=site.realm,level=site.level,region=site.region,witness=site.witness,mode=CAPTURE,capture_actor=actor.hex,capture_session=session.hex,ball_reservation=ball.hex)
                gate=dict(schema=REGION,scope=sc.fields(),purpose='SAFE_NATIVE_CAPTURE_PREPARE',slot=site.slot,generation=1,actor=actor.hex,session=session.hex,realm=site.realm,characterLevel=site.level,regionalMilestoneLevel=6,observed=now,expires=t+10,nativeRegionalProofSha='e'*64)
                paid=dict(schema=BALL,scope=sc.fields(),slot=site.slot,generation=1,actor=actor.hex,session=session.hex,reservation=ball.hex,ballItem='cobblemon:poke_ball',paidBallProofSha=binding.seat.paidBallProofSha,unitFingerprint=binding.seat.modeUnitFingerprint,observed=now,expires=t+10)
                pop.reserve_capture(site.slot,entity,pokemon,actor,session,ball,now,day,planned,fx.fixture('SAFE_NATIVE_CAPTURE_PREPARE',sc,e,gate,paid))
                b=pop._context(pop._slot(pop.db,site.slot),planned,event_tick=planned);pop.bind_spawn(site.slot,1,entity,pokemon,planned,planned,fx.fixture('EXACT_NATIVE_ADD_AND_LOAD',sc,b))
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
                debit_path.write_bytes(debit_raw+b' ')
                with self.assertRaises(Refused):worker.apply(serial)
                debit_path.write_bytes(debit_raw)
                self.assertEqual(worker.apply(serial),'DURABLY_COMMITTED');self.assertEqual(worker.apply(serial),'ALREADY_DURABLE')
                j=pop.db.execute('SELECT * FROM capture_terminal_stock').fetchone()
                self.assertEqual(j['terminal_serial'],serial);self.assertEqual(j['projectile'],actual['projectile'])
                self.assertEqual(j['evidence'],canonical(actual));self.assertEqual(j['paid_reservation'],str(ball))
                self.assertEqual(pop.snapshot(site.slot)['state'],'TERMINAL')
            finally:pop.close()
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
if __name__=='__main__':unittest.main()
