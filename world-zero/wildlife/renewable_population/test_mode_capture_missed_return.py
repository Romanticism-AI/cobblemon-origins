"""Actual v9 paid debit + v8 shared returned stock settlement -> distinct V2
wildlife missed terminal and saved absence. All native artifact bytes fixtures."""
import gzip,hmac,json,tempfile,sys,unittest,os,subprocess
from pathlib import Path
from uuid import UUID
from hashlib import sha256
from unittest.mock import patch
from dataclasses import replace
from test_mode_capture_stock_join import projected_custody
from cadence import Refused,_digest
from capture_generation_scope import CaptureStageScope,CaptureModeAuthority,ModePopulation,ModeOutcomeAuthority,ModeEnvelope,NAME,POLICY,CAPTURE,DOMAIN,REGION,BALL
from mode_capture_stock_join import CaptureStockTerminalVerifier
from mode_capture_missed_return import *
from mode_capture_saved_absence import ModeCaptureSavedAbsenceAuthority,MANIFEST,DOMAIN as FLUSH_DOMAIN,canonical as snapshot_json,retire_from_spool
from fifty_scope import canonical,read_policy
from test_saved_absence import root,compound,integer,long,region,ordinary,pokemon
from test_capture_save_artifact import party,pc
import test_capture_generation_scope as fx
E=Path(__file__).resolve().parents[2]/'economy'
if str(E) not in sys.path:sys.path.append(str(E))
original_path=list(sys.path)
try:
    from capture_stock_signed_debit import CaptureSupplySignedDebit,SCHEMA
    from capture_stock_throw_correlation import Seat
    import test_capture_stock_signed_debit as signed_test
    import test_capture_stock_v2_journal as stock_test
except ImportError:SCHEMA=None
finally:sys.path[:]=original_path
N,R,K=b'N'*32,b'R'*32,b'K'*32;OUT=(b'o'*32,b'c'*32,b's'*32);SAVED=(b'F'*32,b'T'*32,b'J'*32,b'M'*32)
def sign(sc,kind,e,g=None,b=None):
    rg=canonical(g) if g else None;bg=canonical(b) if b else None
    raw=canonical([DOMAIN,kind,sc.fields(),e,sha256(rg).hexdigest() if rg else None,sha256(bg).hexdigest() if bg else None])
    return ModeEnvelope(hmac.digest(N,raw,'sha256'),rg,hmac.digest(R,rg,'sha256') if rg else None,bg,hmac.digest(K,bg,'sha256') if bg else None)
@unittest.skipUnless(SCHEMA=='origins/capture-supply-ledger/9/cb094-v2-paid-native-debit','exact v9 native stock fixture optional')
class Cases(unittest.TestCase):
    def exercise(self,stock,prior,raw,tag,online=False):
        sc=CaptureStageScope(UUID(prior.deployment),UUID(prior.world));authority=CaptureModeAuthority(fx.F,N,R,K);f=json.loads(raw)[1];site=authority.slots[f['slot']]
        v=CaptureStockTerminalVerifier(stock,stock._debit_authority);saved=ModeCaptureSavedAbsenceAuthority(*SAVED)
        from mode_capture_online_saved import ModeCaptureOnlineSavedAuthority
        online_authority=ModeCaptureOnlineSavedAuthority(saved,b'X'*32,b'Y'*32) if online else None
        oo=ModeOutcomeAuthority(*OUT,capture_stock=v,capture_saved=saved,capture_online=online_authority)
        with tempfile.TemporaryDirectory() as temp:
            base=Path(temp);db=base/'db';db.mkdir(mode=0o700);spool=base/'spool';spool.mkdir(mode=0o700);world=base/'world';world.mkdir(mode=0o700);(world/'entities').mkdir()
            ns=dict(slots=sorted(authority.slots),candidateRates=POLICY,namespace=NAME)
            pop=ModePopulation(db,sc,fx.F,authority,fresh=True,review=sign(sc,'FRESH_NAMESPACE',ns),outcomes=oo)
            try:
                actor,session,entity,mon,ball=map(lambda x:UUID(hex=x),(f['actor'],f['session'],f['entity'],f['pokemon'],f['ballReservation']))
                now=f['throwTick']-20;planned=f['throwTick']-10
                p=dict(slot=site.slot,generation=1,entity=entity.hex,pokemon=mon.hex,now=now,day=6000,planned=planned,species=site.species,realm=site.realm,level=site.level,region=site.region,witness=site.witness,mode=CAPTURE,capture_actor=actor.hex,capture_session=session.hex,ball_reservation=ball.hex)
                g=dict(schema=REGION,scope=sc.fields(),purpose='SAFE_NATIVE_CAPTURE_PREPARE',slot=site.slot,generation=1,actor=actor.hex,session=session.hex,realm=site.realm,characterLevel=site.level,regionalMilestoneLevel=6,observed=now,expires=now+30,nativeRegionalProofSha='e'*64)
                paid=dict(schema=BALL,scope=sc.fields(),slot=site.slot,generation=1,actor=actor.hex,session=session.hex,reservation=ball.hex,ballItem='cobblemon:poke_ball',paidBallProofSha=f['paidBallProofSha'],unitFingerprint=f['unitFingerprint'],observed=now,expires=now+30)
                pop.reserve_capture(site.slot,entity,mon,actor,session,ball,now,6000,planned,sign(sc,'SAFE_NATIVE_CAPTURE_PREPARE',p,g,paid))
                b=pop._context(pop._slot(pop.db,site.slot),planned,event_tick=planned);pop.bind_spawn(site.slot,1,entity,mon,planned,planned,sign(sc,'EXACT_NATIVE_ADD_AND_LOAD',b))
                serial=sha256(raw).hexdigest()
                def put(kind,fields,tag,serial):
                    path=spool/(serial+'.receipt');path.write_bytes(canonical(dict(kind=kind,scope=sc.fields(),fields=fields,nativeTag=tag.hex(),regionalPayload=None,regionalTag=None,ballPayload=None,ballTag=None)));path.chmod(0o600);return path
                path=put(SOURCE,f,tag,serial);good=path.read_bytes();path.write_bytes(good+b' ')
                with self.assertRaises(Refused):settle_from_spool(pop,spool,serial)
                path.write_bytes(good);terminal=settle_from_spool(pop,spool,serial)
                self.assertEqual(pop.snapshot(site.slot)['state'],'TERMINAL')
                self.assertEqual(pop.db.execute('SELECT terminal_kind FROM generations').fetchone()[0],REASON)
                with self.assertRaises(Refused):settle_from_spool(pop,spool,serial)
                tick=f['pickupTick'];st=tick+6;permit=signed_missed_removal(pop,site.slot,1,tick+1,tick+10,b'd'*32)
                self.assertEqual(json.loads(permit.payload)[1]['missProofSha'],serial)
                self.assertEqual(permit.tag,hmac.digest(b'd'*32,permit.payload,'sha256'))
                with self.assertRaises(Refused):
                    from mode_capture_spawn_ack import signed_failed_removal
                    signed_failed_removal(pop,site.slot,1,tick+1,tick+10,b'd'*32)
                lvl=gzip.compress(root(compound('Data',integer('DataVersion',3955)+long('Time',st))));(world/'level.dat').write_bytes(lvl)
                ep=world/'entities/r.0.0.mca';ep.write_bytes(region([ordinary(UUID(int=9999))]))
                pins={}
                for typ,data in [('playerpartystore',party()),('pcstore',pc())]:
                    name=str(actor);p0=world/'pokemon'/typ/name[:2]/(name+'.dat');p0.parent.mkdir(parents=True,exist_ok=True);p0.write_bytes(data);pins[p0.relative_to(world).as_posix()]=sha256(data).hexdigest()
                fields=dict(slot=site.slot,generation=1,entity=entity.hex,pokemon=mon.hex,terminal_serial=terminal,terminal_tick=tick,reason=REASON,saved_tick=st,boot=UUID(int=7777).hex,capture_actor=actor.hex,capture_session=session.hex,ball_reservation=ball.hex)
                ctx=_digest(['NATIVE_SAVE_FLUSH',sc.fields(),fields]);fs=sha256((FLUSH_DOMAIN+'\x00'+ctx).encode()).hexdigest();body='\t'.join((FLUSH_DOMAIN,fs,ctx,str(st))).encode();fl=body+b'\t'+hmac.digest(SAVED[0],body,'sha256').hex().encode()+b'\n'
                put('NATIVE_CAPTURE_SAVE_FLUSH',fields,fl,fs)
                manifest=snapshot_json(dict(schema=MANIFEST,scope=sc.fields(),flush=fs,fields=fields,levelSha256=sha256(lvl).hexdigest(),entityRegions={'entities/r.0.0.mca':sha256(ep.read_bytes()).hexdigest()},storagePrimaries=pins));mt=hmac.digest(SAVED[1],manifest,'sha256')
                follow=dict(schema=REMOVAL,scope=sc.fields(),slot=site.slot,generation=1,entity=entity.hex,pokemon=mon.hex,actor=actor.hex,terminalSerial=terminal,session=session.hex,observedTick=tick+1,removed='ORIGINAL_DISCARDED',noOwnedReadbackSha='a'*64)
                rr=canonical(follow);rs=sha256(rr).hexdigest();rt=hmac.digest(SAVED[3],rr,'sha256')
                native_cp=os.getenv('ORIGINS_MISSED_NATIVE_CP')
                if native_cp:
                    # Actual Java detached opaque native missed token/permit
                    # signed wire and worker publications, against real v9 row.
                    fixture=base/'missed-wire.json';fixture.write_bytes(canonical(dict(evidence=f,missProof=serial,missTag=tag.hex(),permitPayload=permit.payload.hex(),permitTag=permit.tag.hex())))
                    source=base/'native-source';source.mkdir(mode=0o700)
                    result=subprocess.check_output(['java','-ea','-cp',native_cp,'origins.nativeproof.ModeCaptureMissedNativeWireTest',str(fixture),str(source),str(spool)],text=True,timeout=20)
                    out=dict(line.split('=',1) for line in result.splitlines() if line.startswith(('removal=','flush=')))
                    self.assertEqual(out['flush'],fs);rs=out['removal']
                    self.assertTrue((spool/(rs+'.receipt')).is_file())
                else:put('EXACT_MISSED_ORIGINAL_REMOVAL',follow,rt,rs)
                if online:
                    from mode_capture_online_saved import export_live,retire_online_from_spool,STAGE
                    stat=world.stat();stage=canonical([STAGE,dict(scope={k:v for k,v in sc.fields().items() if k!='modeSchema'},rootPathSha=sha256(str(world).encode()).hexdigest(),rootDevice=str(stat.st_dev),rootInode=str(stat.st_ino),orderedEnabled=['vanilla'],issuedTick=st-1,expiresTick=st+5)])
                    export=base/'online';sk=b'Z'*32;manifest,mt=export_live(online_authority,sc,world,export,spool,fs,stage,hmac.digest(sk,stage,'sha256'),sk,st)
                    self.assertGreater(retire_online_from_spool(pop,site.slot,1,export,spool,manifest,mt,fs,(rs,),OUT[2]),st)
                else:self.assertGreater(retire_from_spool(pop,site.slot,1,world,spool,manifest,mt,fs,rs,OUT[2]),st)
                self.assertEqual(pop.snapshot(site.slot)['state'],'COOLDOWN')
                from mode_capture_spawn_ack import signed_capture_retirement
                bs=pop.db.execute('SELECT insert_serial FROM generations').fetchone()[0]
                rr=signed_capture_retirement(pop,site.slot,1,entity,mon,bs,st,st+10,b'd'*32)
                self.assertEqual(json.loads(rr.payload)[1]['reason'],REASON)
            finally:pop.close()
    def test_actual_v9_return_settlement_and_distinct_missed_retirement(self):
        outer=self;seen=[]
        class Fixture(signed_test.SignedDebitTest):
            # native mode seat generation and geometry witness must match actual wildlife ledger
            def after_first_throw(self,f,j,host,prior,rev,tag,settle_tag):
                actual_settle=f.settle
                def gated(s,seal):
                    row=j.db.execute('SELECT proof FROM missed_returns WHERE prior_throw=?',(prior.nonce,)).fetchone()
                    if row is not None:
                        d=json.loads(row[0]);sc=CaptureStageScope(UUID(prior.deployment),UUID(prior.world))
                        v=CaptureStockTerminalVerifier(j,j._debit_authority)
                        outer.assertIsNone(review(v,sc,MissOutcome(json.loads(bytes.fromhex(d['miss']))[1],bytes.fromhex(d['missTag']))))
                    return actual_settle(s,seal)
                with patch.object(f,'settle',gated):
                    super().after_first_throw(f,j,host,prior,rev,tag,settle_tag)
                row=j.db.execute('SELECT proof FROM missed_returns WHERE prior_throw=?',(prior.nonce,)).fetchone();d=json.loads(row[0])
                outer.exercise(j,prior,bytes.fromhex(d['miss']),bytes.fromhex(d['missTag']));outer.exercise(j,prior,bytes.fromhex(d['miss']),bytes.fromhex(d['missTag']),online=True);seen.append(True)
        def seat(slot,generation,scope,fingerprint,paid,witness):
            sites,_=read_policy(fx.F);return Seat(slot,1,scope,fingerprint,paid,sites[slot].witness)
        orig=CaptureSupplySignedDebit.bind_paid_throw_target;seen_binding=set()
        def bind(j,host,event,scope,binding):
            if event not in seen_binding:
                from capture_ball_throw_journal import unpack
                p=unpack(j.db.execute('SELECT payload FROM throws WHERE nonce=?',(event,)).fetchone()[0]);site=read_policy(fx.F)[0][binding.seat.slot]
                binding=replace(binding,seat=replace(binding.seat,modeWitness=projected_custody(scope,binding,p,site,p.request.tick+1,(N,R,K))));host.projected=binding;seen_binding.add(event)
            return orig(j,host,event,scope,binding)
        with patch.object(stock_test,'Seat',seat),patch.object(CaptureSupplySignedDebit,'bind_paid_throw_target',bind):
            Fixture('test_complete_earned_stock_pair_continuation_and_throw').test_complete_earned_stock_pair_continuation_and_throw()
        self.assertTrue(seen)
if __name__=='__main__':unittest.main()
