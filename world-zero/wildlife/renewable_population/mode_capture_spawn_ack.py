"""Read-only signed receipt of exact durable mode-v2 capture P or B.

No ledger row is created here. The independently supplied ACK key is distinct
from native/regional/paid-ball and terminal keys. Call on retained ledger
worker, never in a game callback. No fixture or unsigned acknowledgement.
"""
from dataclasses import dataclass
from hashlib import sha256
import hmac
import json
from cadence import require, _tick
from capture_generation_scope import ModePopulation, ModeEnvelope, CAPTURE
from fifty_scope import canonical, validhex

DOMAIN='ORIGINS-STAGE33-CAPTURE-SPAWN-DURABLE-ACK-V1'

@dataclass(frozen=True)
class Ack:
    payload:bytes
    tag:bytes

def _actual(tx,pop,slot,generation,phase):
    r=pop._slot(tx,slot)
    g=tx.execute('SELECT * FROM generations WHERE slot=? AND generation=?',(slot,generation)).fetchone()
    p=tx.execute('SELECT * FROM capture_preparations WHERE slot=? AND generation=?',(slot,generation)).fetchone()
    b=tx.execute('SELECT * FROM capture_bound WHERE slot=? AND generation=?',(slot,generation)).fetchone()
    require(g is not None and p is not None and r['generation']==generation
            and g['phase']==phase and r['state']==phase and g['mode']==CAPTURE and r['mode']==CAPTURE,
            'exact current capture generation in requested phase required')
    keys=('entity','pokemon','capture_actor','capture_session','ball_reservation','mode')
    pv=json.loads(p['fields'])
    require(all(pv[k]==g[k]==r[k] for k in keys) and len({pv[k] for k in keys[:-1]})==5,
            'capture original, actor/session, reservation or mode changed')
    require(pv['slot']==slot and pv['generation']==generation and pv['planned']==g['planned_tick']==r['spawn_tick'],
            'exact planned generation changed')
    pr=pop.authority.review('SAFE_NATIVE_CAPTURE_PREPARE',pop.scope,pv,
        ModeEnvelope(p['native_tag'],p['region_payload'],p['region_tag'],p['ball_payload'],p['ball_tag']))
    require(pr is not None and pr.serial==p['serial'],'actual native capture P signature absent')
    row=tx.execute('SELECT kind,context FROM proofs WHERE serial=?',(pr.serial,)).fetchone()
    require(row is not None and tuple(row)==('SAFE_NATIVE_CAPTURE_PREPARE',pr.context),'actual P proof row missing')
    if phase=='PENDING':
        require(b is None and g['insert_serial'] is None,'pending capture already has B evidence')
        return g,pr.serial,None
    require(b is not None and b['serial']==g['insert_serial'],'actual native capture B missing')
    bv=json.loads(b['fields'])
    require(all(bv[k]==pv[k] for k in keys) and bv['slot']==slot and bv['generation']==generation
            and bv['event_tick']==pv['planned'] and bv['now']>=bv['event_tick'],'actual B identity or add tick changed')
    br=pop.authority.review('EXACT_NATIVE_ADD_AND_LOAD',pop.scope,bv,ModeEnvelope(b['native_tag']))
    require(br is not None and br.serial==b['serial'] and br.context==b['context'],'actual B signature absent')
    row=tx.execute('SELECT kind,context FROM proofs WHERE serial=?',(br.serial,)).fetchone()
    require(row is not None and tuple(row)==('EXACT_NATIVE_ADD_AND_LOAD',br.context),'actual B proof row missing')
    return g,pr.serial,br.serial

def signed_ack(pop,slot,generation,phase,observed,expires,key):
    require(type(pop) is ModePopulation and phase in ('PENDING','BOUND')
            and type(generation) is int and 0<generation<1<<62,'exact private capture population required')
    require(type(key) is bytes and len(key)==32 and any(key)
            and key not in (pop.authority._native,pop.authority._regional,pop.authority._ball)
            and (pop.outcomes is None or key not in pop.outcomes.keys),'independent durable ACK key required')
    _tick(observed);_tick(expires)
    require(observed<=expires<=observed+20,'bounded ACK window required')
    with pop._tx() as tx:
        g,p,b=_actual(tx,pop,slot,generation,phase)
        require(observed>=0 and (observed<=g['planned_tick'] if phase=='PENDING' else observed>=g['planned_tick']),
                'ACK tick outside exact add boundary')
        # Read-only actual persisted receipt. No callers supply serials or
        # identity, no elapsed timer or existence-only evidence is accepted.
        e=dict(scope=pop.scope_fields,slot=slot,generation=generation,actor=g['capture_actor'],session=g['capture_session'],
            entity=g['entity'],pokemon=g['pokemon'],reservation=g['ball_reservation'],phase=phase,preparedSerial=p,
            boundSerial=b,observed=observed,expires=expires)
        require(all(validhex(e[k],32) for k in ('actor','session','entity','pokemon','reservation')),'invalid native aliases')
        payload=canonical([DOMAIN,e])
        return Ack(payload,hmac.digest(key,payload,'sha256'))
