#!/usr/bin/env python3
"""Actual Java off-thread source evidence ↔ independently signed Python durable ledger.
Native token constructors are detached fixtures; no game session, live catch or restart.
The terminal source MUST remain unacknowledged without actual stock; the
separate historical raw HMAC shape fixture seeds a terminal solely to test
complete native save/evidence wire. Actual stock join has its own real DB test.
"""
import argparse,subprocess,time
from pathlib import Path
from hashlib import sha256
from test_mode_capture_saved_absence import Cases,KEYS
from mode_capture_saved_absence import retire_from_spool,Refused
from mode_capture_spawn_ack import signed_failed_removal,signed_capture_retirement
from capture_generation_scope import CAPTURE,OutcomeEnvelope
from mode_v2_worker import ModeV2Worker,read
from cadence import Refused as LedgerRefused
from test_cadence import uid

def run(cp,t,source,evidence,phase,*args):
    worker=ModeV2Worker(t.x,source,b'a'*32,b'd'*32)
    p=subprocess.Popen(['java','-ea','-cp',cp,'origins.nativeproof.ModeCaptureSaveProofTest',str(source),str(evidence),phase,*args],stdout=subprocess.PIPE,stderr=subprocess.STDOUT,text=True)
    seen=set();deadline=time.monotonic()+20
    try:
        while p.poll() is None:
            for f in source.glob('*.receipt'):
                if f.stem in seen:continue
                try:worker.apply(f.stem)
                except (LedgerRefused,Refused,OSError):continue
                seen.add(f.stem)
            if time.monotonic()>deadline:raise AssertionError('native proof worker timed out')
            time.sleep(.02)
        out=p.communicate()[0];assert p.returncode==0,out
        return dict(line.split('=',1) for line in out.splitlines() if '=' in line and line.split('=',1)[0] in ('permit','permitTag','removal','flush','terminal','restart','debit','debitTag'))
    finally:
        if p.poll() is None:p.kill();p.wait()

def main():
    ap=argparse.ArgumentParser();ap.add_argument('classpath');args=ap.parse_args()
    for mode in ('failed','success'):
        t=Cases();t.setUp()
        try:
            t.reserve(t.slot,CAPTURE);b=t.ctx(110,event_tick=110)
            import test_capture_generation_scope as fx
            t.x.bind_spawn(t.slot.slot,1,uid(10),uid(11),110,110,fx.fixture('EXACT_NATIVE_ADD_AND_LOAD',t.s,b))
            source=t.path/'source';source.mkdir(mode=0o700);evidence=t.path/'evidence';evidence.mkdir(mode=0o700)
            actual=run(args.classpath,t,source,evidence,mode)
            assert t.x.snapshot(t.slot.slot)['state']=='BOUND' and not (source/(actual['terminal']+'.ack')).exists()
            receipt=read(source,actual['terminal']);assert receipt.capture_evidence['paidDebitProofSha']==sha256(bytes.fromhex(actual['debit'])).hexdigest()
            from mode_capture_paid_debit import PaidDebitAuthority
            debit=PaidDebitAuthority(evidence,b'k'*32).read(receipt.capture_evidence['paidDebitProofSha'],t.s)
            assert debit is not None and debit.fields['beforeCount']==1 and debit.fields['afterCount']==0
            from hmac import digest
            assert digest(b'k'*32,bytes.fromhex(actual['debit']),'sha256').hex()==actual['debitTag']
            # Historical isolated shape-only direct DB fixture, not an actual
            # source worker authorization. Actual v7 stock join test covers
            # production ingestion and immutable same-file settlement.
            e=receipt.fields;opaque=OutcomeEnvelope(receipt.native)
            success=mode=='success'
            if success:t.x.capture_terminal(t.slot.slot,1,uid(10),uid(11),uid(20),uid(21),uid(22),115,115,e['captureCallbackProofSha'],opaque)
            else:t.x.capture_failed(t.slot.slot,1,uid(10),uid(11),uid(20),uid(21),uid(22),115,115,e['actualFailureProofSha'],e['releasedOriginalIdleProof'],opaque)
            assert t.x.snapshot(t.slot.slot)['state']=='TERMINAL'
            _,proof=t.build(actual['terminal'],success);x=proof.snapshot
            if success:
                permit=t.review.restart_permit(t.x,t.slot.slot,1,x,uid(4),121,130)
                response=run(args.classpath,t,source,evidence,'restart',actual['terminal'],sha256(x.manifest).hexdigest())
                assert (permit.payload.hex(),permit.tag.hex())==(response['permit'],response['permitTag'])
                follow=response['restart']
            else:
                permit=signed_failed_removal(t.x,t.slot.slot,1,116,130,b'd'*32)
                assert (permit.payload.hex(),permit.tag.hex())==(actual['permit'],actual['permitTag'])
                follow=actual['removal']
            due=retire_from_spool(t.x,t.slot.slot,1,t.root,evidence,x.manifest,x.tag,actual['flush'],follow,KEYS[2])
            assert due>121 and t.x.snapshot(t.slot.slot)['state']=='COOLDOWN'
            b=t.x.db.execute('SELECT insert_serial FROM generations').fetchone()[0]
            ack=signed_capture_retirement(t.x,t.slot.slot,1,uid(10),uid(11),b,121,130,b'd'*32)
            import json
            fields=json.loads(ack.payload)[1]
            response=run(args.classpath,t,source,evidence,'retirement',fields['boundSerial'],fields['terminalSerial'],fields['retireSerial'],fields['reason'],str(fields['retiredTick']))
            assert (ack.payload.hex(),ack.tag.hex())==(response['permit'],response['permitTag'])
            print('PASS',mode,'native Java source terminal correctly refused without stock; detached save/arrival evidence wire → Python retained SQLite retirement; exact debit/permit/ACK wire')
        finally:t.tearDown()
if __name__=='__main__':main()
