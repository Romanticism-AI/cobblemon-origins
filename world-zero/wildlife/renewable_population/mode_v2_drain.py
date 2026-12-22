"""Deterministic bounded actual source worker drain. No native loop start,
new keys, source deletion, stock/owner writes or generic authorization.
"""
from pathlib import Path
import hmac,json,stat
from hashlib import sha256
from cadence import require,Refused
from fifty_scope import canonical
from mode_v2_worker import ModeV2Worker,read as read_source,ack_payload,P,CP,B,CLAIM,START,TERM,IDLE,CAPTURED,FAILED
from mode_capture_missed_return import SOURCE as MISS,settle_from_spool
from fifty_spawn_worker import root_safe
from saved_absence import read as read_file,_finger

def _ack_exists(worker,x,serial):
    """Recognize only independently signed already-durable exact historical
    proof. An old P/B may no longer be reissued, but its original valid ACK
    is not a reason to block newly arriving native records."""
    p=worker.root/(serial+'.ack')
    if not p.exists():return False
    before=p.lstat()
    if stat.S_IMODE(before.st_mode)!=0o600 or before.st_nlink!=1:return False
    raw=read_file(worker.root,p.name,8192)
    if _finger(p.lstat())!=_finger(before):return False
    a,_=worker._verify(x,serial);doc=json.loads(raw)
    if canonical(doc)!=raw or set(doc)!={'ackPayload','ackTag','custodyPayload','custodyTag'}:return False
    expected=ack_payload(x.kind,serial,a.context,x.scope,x.fields)
    if doc['ackPayload']!=expected.hex() or doc['ackTag']!=hmac.digest(worker.lifecycle,expected,'sha256').hex():return False
    pop=worker.ledger
    with pop._lock:
        pop._stable();row=pop.db.execute('SELECT kind,context FROM proofs WHERE serial=?',(serial,)).fetchone()
        if row is None or tuple(row)!=(x.kind,a.context):return False
        g=pop.db.execute('SELECT * FROM generations WHERE slot=? AND generation=?',(x.fields['slot'],x.fields['generation'])).fetchone()
        if g is None or any(g[k]!=x.fields[k] for k in ('entity','pokemon','mode','capture_actor','capture_session','ball_reservation')):return False
        if x.kind in (P,CP,B):
            if not isinstance(doc['custodyPayload'],str) or not isinstance(doc['custodyTag'],str):return False
            cu=bytes.fromhex(doc['custodyPayload'])
            if not hmac.compare_digest(hmac.digest(worker.ledger_ack,cu,'sha256'),bytes.fromhex(doc['custodyTag'])):return False
            kind,f=json.loads(cu)
            phase='BOUND' if x.kind==B else 'PENDING'
            from mode_capture_spawn_ack import DOMAIN as CAPTURE_ACK
            from mode_ordinary_spawn_ack import DOMAIN as ORDINARY_ACK
            if kind!=(CAPTURE_ACK if g['mode']=='CAPTURE_ONLY' else ORDINARY_ACK):return False
            pp=pop.db.execute('SELECT serial,region_payload FROM capture_preparations WHERE slot=? AND generation=?',(g['slot'],g['generation'])).fetchone()
            if pp is None:return False
            actor=g['capture_actor'];session=g['capture_session']
            if g['mode']=='ORDINARY_PVW':regional=json.loads(pp['region_payload']);actor=regional['actor'];session=regional['session']
            needed=dict(scope=x.scope,slot=g['slot'],generation=g['generation'],actor=actor,session=session,entity=g['entity'],pokemon=g['pokemon'],phase=phase,preparedSerial=pp['serial'],boundSerial=serial if x.kind==B else None,observed=x.fields['now'],expires=x.fields['now']+20 if x.kind==B else x.fields['planned'])
            if g['mode']=='CAPTURE_ONLY':needed['reservation']=g['ball_reservation']
            if canonical([kind,needed])!=cu:return False
        elif doc['custodyPayload'] is not None or doc['custodyTag'] is not None:return False
        if x.kind in (CAPTURED,FAILED):pop._require_retained_stock(pop.db,g)
    return True

def drain_ready(worker,*,limit=64):
    require(type(worker) is ModeV2Worker and type(limit) is int and 1<=limit<=256,'bounded exact V2 source worker drain')
    root_safe(worker.root);pending=[];held=[];seen=0
    for p in worker.root.glob('*.receipt'):
        seen+=1;require(seen<=8192,'bounded immutable source receipt directory exceeded')
        try:
            x=read_source(worker.root,p.stem)
            if _ack_exists(worker,x,p.stem):continue
            worker._verify(x,p.stem)
            priority={P:0,CP:0,B:1,CLAIM:2,START:3,IDLE:4,TERM:4,CAPTURED:4,FAILED:4}[x.kind]
            pending.append((x.fields['now'],priority,p.stem))
        except (ValueError,TypeError,KeyError,OSError,RuntimeError) as denied:held.append((p.stem,str(denied)[:160]))
    result=[]
    for _,_,serial in sorted(pending)[:limit]:
        try:result.append((serial,worker.apply(serial)))
        except (ValueError,TypeError,KeyError,OSError,RuntimeError) as denied:held.append((serial,str(denied)[:160]))
    return dict(applied=tuple(result),held=tuple(held),deferred=max(0,len(pending)-limit))

def drain_misses(pop,root,*,limit=32):
    require(type(limit) is int and 1<=limit<=128,'bounded actual miss source drain')
    root_safe(root);rows=[];held=[];seen=0
    for p in root.glob('*.receipt'):
        seen+=1;require(seen<=8192,'bounded immutable evidence directory exceeded')
        try:
            raw=read_file(root,p.name,8192);doc=json.loads(raw)
            if doc.get('kind')!=MISS:continue
            f=doc['fields']
            with pop._lock:
                row=pop.db.execute('SELECT terminal_serial,evidence FROM capture_terminal_stock WHERE projectile=?',(f['projectile'],)).fetchone()
                if row is not None:
                    require(row['evidence']==canonical(f),'projectile already claims different native terminal');continue
            rows.append((f['pickupTick'],p.stem,f))
        except (ValueError,TypeError,KeyError,OSError,RuntimeError) as denied:held.append((p.stem,str(denied)[:160]))
    applied=[]
    for _,serial,f in sorted(rows)[:limit]:
        try:
            with pop._lock:
                row=pop.db.execute('SELECT terminal_serial,evidence FROM capture_terminal_stock WHERE projectile=?',(f['projectile'],)).fetchone()
                if row is not None:
                    require(row['evidence']==canonical(f),'projectile already claims different native terminal');continue
            applied.append((serial,settle_from_spool(pop,root,serial)))
        except (ValueError,TypeError,KeyError,OSError,RuntimeError) as denied:held.append((serial,str(denied)[:160]))
    return dict(applied=tuple(applied),held=tuple(held),deferred=max(0,len(rows)-limit))
