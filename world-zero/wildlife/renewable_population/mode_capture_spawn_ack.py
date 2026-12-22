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
    if pop.outcomes is not None:
        extra=(() if pop.outcomes.ordinary_online is None else pop.outcomes.ordinary_online.independent_keys)+(() if pop.outcomes.capture_online is None else pop.outcomes.capture_online.independent_keys)+(() if pop.outcomes.capture_stock is None else pop.outcomes.capture_stock.keys)+(() if pop.outcomes.capture_saved is None else pop.outcomes.capture_saved.keys)+(() if pop.outcomes.ordinary_saved is None else pop.outcomes.ordinary_saved.keys)
        require(key not in extra,'independent capture ACK vs stock/saved keys')
    _tick(observed);_tick(expires)
    require(observed<=expires<=observed+(24 if phase=='PENDING' else 20),'bounded ACK window required')
    with pop._tx() as tx:
        g,p,b=_actual(tx,pop,slot,generation,phase)
        require(observed>=0 and (expires<=g['planned_tick'] if phase=='PENDING' else observed>=g['planned_tick']),
                'ACK tick outside exact add boundary')
        # Read-only actual persisted receipt. No callers supply serials or
        # identity, no elapsed timer or existence-only evidence is accepted.
        e=dict(scope=pop.scope_fields,slot=slot,generation=generation,actor=g['capture_actor'],session=g['capture_session'],
            entity=g['entity'],pokemon=g['pokemon'],reservation=g['ball_reservation'],phase=phase,preparedSerial=p,
            boundSerial=b,observed=observed,expires=expires)
        require(all(validhex(e[k],32) for k in ('actor','session','entity','pokemon','reservation')),'invalid native aliases')
        payload=canonical([DOMAIN,e])
        return Ack(payload,hmac.digest(key,payload,'sha256'))

REMOVAL_PERMIT='ORIGINS-STAGE33-CAPTURE-FAILED-REMOVAL-PERMIT-V2'
def signed_failed_removal(pop,slot,generation,observed,expires,key):
    """Read-only exact durable genuine failed terminal authorizes only original native discard."""
    require(type(pop) is ModePopulation and pop.outcomes is not None and type(generation) is int and generation>0,'exact failed capture ledger required')
    keys=pop.outcomes.keys+(pop.authority._native,pop.authority._regional,pop.authority._ball)
    if pop.outcomes.capture_saved is not None:keys+=pop.outcomes.capture_saved.keys
    if pop.outcomes.capture_online is not None:keys+=pop.outcomes.capture_online.independent_keys
    if pop.outcomes.ordinary_online is not None:keys+=pop.outcomes.ordinary_online.independent_keys
    if pop.outcomes.ordinary_saved is not None:keys+=pop.outcomes.ordinary_saved.keys
    if pop.outcomes.capture_stock is not None:keys+=pop.outcomes.capture_stock.keys
    require(type(key) is bytes and len(key)==32 and any(key) and key not in keys,'independent durable removal permit key')
    _tick(observed);_tick(expires);require(observed<=expires<=observed+20,'bounded actual removal permit')
    witness=pop.capture_mode_witness(slot,generation)
    with pop._tx() as tx:
        r=pop._slot(tx,slot);g=tx.execute('SELECT * FROM generations WHERE slot=? AND generation=?',(slot,generation)).fetchone()
        require(g is not None and r['generation']==generation and g['phase']==r['state']=='TERMINAL' and g['mode']==r['mode']==CAPTURE
          and g['terminal_kind']==r['terminal_kind']=='NATIVE_CAPTURE_FAILED' and g['terminal_serial']==r['terminal_serial'] and g['terminal_tick']<=observed,
          'not exact retained genuine failed terminal')
        pop._require_retained_stock(tx,g)
        e=json.loads(g['terminal_context']);serial=g['terminal_serial']
        proof=tx.execute('SELECT kind,context FROM proofs WHERE serial=?',(serial,)).fetchone()
        from cadence import _digest
        require(proof is not None and tuple(proof)==('EXACT_NATIVE_CAPTURE_FAILED',_digest(['EXACT_NATIVE_CAPTURE_FAILED',pop.scope_fields,e]))
          and serial==sha256(canonical(['ORIGINS-STAGE33-MODE-CAPABLE-OUTCOME-V2','EXACT_NATIVE_CAPTURE_FAILED',pop.scope_fields,e])).hexdigest()
          and all(e[k]==witness[k] for k in ('entity','pokemon','actor','session')) and validhex(e['actualFailureProofSha'],64)
          and validhex(e['releasedOriginalIdleProof'],64),'actual failed receipt missing or changed')
        data=dict(scope=pop.scope_fields,slot=slot,generation=generation,entity=e['entity'],pokemon=e['pokemon'],actor=e['actor'],session=e['session'],
          terminalSerial=serial,actualFailureProofSha=e['actualFailureProofSha'],releasedOriginalIdleProof=e['releasedOriginalIdleProof'],observed=observed,expires=expires)
        payload=canonical([REMOVAL_PERMIT,data]);return Ack(payload,hmac.digest(key,payload,'sha256'))

RETIREMENT='ORIGINS-STAGE33-CAPTURE-SPAWN-RETIREMENT-ACK-V2'
def signed_capture_retirement(pop,slot,generation,entity,pokemon,bound_serial,observed,expires,key):
    from cadence import _uuid,_digest
    require(type(pop) is ModePopulation and pop.outcomes is not None and pop.outcomes.capture_saved is not None
       and type(generation) is int and generation>0 and validhex(bound_serial,64),'actual independent capture retirement authority required')
    keys=pop.outcomes.keys+pop.outcomes.capture_saved.keys+(pop.authority._native,pop.authority._regional,pop.authority._ball)
    if pop.outcomes.ordinary_saved is not None:keys+=pop.outcomes.ordinary_saved.keys
    if pop.outcomes.capture_stock is not None:keys+=pop.outcomes.capture_stock.keys
    if pop.outcomes.capture_online is not None:keys+=pop.outcomes.capture_online.independent_keys
    if pop.outcomes.ordinary_online is not None:keys+=pop.outcomes.ordinary_online.independent_keys
    require(type(key) is bytes and len(key)==32 and any(key) and key not in keys,'independent capture retirement ACK key')
    _tick(observed);_tick(expires);require(observed<=expires<=observed+20,'bounded retirement permit')
    e,p0=_uuid(entity),_uuid(pokemon)
    with pop._tx() as tx:
        g=tx.execute('SELECT * FROM generations WHERE slot=? AND generation=?',(slot,generation)).fetchone()
        p=tx.execute('SELECT * FROM capture_preparations WHERE slot=? AND generation=?',(slot,generation)).fetchone()
        b=tx.execute('SELECT * FROM capture_bound WHERE slot=? AND generation=?',(slot,generation)).fetchone()
        retired=tx.execute('SELECT * FROM capture_retirements WHERE slot=? AND generation=?',(slot,generation)).fetchone()
        require(g is not None and p is not None and b is not None and retired is not None and g['mode']==CAPTURE and g['phase']=='RETIRED'
          and g['entity']==e and g['pokemon']==p0 and g['insert_serial']==bound_serial==b['serial'] and g['retire_serial']==retired['serial']
          and g['terminal_kind'] in ('NATIVE_CAPTURE','NATIVE_CAPTURE_FAILED','NATIVE_CAPTURE_MISSED_RETURN') and g['terminal_tick']<g['retire_saved_tick']<=g['retired_tick']<=observed,
          'actual exact historical capture retirement missing')
        pop._require_retained_stock(tx,g)
        pv=json.loads(p['fields']);bv=json.loads(b['fields']);rv=json.loads(retired['fields']);tv=json.loads(g['terminal_context'])
        ks=('slot','generation','entity','pokemon','mode','capture_actor','capture_session','ball_reservation')
        require(all(pv[k]==bv[k]==rv[k]==tv[k]==g[k] for k in ks) and pv['planned']==bv['event_tick']==g['planned_tick'],'retained exact capture original changed')
        pr=pop.authority.review('SAFE_NATIVE_CAPTURE_PREPARE',pop.scope,pv,ModeEnvelope(p['native_tag'],p['region_payload'],p['region_tag'],p['ball_payload'],p['ball_tag']))
        br=pop.authority.review('EXACT_NATIVE_ADD_AND_LOAD',pop.scope,bv,ModeEnvelope(b['native_tag']))
        require(pr is not None and pr.serial==p['serial'] and br is not None and br.serial==bound_serial,'retained exact P/B signatures missing')
        success=g['terminal_kind']=='NATIVE_CAPTURE';missed=g['terminal_kind']=='NATIVE_CAPTURE_MISSED_RETURN';tk='EXACT_NATIVE_CAPTURE_TERMINAL' if success else 'EXACT_NATIVE_CAPTURE_MISSED_RETURN' if missed else 'EXACT_NATIVE_CAPTURE_FAILED';rk='NATIVE_CAPTURE_SAVE_ABSENCE' if success else 'NATIVE_CAPTURE_MISSED_RETURN_SAVE_ABSENCE' if missed else 'NATIVE_CAPTURE_FAILURE_SAVE_ABSENCE'
        if rv.get('settlement')=='ONLINE':
            from mode_capture_online_saved import REASONS
            require(pop.outcomes.capture_online is not None,'online retirement authority unavailable');rk=REASONS[g['terminal_kind']]
        require(tv['reason']==rv['reason']==g['terminal_kind'] and tv['event_tick']==g['terminal_tick'] and rv['now']==g['retired_tick'] and rv['saved_tick']==g['retire_saved_tick'] and rv['terminal_serial']==g['terminal_serial']
          and validhex(rv['savedAbsenceProof'],64) and all(validhex(rv[k],64) for k in (('ownedStorageProof','onlineStoreProof' if rv.get('settlement')=='ONLINE' else 'nativeRestartProof') if success else ('noOwnedStorageProof','actualNativeRemovalProof'))),
          'actual exact retirement source context changed')
        contexts={pr.serial:('SAFE_NATIVE_CAPTURE_PREPARE',pr.context),br.serial:('EXACT_NATIVE_ADD_AND_LOAD',br.context),
          g['terminal_serial']:(tk,_digest([tk,pop.scope_fields,tv])),g['retire_serial']:(rk,_digest([rk,pop.scope_fields,rv]))}
        require(len(contexts)==4 and contexts[g['retire_serial']][1]==retired['context'],'retained retirement proof context mismatch')
        for serial,expected in contexts.items():
            row=tx.execute('SELECT kind,context FROM proofs WHERE serial=?',(serial,)).fetchone();require(row is not None and tuple(row)==expected,'actual exact source proof row missing')
        aliases={q[0] for q in tx.execute('SELECT alias FROM aliases WHERE slot=? AND generation=?',(slot,generation))}
        require(aliases=={e,p0},'retired aliases changed')
        out=dict(scope=pop.scope_fields,slot=slot,generation=generation,entity=e,pokemon=p0,actor=g['capture_actor'],session=g['capture_session'],reservation=g['ball_reservation'],
            boundSerial=bound_serial,terminalSerial=g['terminal_serial'],retireSerial=g['retire_serial'],reason=g['terminal_kind'],savedTick=g['retire_saved_tick'],retiredTick=g['retired_tick'],observed=observed,expires=expires)
        payload=canonical([RETIREMENT,out]);return Ack(payload,hmac.digest(key,payload,'sha256'))
