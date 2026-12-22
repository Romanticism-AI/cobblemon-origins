"""Explicit unified V2 immutable signed native receipt ingress and exact durable ACK.

Both population roles use the same retained ledger. No game call, item/XP
grant, refund, mode migration, synthetic readiness or default signer.
"""
from dataclasses import dataclass
from hashlib import sha256
from pathlib import Path
from uuid import UUID
import hmac,json,os,re,stat
from cadence import Refused,require,_digest
from capture_generation_scope import (ModePopulation,ModeEnvelope,OutcomeEnvelope,ORDINARY,CAPTURE)
from fifty_scope import canonical
from fifty_spawn_worker import root_safe,publish_ack
from receipt_spool import finger
from mode_ordinary_spawn_ack import signed_ack as ordinary_ack
from mode_capture_spawn_ack import signed_ack as capture_ack
from mode_capture_stock_join import CaptureStockOutcome

P='SAFE_NATIVE_SPAWN_PREPARE';CP='SAFE_NATIVE_CAPTURE_PREPARE';B='EXACT_NATIVE_ADD_AND_LOAD'
CLAIM='FIRST_NATIVE_ENGAGEMENT';START='ACTUAL_NATIVE_BATTLE_ACCEPTED';TERM='EXACT_NATIVE_TERMINAL'
IDLE='NATIVE_ORIGINAL_STILL_ALIVE_IDLE';CAPTURED='EXACT_NATIVE_CAPTURE_TERMINAL';FAILED='EXACT_NATIVE_CAPTURE_FAILED'
ACK='ORIGINS-STAGE33-MODE-V2-WORKER-ACK-V1'
PHASE={P:'PENDING',CP:'PENDING',B:'BOUND',CLAIM:'RESERVED',START:'BATTLE',TERM:'TERMINAL',
       IDLE:'BOUND_IDLE',CAPTURED:'TERMINAL',FAILED:'TERMINAL'}
OUTCOMES=frozenset((TERM,CAPTURED,FAILED))
PREP=frozenset((P,CP))
MAX=8192
@dataclass(frozen=True)
class NativeEnvelope:
    kind:str;scope:dict;fields:dict;native:bytes;regional:bytes|None;regional_tag:bytes|None;ball:bytes|None;ball_tag:bytes|None;capture_evidence:dict|None
    def opaque(self):
        return CaptureStockOutcome(OutcomeEnvelope(self.native),self.capture_evidence) if self.kind in (CAPTURED,FAILED) else OutcomeEnvelope(self.native) if self.kind in OUTCOMES else ModeEnvelope(self.native,self.regional,self.regional_tag,self.ball,self.ball_tag)

def read(root,serial):
    parent=root_safe(root);require(type(serial) is str and bool(re.fullmatch(r'[a-f0-9]{64}',serial)),'invalid native V2 serial')
    d=os.open(root,os.O_RDONLY|os.O_DIRECTORY|os.O_NOFOLLOW)
    try:
        name=serial+'.receipt';f=os.open(name,os.O_RDONLY|os.O_NONBLOCK|os.O_NOFOLLOW,dir_fd=d)
        try:
            before=os.fstat(f)
            require(stat.S_ISREG(before.st_mode) and before.st_uid==os.geteuid() and stat.S_IMODE(before.st_mode)==0o600
                    and before.st_nlink==1 and 0<before.st_size<=MAX,'unsafe V2 immutable source receipt')
            raw=os.read(f,MAX+1)
            require(len(raw)==before.st_size and finger(before)==finger(os.fstat(f))==finger(os.stat(name,dir_fd=d,follow_symlinks=False)),'native V2 receipt changed')
        finally:os.close(f)
        require((parent.st_dev,parent.st_ino)==(os.fstat(d).st_dev,os.fstat(d).st_ino)==(root.stat().st_dev,root.stat().st_ino),'mode V2 spool directory replaced')
    finally:os.close(d)
    try:
        r=json.loads(raw)
        capture=r.get('kind') in (CAPTURED,FAILED)
        expected={'kind','scope','fields','nativeTag','regionalPayload','regionalTag','ballPayload','ballTag'}|({'captureEvidence'} if capture else set())
        require(canonical(r)==raw and set(r)==expected and (not capture or type(r['captureEvidence']) is dict)
                and r['kind'] in PHASE and type(r['scope']) is dict and type(r['fields']) is dict,'wrong exact mode-V2 envelope')
        def decode(name):
            v=r[name]
            if v is None:return None
            require(type(v) is str and len(v)%2==0 and bool(re.fullmatch(r'[a-f0-9]+',v)),'noncanonical exact source bytes')
            return bytes.fromhex(v)
        n,reg,rt,ball,bt=(decode(k) for k in ('nativeTag','regionalPayload','regionalTag','ballPayload','ballTag'))
        require(type(n) is bytes and len(n)==32 and ((reg is None)==(rt is None)) and ((ball is None)==(bt is None))
                and (rt is None or len(rt)==32) and (bt is None or len(bt)==32),'incomplete native V2 seals')
        if r['kind'] in OUTCOMES:require(reg is None and ball is None,'outcome must use independent exact native key only')
        return NativeEnvelope(r['kind'],r['scope'],r['fields'],n,reg,rt,ball,bt,r.get('captureEvidence'))
    except (ValueError,TypeError,KeyError,UnicodeError) as e:raise Refused('invalid source mode V2 envelope') from e

def ack_payload(k,serial,ctx,sc,e):
    return canonical([ACK,k,serial,ctx,PHASE[k],sc,e])

class ModeV2Worker:
    def __init__(self,ledger,root,lifecycle_ack_key,ledger_ack_key):
        require(type(ledger) is ModePopulation and ledger.outcomes is not None,'exact retained V2 mode ledger and outcome authority required')
        keys=ledger.outcomes.keys+(ledger.authority._native,ledger.authority._regional,ledger.authority._ball)
        if ledger.outcomes.ordinary_saved is not None:keys+=ledger.outcomes.ordinary_saved.keys
        if ledger.outcomes.capture_saved is not None:keys+=ledger.outcomes.capture_saved.keys
        if ledger.outcomes.capture_online is not None:keys+=ledger.outcomes.capture_online.independent_keys
        if ledger.outcomes.ordinary_online is not None:keys+=ledger.outcomes.ordinary_online.independent_keys
        if ledger.outcomes.capture_stock is not None:keys+=ledger.outcomes.capture_stock.keys
        require(all(type(k) is bytes and len(k)==32 and any(k) for k in (lifecycle_ack_key,ledger_ack_key))
                and len(set(keys+(lifecycle_ack_key,ledger_ack_key)))==len(keys)+2,'independent V2 lifecycle and durable ledger ACK keys')
        root_safe(root);self.ledger=ledger;self.root=root;self.lifecycle=lifecycle_ack_key;self.ledger_ack=ledger_ack_key
    def _verify(self,x,serial):
        pop=self.ledger
        require(x.scope==pop.scope_fields,'wrong immutable V2 mode scope')
        e=x.fields;k=x.kind
        require(e.get('mode') in (ORDINARY,CAPTURE) and (k!=P or e['mode']==ORDINARY) and (k!=CP or e['mode']==CAPTURE)
                and (k not in (CLAIM,START,TERM,IDLE) or e['mode']==ORDINARY) and (k not in (CAPTURED,FAILED) or e['mode']==CAPTURE),
                'cross-mode receipt is not admitted')
        if e['mode']==ORDINARY:
            require(all(k0 in e and e[k0] is None for k0 in ('capture_actor','capture_session','ball_reservation')),'ordinary receipt falsely includes paid capture')
        if k in (CAPTURED,FAILED):require(pop.outcomes.capture_stock is not None,'actual independently durable paid native stock terminal join required')
        auth=pop.outcomes if k in OUTCOMES else pop.authority
        o=x.opaque();a=auth.review(k,pop.scope,e,o)
        require(a is not None and a.serial==serial,'actual source HMAC/serial mismatch')
        return a,o
    def apply(self,serial):
        x=read(self.root,serial);pop=self.ledger;e=x.fields;k=x.kind
        ack,opaque=self._verify(x,serial)
        slot,gen,entity,pokemon=e['slot'],e['generation'],UUID(hex=e['entity']),UUID(hex=e['pokemon'])
        require(type(gen) is int and gen>0,'wrong exact source generation')
        with pop._lock:
            pop._stable()
            prior=pop.db.execute('SELECT kind,context FROM proofs WHERE serial=?',(serial,)).fetchone()
            if prior is not None:require(tuple(prior)==(k,ack.context),'retained exact source proof conflict')
            else:
                process=max(e['now'],pop.db.execute('SELECT tick FROM clock WHERE id=1').fetchone()[0])
                if k==P:
                    g=pop.reserve_spawn(slot,entity,pokemon,e['now'],e['day'],e['planned'],opaque,processing_now=process);require(g==gen,'actual committed generation differs')
                elif k==CP:
                    g=pop.reserve_capture(slot,entity,pokemon,UUID(hex=e['capture_actor']),UUID(hex=e['capture_session']),
                        UUID(hex=e['ball_reservation']),e['now'],e['day'],e['planned'],opaque,processing_now=process);require(g==gen,'actual committed capture generation differs')
                elif k==B:
                    pop.bind_spawn(slot,gen,entity,pokemon,e['now'],e['event_tick'],opaque,processing_now=process)
                elif k==CLAIM:
                    pop.claim_engagement(slot,gen,entity,pokemon,UUID(hex=e['actor']),UUID(hex=e['session']),e['now'],opaque,processing_now=process)
                elif k==START:
                    pop.begin_battle(slot,gen,entity,pokemon,UUID(hex=e['actor']),UUID(hex=e['session']),UUID(hex=e['battle']),e['now'],e['event_tick'],opaque,processing_now=process)
                elif k==TERM:
                    pop.record_terminal(slot,gen,entity,pokemon,e['now'],e['event_tick'],e['reason'],opaque,actor=UUID(hex=e['actor']),session=UUID(hex=e['session']),battle=UUID(hex=e['battle']),processing_now=process)
                elif k==IDLE:
                    pop.release_engagement(slot,gen,entity,pokemon,UUID(hex=e['actor']),UUID(hex=e['session']),e['now'],e['reason'],opaque,event_tick=e.get('event_tick'),processing_now=process)
                elif k==CAPTURED:
                    pop.capture_terminal(slot,gen,entity,pokemon,UUID(hex=e['actor']),UUID(hex=e['session']),UUID(hex=e['ball_reservation']),
                        e['event_tick'],e['now'],e['captureCallbackProofSha'],opaque,processing_now=process)
                else:
                    pop.capture_failed(slot,gen,entity,pokemon,UUID(hex=e['actor']),UUID(hex=e['session']),UUID(hex=e['ball_reservation']),
                        e['event_tick'],e['now'],e['actualFailureProofSha'],e['releasedOriginalIdleProof'],opaque,processing_now=process)
            # Verify actual immutable mode and original on retained ledger,
            # not simply current slot state or consumed proof.
            g=pop.db.execute('SELECT * FROM generations WHERE slot=? AND generation=?',(slot,gen)).fetchone()
            require(g is not None and all(g[k0]==e[k0] for k0 in ('mode','entity','pokemon','capture_actor','capture_session','ball_reservation')),
                    'retained V2 generation mismatched signed source')
            current=pop.db.execute('SELECT kind,context FROM proofs WHERE serial=?',(serial,)).fetchone()
            require(current is not None and tuple(current)==(k,ack.context),'actual durable committed V2 proof missing')
            custody=None
            if k in PREP|{B}:
                # ACK issue window derives from actual signed native observation.
                # P is valid only through its one exact planned add tick.
                phase=PHASE[k];now=e['now'];expires=e['planned'] if k in PREP else now+20
                if k in PREP:require(pop.db.execute('SELECT tick FROM clock WHERE id=1').fetchone()[0]<=e['planned'],'past exact planned add P is never re-ACKed')
                issue=ordinary_ack if e['mode']==ORDINARY else capture_ack
                custody=issue(pop,slot,gen,phase,now,expires,self.ledger_ack)
            elif k==CLAIM:
                r=pop._slot(pop.db,slot)
                require(r['state']=='BOUND' and r['generation']==gen and r['engage']=='RESERVED' and r['actor']==e['actor']
                        and r['session']==e['session'] and r['engage_until']==e['now']+60,'no current actual durable ordinary reservation')
            elif k==START:
                r=pop.db.execute('SELECT slot,generation,actor,started_tick FROM battles WHERE battle=?',(e['battle'],)).fetchone()
                require(r is not None and tuple(r)==(slot,gen,e['actor'],e['event_tick']),'actual durable ordinary start missing')
            elif k in OUTCOMES:
                if k in (CAPTURED,FAILED):pop._require_retained_stock(pop.db,g)
                require(g['terminal_serial']==serial and g['terminal_context']==canonical(e).decode()
                        and g['terminal_tick']==e['event_tick'] and g['terminal_actor']==e['actor'] and g['terminal_session']==e['session']
                        and g['phase'] in ('TERMINAL','RETIRED'),'actual immutable native terminal missing')
            # IDLE can only be acknowledged from the exact durable consumed
            # native proof, never manufactured from unrelated idle observation.
            raw=ack_payload(k,serial,ack.context,x.scope,e)
            reply=canonical(dict(ackPayload=raw.hex(),ackTag=hmac.digest(self.lifecycle,raw,'sha256').hex(),
                custodyPayload=None if custody is None else custody.payload.hex(),custodyTag=None if custody is None else custody.tag.hex()))
            publish_ack(self.root,serial,reply)
        return 'ALREADY_DURABLE' if prior is not None else 'DURABLY_COMMITTED'
