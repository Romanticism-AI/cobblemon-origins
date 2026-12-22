"""Read-only exact mode-v2 ordinary native spawn ACK. No Ball reservation."""
from dataclasses import dataclass
import hmac,json
from cadence import require,_tick
from capture_generation_scope import ModePopulation,ModeEnvelope,ORDINARY
from fifty_scope import canonical,validhex
DOMAIN='ORIGINS-STAGE33-ORDINARY-SPAWN-DURABLE-ACK-V2'

@dataclass(frozen=True)
class Ack:
    payload:bytes
    tag:bytes

def signed_ack(pop,slot,generation,phase,observed,expires,key):
    require(type(pop) is ModePopulation and phase in ('PENDING','BOUND')
            and type(generation) is int and 0<generation<1<<62,'exact mode-v2 ordinary population required')
    require(type(key) is bytes and len(key)==32 and any(key)
            and key not in (pop.authority._native,pop.authority._regional,pop.authority._ball)
            and (pop.outcomes is None or key not in pop.outcomes.keys),'independent durable ACK key required')
    _tick(observed);_tick(expires);require(observed<=expires<=observed+(24 if phase=='PENDING' else 20),'bounded ACK window')
    with pop._tx() as tx:
        r=pop._slot(tx,slot);g=tx.execute('SELECT * FROM generations WHERE slot=? AND generation=?',(slot,generation)).fetchone()
        p=tx.execute('SELECT * FROM capture_preparations WHERE slot=? AND generation=?',(slot,generation)).fetchone()
        b=tx.execute('SELECT * FROM capture_bound WHERE slot=? AND generation=?',(slot,generation)).fetchone()
        require(g is not None and p is not None and g['mode']==ORDINARY and r['mode']==ORDINARY
                and r['generation']==generation and r['state']==g['phase']==phase,'actual current exact ordinary generation required')
        # Old ordinary data lacking the original signed envelope remains held.
        require(p['ball_payload']==p['ball_tag']==b'','ordinary must not have a paid Ball')
        pv=json.loads(p['fields']);regional=json.loads(p['region_payload'])
        keys=('entity','pokemon','mode','capture_actor','capture_session','ball_reservation')
        require(all(pv[k]==g[k]==r[k] for k in keys) and all(pv[k] is None for k in keys[3:])
                and pv['generation']==generation and pv['slot']==slot and pv['planned']==g['planned_tick']==r['spawn_tick'],
                'ordinary immutable generation identity changed')
        pr=pop.authority.review('SAFE_NATIVE_SPAWN_PREPARE',pop.scope,pv,
            ModeEnvelope(p['native_tag'],p['region_payload'],p['region_tag']))
        require(pr is not None and pr.serial==p['serial'],'actual native ordinary P signature missing')
        stored=tx.execute('SELECT kind,context FROM proofs WHERE serial=?',(pr.serial,)).fetchone()
        require(stored is not None and tuple(stored)==('SAFE_NATIVE_SPAWN_PREPARE',pr.context),'actual ordinary P proof row missing')
        br=None
        if phase=='PENDING':
            require(b is None and g['insert_serial'] is None and expires<=g['planned_tick'],'pending ordinary already bound or late')
        else:
            require(b is not None and b['serial']==g['insert_serial'] and observed>=g['planned_tick'],'actual ordinary B absent')
            bv=json.loads(b['fields'])
            require(all(bv[k]==pv[k] for k in keys) and bv['slot']==slot and bv['generation']==generation
                    and bv['event_tick']==pv['planned'] and bv['now']>=bv['event_tick'],'ordinary B original/tick mismatch')
            br=pop.authority.review('EXACT_NATIVE_ADD_AND_LOAD',pop.scope,bv,ModeEnvelope(b['native_tag']))
            require(br is not None and br.serial==b['serial'] and br.context==b['context'],'actual ordinary B proof changed')
            stored=tx.execute('SELECT kind,context FROM proofs WHERE serial=?',(br.serial,)).fetchone()
            require(stored is not None and tuple(stored)==('EXACT_NATIVE_ADD_AND_LOAD',br.context),'actual ordinary B proof row missing')
        # The preparation player is an actual signed regional observer, not a
        # capture actor nor an ordinary engagement owner. No Ball field.
        e=dict(scope=pop.scope_fields,slot=slot,generation=generation,entity=g['entity'],pokemon=g['pokemon'],
                actor=regional['actor'],session=regional['session'],phase=phase,preparedSerial=pr.serial,
                boundSerial=br.serial if br else None,observed=observed,expires=expires)
        require(all(validhex(e[k],32) for k in ('entity','pokemon','actor','session'))
                and len({e[k] for k in ('entity','pokemon','actor','session')})==4,'exact native P aliases')
        payload=canonical([DOMAIN,e]);return Ack(payload,hmac.digest(key,payload,'sha256'))

RETIREMENT='ORIGINS-STAGE33-ORDINARY-SPAWN-RETIREMENT-ACK-V2'
def signed_retirement(pop,slot,generation,entity,pokemon,bound_serial,observed,expires,key):
    """Exact historical immutable ordinary B→terminal→native-save proof.
    This remains readable after a new capture generation occupies that slot.
    No elapsed, empty-slot, or unrelated old B is a retirement.
    """
    from cadence import _uuid,_digest
    require(type(pop) is ModePopulation and pop.outcomes is not None and pop.outcomes.ordinary_saved is not None
            and type(generation) is int and generation>0 and validhex(bound_serial,64),'actual reviewed ordinary retirement required')
    keys=(pop.authority._native,pop.authority._regional,pop.authority._ball)+pop.outcomes.keys+pop.outcomes.ordinary_saved.keys
    for x in (pop.outcomes.capture_stock,pop.outcomes.capture_saved):
        if x is not None:keys+=x.keys
    for x in (pop.outcomes.capture_online,pop.outcomes.ordinary_online):
        if x is not None:keys+=x.independent_keys
    require(type(key) is bytes and len(key)==32 and any(key) and key not in keys,
            'independent ordinary retirement ACK key required')
    _tick(observed);_tick(expires);require(observed<=expires<=observed+20,'bounded retirement ACK expiry')
    e,p0=_uuid(entity),_uuid(pokemon)
    with pop._tx() as tx:
        g=tx.execute('SELECT * FROM generations WHERE slot=? AND generation=?',(slot,generation)).fetchone()
        p=tx.execute('SELECT * FROM capture_preparations WHERE slot=? AND generation=?',(slot,generation)).fetchone()
        b=tx.execute('SELECT * FROM capture_bound WHERE slot=? AND generation=?',(slot,generation)).fetchone()
        require(g is not None and p is not None and b is not None and g['mode']==ORDINARY and g['phase']=='RETIRED'
                and g['entity']==e and g['pokemon']==p0 and g['insert_serial']==bound_serial==b['serial']
                and g['terminal_kind']=='NATIVE_PVW_DEFEAT' and g['terminal_tick']<g['retire_saved_tick']<=g['retired_tick']<=observed,
                'actual exact historical ordinary retirement missing')
        pv=json.loads(p['fields']);bv=json.loads(b['fields']);regional=json.loads(p['region_payload'])
        require(p['ball_payload']==p['ball_tag']==b'' and all(pv[k]==bv[k]==g[k] for k in
                ('slot','generation','entity','pokemon','mode','capture_actor','capture_session','ball_reservation'))
                and pv['planned']==bv['event_tick']==g['planned_tick'],'retired generation P/B changed')
        pr=pop.authority.review('SAFE_NATIVE_SPAWN_PREPARE',pop.scope,pv,ModeEnvelope(p['native_tag'],p['region_payload'],p['region_tag']))
        br=pop.authority.review('EXACT_NATIVE_ADD_AND_LOAD',pop.scope,bv,ModeEnvelope(b['native_tag']))
        require(pr is not None and pr.serial==p['serial'] and br is not None and br.serial==bound_serial,'retired exact signed P/B missing')
        terminal=json.loads(g['terminal_context'])
        require(all(terminal[k]==g[k] for k in ('slot','generation','entity','pokemon','mode')) and terminal['reason']==g['terminal_kind']
                and terminal['event_tick']==g['terminal_tick'],'retired terminal context changed')
        retirement=pop._context(g,g['retired_tick'],saved_tick=g['retire_saved_tick'],reason=g['terminal_kind'],terminal_serial=g['terminal_serial'])
        from mode_ordinary_online_saved import KIND as ONLINE
        row=tx.execute('SELECT kind FROM proofs WHERE serial=?',(g['retire_serial'],)).fetchone();require(row is not None and (row[0]=='NATIVE_TERMINAL_SAVE_ABSENCE' or row[0]==ONLINE and pop.outcomes.ordinary_online is not None),'exact ordinary historical retirement kind')
        rk=row[0]
        contexts={pr.serial:('SAFE_NATIVE_SPAWN_PREPARE',pr.context),br.serial:('EXACT_NATIVE_ADD_AND_LOAD',br.context),
            g['terminal_serial']:('EXACT_NATIVE_TERMINAL',_digest(['EXACT_NATIVE_TERMINAL',pop.scope_fields,terminal])),
            g['retire_serial']:(rk,_digest([rk,pop.scope_fields,retirement]))}
        require(len(contexts)==4,'overlapping exact proof serials')
        for serial,expected in contexts.items():
            q=tx.execute('SELECT kind,context FROM proofs WHERE serial=?',(serial,)).fetchone()
            require(q is not None and tuple(q)==expected,'retired actual proof row absent')
        aliases={q[0] for q in tx.execute('SELECT alias FROM aliases WHERE slot=? AND generation=?',(slot,generation))}
        require(aliases=={e,p0},'retired native aliases changed')
        m=dict(scope=pop.scope_fields,slot=slot,generation=generation,entity=e,pokemon=p0,actor=regional['actor'],session=regional['session'],
            boundSerial=bound_serial,terminalSerial=g['terminal_serial'],retireSerial=g['retire_serial'],savedTick=g['retire_saved_tick'],
            retiredTick=g['retired_tick'],observed=observed,expires=expires)
        payload=canonical([RETIREMENT,m]);return Ack(payload,hmac.digest(key,payload,'sha256'))
