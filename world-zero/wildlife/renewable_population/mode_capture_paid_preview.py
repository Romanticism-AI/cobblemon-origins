"""Actual stock RESERVED -> independently signed native selected preview ->
paid mode reservation. No debit, dispatch, entity or stock mutation."""
from hashlib import sha256
from uuid import UUID
import hmac,json,stat
from cadence import require,_tick
from fifty_scope import canonical,validhex
from mode_v2_native_control import signed_slot_view
from capture_generation_scope import ModePopulation,CAPTURE,BALL
from mode_capture_spawn_ack import Ack
from fifty_spawn_worker import root_safe
from saved_absence import read,_finger
PERMIT='ORIGINS-STAGE33-MODE-CAPTURE-STOCK-PREVIEW-PERMIT-V1'
PREVIEW='ORIGINS-STAGE33-MODE-CAPTURE-NATIVE-PAID-PREVIEW-V1'
PROOF='ORIGINS-STAGE33-MODE-CAPTURE-PAID-RESERVATION-V2'
SOURCE='EXACT_NATIVE_PAID_PREVIEW'
def stock_projection(stock,scope):
    from capture_stock_v2_journal import CaptureSupplyV2
    from capture_stock_barter import FencePlan
    from capture_ball_throw_journal import unpack,projection
    from capture_ball_economy_review import h
    allowed=(CaptureSupplyV2,)
    try:
        from capture_stock_miss_return_journal import CaptureSupplyWithMissReturn
        from capture_stock_signed_debit import CaptureSupplySignedDebit
        allowed+=(CaptureSupplyWithMissReturn,CaptureSupplySignedDebit)
    except ImportError:pass
    require(type(stock) in allowed and type(scope) is FencePlan and scope.valid() and scope.lane=='CAPTURE_STOCK','exact fresh stock predispatch')
    row=stock.db.execute('SELECT phase,payload FROM throws WHERE nonce=?',(scope.nonce,)).fetchone();held=stock.shared.outstanding(scope.owner)
    require(row is not None and row[0]=='RESERVED' and held is not None and held[:2]==(scope,'reserved') and stock.db.execute('SELECT nonce FROM stock_throw_target WHERE nonce=?',(scope.nonce,)).fetchone() is None,'actual unbound RESERVED stock owner/target required')
    p=unpack(row[1]);require(projection(stock.registry,p.request,p.before)==p and stock.matches(p.before) and scope.intent==h(row[1]) and (p.request.owner,p.request.session,p.request.world)==(scope.owner,scope.session,scope.world),'exact actual selected stock projection changed')
    return p

def keys_for(stock,pop):
    keys=(stock._native_key,stock._stock_native_key,stock._throw_native_key,*stock.shared.keys.values(),stock.shared._coordinator,pop.authority._native,pop.authority._regional)
    for name in ('_miss_key','_return_key'):
        if hasattr(stock,name):keys+=(getattr(stock,name),)
    if hasattr(stock,'_debit_authority'):keys+=(stock._debit_authority.key,)
    if pop.outcomes is not None:
        extra=pop.outcomes.keys
        # stock's own read-only verifier repeats same actual stock keys; use
        # set union, but preview/ball keys must be independent of every one.
        for x in (pop.outcomes.ordinary_saved,pop.outcomes.capture_saved,pop.outcomes.capture_stock):
            if x is not None:extra+=x.keys
        if pop.outcomes.capture_online is not None:extra+=pop.outcomes.capture_online.independent_keys
        if pop.outcomes.ordinary_online is not None:extra+=pop.outcomes.ordinary_online.independent_keys
        keys+=extra
    return set(keys)

def preview_fields(pop,stock,scope,p,slot,generation,observed,expires):
    require(pop.scope.world==UUID(scope.world) and pop.scope.deployment==UUID(scope.deployment) and pop.policy[slot].realm==p.request.realm,'foreign actual mode/stock scope')
    require(scope.observed<=observed<=expires<=min(scope.expires,observed+20),'bounded actual stock preview')
    selected=p.request.slot;cell=p.before.cells[selected]
    return dict(scope=pop.scope_fields,slot=slot,generation=generation,actor=UUID(scope.owner).hex,session=UUID(scope.session).hex,reservation=UUID(scope.nonce).hex,selected=selected,count=cell.count,stockFingerprint=p.unitFingerprint,observed=observed,expires=expires)

def signed_stock_preview(pop,stock,scope,slot,generation,observed,expires,day,ledger_key,ball_key):
    require(type(pop) is ModePopulation and ball_key==pop.authority._ball and type(ball_key) is bytes and len(ball_key)==32 and any(ball_key) and ball_key not in keys_for(stock,pop),'independent actual mode paid authority')
    view=signed_slot_view(pop,slot,CAPTURE,'NEXT',observed,expires,day,ledger_key)
    require(json.loads(view.payload)[1]['generation']==generation,'wrong actual next mode generation')
    p=stock_projection(stock,scope);f=preview_fields(pop,stock,scope,p,slot,generation,observed,expires)
    raw=canonical([PERMIT,f]);return Ack(raw,hmac.digest(ball_key,raw,'sha256'))

def signed_paid_reservation(pop,stock,scope,permit,root,preview_serial,observed,expires,day,ledger_key,ball_key,preview_key):
    """Only after actual native preview HMAC and still-exact RESERVED source.
    The native fingerprint is not inferred from ordinary inventory domain."""
    require(type(pop) is ModePopulation and ball_key==pop.authority._ball and type(preview_key) is bytes and len(preview_key)==32 and any(preview_key)
       and preview_key not in keys_for(stock,pop)|{ball_key,ledger_key} and ball_key not in keys_for(stock,pop),'independent preview, stock and paid authority keys')
    _tick(observed);_tick(expires);require(observed<=expires<=min(scope.expires,observed+40),'bounded actual paid mode reservation')
    q=json.loads(permit.payload);require(q[0]==PERMIT and canonical(q)==permit.payload and hmac.compare_digest(hmac.digest(ball_key,permit.payload,'sha256'),permit.tag),'wrong actual signed preview permit')
    f=q[1];view=signed_slot_view(pop,f['slot'],CAPTURE,'NEXT',observed,min(observed+20,expires),day,ledger_key)
    require(json.loads(view.payload)[1]['generation']==f['generation'] and f['observed']<=observed<=f['expires'],'exact preview slot/clock changed')
    p=stock_projection(stock,scope);require(preview_fields(pop,stock,scope,p,f['slot'],f['generation'],f['observed'],f['expires'])==f,'actual reserved stock projection changed')
    require(validhex(preview_serial,64),'wrong actual native preview source serial')
    parent=root_safe(root);path=root/(preview_serial+'.receipt');before=path.lstat()
    require(stat.S_IMODE(before.st_mode)==0o600 and before.st_nlink==1,'private exact native preview source')
    raw=read(root,path.name,8192);require(_finger(path.lstat())==_finger(before) and (root.stat().st_dev,root.stat().st_ino)==(parent.st_dev,parent.st_ino),'changed actual native preview source')
    d=json.loads(raw);require(canonical(d)==raw and set(d)=={'kind','scope','fields','nativeTag','regionalPayload','regionalTag','ballPayload','ballTag'}
       and d['kind']==SOURCE and d['scope']==pop.scope_fields and all(d[k] is None for k in ('regionalPayload','regionalTag','ballPayload','ballTag')),'wrong exact native preview envelope')
    actual=d['fields'];require(set(actual)==set(f)|{'modeUnitFingerprint','previewTick','previewPermitSha'} and all(actual[k]==v for k,v in f.items())
       and actual['previewPermitSha']==sha256(permit.payload).hexdigest() and validhex(actual['modeUnitFingerprint'],64) and actual['modeUnitFingerprint']!=f['stockFingerprint']
       and type(actual['previewTick']) is int and f['observed']<=actual['previewTick']<=observed<=f['expires'],'wrong actual native selected mode preview')
    payload=canonical([PREVIEW,actual]);require(sha256(payload).hexdigest()==preview_serial and hmac.compare_digest(hmac.digest(preview_key,payload,'sha256'),bytes.fromhex(d['nativeTag'])),'wrong actual native preview HMAC/digest')
    proof=sha256(canonical([PROOF,preview_serial,pop.scope_fields,f['slot'],f['generation'],f['actor'],f['session'],f['reservation']])).hexdigest()
    paid=dict(schema=BALL,scope=pop.scope_fields,slot=f['slot'],generation=f['generation'],actor=f['actor'],session=f['session'],reservation=f['reservation'],ballItem='cobblemon:poke_ball',paidBallProofSha=proof,unitFingerprint=actual['modeUnitFingerprint'],observed=observed,expires=expires)
    result=canonical(paid);return Ack(result,hmac.digest(ball_key,result,'sha256'))
