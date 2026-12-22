"""Read-only actual independent ledger control publishers for concrete native runtime.
No game/JVM interaction, no stock or population writes, no default keys.
"""
from hashlib import sha256
from uuid import UUID
import hmac,json
from cadence import require,_tick
from fifty_scope import canonical,validhex
from capture_generation_scope import ModePopulation,ModeEnvelope,ORDINARY,CAPTURE
from mode_capture_spawn_ack import Ack
SLOT='ORIGINS-STAGE33-MODE-V2-NATIVE-SLOT-VIEW-V1'
SELECTION='ORIGINS-STAGE33-MODE-V2-NATIVE-STOCK-SELECTION-V1'
def signed_slot_view(pop,slot,mode,phase,observed,expires,day,key):
    require(type(pop) is ModePopulation and mode in (ORDINARY,CAPTURE) and phase in ('NEXT','BOUND') and slot in pop.policy,'exact V2 slot request')
    keys=(pop.authority._native,pop.authority._regional,pop.authority._ball)
    if pop.outcomes is not None:
        keys+=pop.outcomes.keys
        for x in (pop.outcomes.ordinary_saved,pop.outcomes.capture_saved,pop.outcomes.capture_stock):
            if x is not None:keys+=x.keys
        if pop.outcomes.capture_online is not None:keys+=pop.outcomes.capture_online.independent_keys
        if pop.outcomes.ordinary_online is not None:keys+=pop.outcomes.ordinary_online.independent_keys
    require(type(key) is bytes and len(key)==32 and any(key) and key not in keys,'independent slot-read ledger signer')
    _tick(observed);_tick(expires);require(observed<=expires<=observed+20 and type(day) is int and 0<=day<24000,'bounded slot view')
    with pop._tx() as tx:
        r=pop._slot(tx,slot);require(observed>=tx.execute('SELECT tick FROM clock WHERE id=1').fetchone()[0],'stale native saved clock')
        if phase=='NEXT':
            require(r['state'] in ('EMPTY','COOLDOWN') and r['due']<=observed and pop.policy[slot].allowed(day),'not actual available ecological slot')
            g=r['generation']+1;entity=pokemon=bserial=None
        else:
            g=r['generation'];entity=r['entity'];pokemon=r['pokemon']
            require(r['state']=='BOUND' and r['mode']==mode,'not exact durable mode B')
            p=tx.execute('SELECT * FROM capture_preparations WHERE slot=? AND generation=?',(slot,g)).fetchone();b=tx.execute('SELECT * FROM capture_bound WHERE slot=? AND generation=?',(slot,g)).fetchone()
            q=tx.execute('SELECT * FROM generations WHERE slot=? AND generation=?',(slot,g)).fetchone()
            require(p is not None and b is not None and q is not None and q['phase']=='BOUND' and q['insert_serial']==b['serial'] and q['entity']==entity and q['pokemon']==pokemon,'missing actual immutable same mode P/B')
            pv=json.loads(p['fields']);bv=json.loads(b['fields'])
            kind='SAFE_NATIVE_CAPTURE_PREPARE' if mode==CAPTURE else 'SAFE_NATIVE_SPAWN_PREPARE'
            pr=pop.authority.review(kind,pop.scope,pv,ModeEnvelope(p['native_tag'],p['region_payload'],p['region_tag'],p['ball_payload'] if mode==CAPTURE else None,p['ball_tag'] if mode==CAPTURE else None))
            br=pop.authority.review('EXACT_NATIVE_ADD_AND_LOAD',pop.scope,bv,ModeEnvelope(b['native_tag']))
            require(pr is not None and br is not None and pr.serial==p['serial'] and br.serial==b['serial'] and all(pv[k]==bv[k]==q[k] for k in ('slot','generation','entity','pokemon','mode','capture_actor','capture_session','ball_reservation')),'actual signed native P/B changed')
            for a,k in ((pr,kind),(br,'EXACT_NATIVE_ADD_AND_LOAD')):
                z=tx.execute('SELECT kind,context FROM proofs WHERE serial=?',(a.serial,)).fetchone();require(z is not None and tuple(z)==(k,a.context),'missing actual durable proof row')
            bserial=br.serial
        fields=dict(scope=pop.scope_fields,slot=slot,generation=g,mode=mode,phase=phase,entity=entity,pokemon=pokemon,boundSerial=bserial,observed=observed,expires=expires)
        payload=canonical([SLOT,fields]);return Ack(payload,hmac.digest(key,payload,'sha256'))

def signed_stock_selection(stock,scope,paid_payload,paid_tag,observed,expires,ball_key):
    """Actual exact shared predispatch/start lane, local selected stock projection,
    and independently signed paid capture reservation. Does not start or bind."""
    from capture_stock_v2_journal import CaptureSupplyV2
    from capture_stock_barter import FencePlan
    from capture_ball_throw_journal import unpack,projection
    from capture_ball_economy_review import canon,h
    from capture_stock_throw_correlation import CaptureStageScope
    allowed=(CaptureSupplyV2,)
    try:
        from capture_stock_miss_return_journal import CaptureSupplyWithMissReturn
        from capture_stock_signed_debit import CaptureSupplySignedDebit
        allowed+=(CaptureSupplyWithMissReturn,CaptureSupplySignedDebit)
    except ImportError:pass
    require(type(stock) in allowed and type(scope) is FencePlan and scope.valid() and scope.lane=='CAPTURE_STOCK','exact independently reviewed stock lane')
    _tick(observed);_tick(expires);require(observed<=expires<=observed+20,'bounded exact stock-read view')
    keys=(stock._native_key,stock._stock_native_key,stock._throw_native_key,*stock.shared.keys.values(),stock.shared._coordinator)
    for name in ('_miss_key','_return_key'):
        if hasattr(stock,name):keys+=(getattr(stock,name),)
    if hasattr(stock,'_debit_authority'):keys+=(stock._debit_authority.key,)
    require(type(ball_key) is bytes and len(ball_key)==32 and any(ball_key) and ball_key not in keys and type(paid_payload) is bytes and type(paid_tag) is bytes and hmac.compare_digest(hmac.digest(ball_key,paid_payload,'sha256'),paid_tag),'actual signed independent predispatch paid mode reservation')
    paid=json.loads(paid_payload);expected=CaptureStageScope(UUID(scope.deployment),UUID(scope.world)).fields()
    require(canonical(paid)==paid_payload and set(paid)=={'schema','scope','slot','generation','actor','session','reservation','ballItem','paidBallProofSha','unitFingerprint','observed','expires'}
       and paid['schema']=='ORIGINS-STAGE33-CAPTURE-PAID-BALL-RESERVATION-V1' and paid['scope']==expected and paid['actor']==UUID(scope.owner).hex and paid['session']==UUID(scope.session).hex and paid['reservation']==UUID(scope.nonce).hex and paid['ballItem']=='cobblemon:poke_ball'
       and validhex(paid['paidBallProofSha'],64) and validhex(paid['unitFingerprint'],64) and paid['observed']<=observed<=expires<=paid['expires'],'wrong exact independently paid mode seat')
    row=stock.db.execute('SELECT phase,payload FROM throws WHERE nonce=?',(scope.nonce,)).fetchone();require(row is not None and row[0] in ('RESERVED','STARTED'),'wrong local paid stock phase')
    p=unpack(row[1]);require(projection(stock.registry,p.request,p.before)==p and h(row[1])==scope.intent and stock.matches(p.before) and p.request.owner==scope.owner and p.request.session==scope.session,'changed actual selected stock projection')
    held=stock.shared.outstanding(scope.owner);require(held is not None and held[0]==scope and held[1] in ('reserved','started'),'no independent exact active shared paid stock lease')
    require(p.unitFingerprint!=paid['unitFingerprint'],'stock/mode fingerprint domains must remain separate')
    bound=stock.db.execute('SELECT nonce FROM stock_throw_target WHERE nonce=?',(scope.nonce,)).fetchone()
    if bound is not None:
        _,b=stock._bound_target(p,scope);q=b.seat
        require((q.slot,q.generation,q.modeUnitFingerprint,q.paidBallProofSha)==(paid['slot'],paid['generation'],paid['unitFingerprint'],paid['paidBallProofSha']),'wrong exact predispatch bound target seat')
    else:require(held[1]=='reserved','started stock cannot lack immutable projected target')
    phase=held[1].upper();payload=canonical([SELECTION,paid,p.request.slot,phase,observed,expires])
    return Ack(payload,hmac.digest(ball_key,payload,'sha256'))

def signed_control_epoch(pop,boot,revision,observed,expires,stage_payload,stage_tag,stage_key,epoch_key):
    """Independent bounded native cache publication epoch, only after actual
    signed exact stage review and retained V2 scope. Native runtime separately
    verifies actual loaded files and excludes any mounted legacy authority."""
    require(type(pop) is ModePopulation and type(boot) is UUID and boot.int!=0 and boot not in (pop.scope.world,pop.scope.deployment)
      and type(revision) is int and revision>0,'exact independent retained scope/boot/revision')
    _tick(observed);_tick(expires);require(observed<=expires<=observed+20,'bounded signed control epoch')
    keys=(pop.authority._native,pop.authority._regional,pop.authority._ball)
    if pop.outcomes is not None:
        keys+=pop.outcomes.keys
        for x in (pop.outcomes.ordinary_saved,pop.outcomes.capture_saved,pop.outcomes.capture_stock):
            if x is not None:keys+=x.keys
        if pop.outcomes.capture_online is not None:keys+=pop.outcomes.capture_online.independent_keys
        if pop.outcomes.ordinary_online is not None:keys+=pop.outcomes.ordinary_online.independent_keys
    require(type(stage_key) is bytes and len(stage_key)==32 and any(stage_key) and type(epoch_key) is bytes and len(epoch_key)==32 and any(epoch_key) and len(set(keys+(stage_key,epoch_key)))==len(keys)+2,'independent native stage/epoch/read authorities')
    require(type(stage_payload) is bytes and type(stage_tag) is bytes and hmac.compare_digest(hmac.digest(stage_key,stage_payload,'sha256'),stage_tag),'wrong independently signed actual stage review')
    review=json.loads(stage_payload);expected=dict(pop.scope_fields);expected.pop('modeSchema')
    require(type(review) is list and len(review)==2 and review[0]=='ORIGINS-STAGE33-EXACT-NATIVE-REGISTRY-REVIEW-V1' and canonical(review)==stage_payload,'wrong exact stage review domain')
    f=review[1];require(type(f) is dict and set(f)=={'scope','rootPathSha','rootDevice','rootInode','orderedEnabled','issuedTick','expiresTick'} and f['scope']==expected and validhex(f['rootPathSha'],64)
       and type(f['orderedEnabled']) is list and 0<len(f['orderedEnabled'])<=256 and len(set(f['orderedEnabled']))==len(f['orderedEnabled'])
       and type(f['issuedTick']) is int and type(f['expiresTick']) is int and 0<=f['issuedTick']<=observed<=expires<=f['expiresTick']<=f['issuedTick']+1200,'wrong exact current native registry review')
    with pop._lock:
        pop._stable();require(observed>=pop.db.execute('SELECT tick FROM clock WHERE id=1').fetchone()[0],'native control saved clock regressed')
        payload=canonical(['ORIGINS-STAGE33-MODE-V2-CONTROL-EPOCH-V1',pop.scope_fields,boot.hex,revision,observed,expires,'NO_HISTORICAL_OR_PILOT'])
        return Ack(payload,hmac.digest(epoch_key,payload,'sha256'))

FRAME='ORIGINS-STAGE33-MODE-V2-CONTROL-FRAME-V1'
def signed_capture_witness(pop,slot,generation,key):
    """Actual retained P/B custody digest, distinct from site geometry witness."""
    require(type(pop) is ModePopulation,'actual capture ledger required')
    keys=(pop.authority._native,pop.authority._regional,pop.authority._ball)
    if pop.outcomes is not None:
        keys+=pop.outcomes.keys
        for x in (pop.outcomes.ordinary_saved,pop.outcomes.capture_saved,pop.outcomes.capture_stock):
            if x is not None:keys+=x.keys
        if pop.outcomes.capture_online is not None:keys+=pop.outcomes.capture_online.independent_keys
        if pop.outcomes.ordinary_online is not None:keys+=pop.outcomes.ordinary_online.independent_keys
    require(type(key) is bytes and len(key)==32 and any(key) and key not in keys,'separate exact native capture witness signer')
    witness=pop.capture_mode_witness(slot,generation);payload=canonical(['ORIGINS-STAGE33-MODE-CAPTURE-WITNESS-V2',witness])
    return Ack(payload,hmac.digest(key,payload,'sha256'))

def publish_control_frame(pop,root,epoch,stage,records,stage_key,epoch_key):
    """Complete immutable signed control frame from actual retained ledger.
    Records are independently signed by source-specific authorities; no native
    refs or generic approval. Terminals are read from exact durable DB proof
    rows, never supplied by the caller. Atomic file publication, no overwrite."""
    import os,stat,tempfile
    from pathlib import Path
    from fifty_spawn_worker import root_safe
    from cadence import _digest
    require(type(pop) is ModePopulation and type(records) is dict,'exact reviewed native frame publisher')
    names={'projections','slots','paid','stock','stockPreviews','captureWitnesses','ordinaryRetired','captureRetired','failedRemoval','missedRemoval'}
    require(set(records)==names,'complete control record roster required')
    def wire(a):
        require(type(a.payload) is bytes and 0<len(a.payload)<=16_384 and type(a.tag) is bytes and len(a.tag)==32 and canonical(json.loads(a.payload))==a.payload,'wrong canonical typed signed control wire')
        return dict(payload=a.payload.hex(),tag=a.tag.hex())
    ev=json.loads(epoch.payload);require(type(ev) is list and len(ev)==7 and ev[0]=='ORIGINS-STAGE33-MODE-V2-CONTROL-EPOCH-V1' and ev[1]==pop.scope_fields and ev[-1]=='NO_HISTORICAL_OR_PILOT','wrong exact independently signed frame epoch')
    expected=signed_control_epoch(pop,UUID(hex=ev[2]),ev[3],ev[4],ev[5],stage.payload,stage.tag,stage_key,epoch_key)
    require(expected==epoch or (expected.payload,expected.tag)==(epoch.payload,epoch.tag),'wrong native control epoch signature')
    body=dict(schema=FRAME,epoch=wire(epoch),stage=wire(stage))
    for k,vals in records.items():
        require(type(vals) in (tuple,list) and len(vals)<=(200 if k=='slots' else 50),'bounded exact control roster')
        body[k]=[wire(x) for x in vals]
    ordinary=[];capture=[]
    with pop._lock:
        pop._stable();require(ev[4]>=pop.db.execute('SELECT tick FROM clock WHERE id=1').fetchone()[0],'stale complete frame native clock')
        for g in pop.db.execute("SELECT * FROM generations WHERE phase='TERMINAL' ORDER BY slot"):
            r=pop._slot(pop.db,g['slot']);require(r['generation']==g['generation'] and r['state']=='TERMINAL' and r['terminal_serial']==g['terminal_serial'],'terminal/slot mismatch')
            if g['mode']==ORDINARY:
                reason='NATIVE_PVW_DEFEAT';kind='EXACT_NATIVE_TERMINAL'
            else:
                reason=g['terminal_kind'];kind={'NATIVE_CAPTURE':'EXACT_NATIVE_CAPTURE_TERMINAL','NATIVE_CAPTURE_FAILED':'EXACT_NATIVE_CAPTURE_FAILED','NATIVE_CAPTURE_MISSED_RETURN':'EXACT_NATIVE_CAPTURE_MISSED_RETURN'}.get(reason)
                require(kind is not None and pop.outcomes is not None and pop.outcomes.capture_stock is not None,'actual native capture terminal stock authority absent')
                pop._require_retained_stock(pop.db,g)
            f=json.loads(g['terminal_context']);p=pop.db.execute('SELECT kind,context FROM proofs WHERE serial=?',(g['terminal_serial'],)).fetchone()
            require(p is not None and tuple(p)==(kind,_digest([kind,pop.scope_fields,f])) and g['terminal_kind']==reason and f['event_tick']==g['terminal_tick'],'actual terminal proof changed')
            row=dict(slot=g['slot'],generation=g['generation'],entity=g['entity'],pokemon=g['pokemon'],terminalSerial=g['terminal_serial'],terminalTick=g['terminal_tick'],reason=reason)
            if g['mode']==ORDINARY:ordinary.append(row)
            else:capture.append(dict(row,actor=g['capture_actor'],session=g['capture_session'],reservation=g['ball_reservation']))
    require(len(ordinary)+len(capture)<=50,'bounded exact native terminal projection')
    body['ordinaryTerminals']=ordinary;body['captureTerminals']=capture
    raw=canonical(body);tag=hmac.digest(epoch_key,(FRAME+'\x00').encode()+raw,'sha256');outer=canonical(dict(body=raw.hex(),tag=tag.hex()));require(len(outer)<=1_048_576,'bounded immutable native control frame')
    parent=root_safe(root);fd=os.open(root,os.O_RDONLY|os.O_DIRECTORY|os.O_NOFOLLOW);temp=None;name=f'control-{ev[3]}.frame'
    try:
        require((parent.st_dev,parent.st_ino)==(os.fstat(fd).st_dev,os.fstat(fd).st_ino),'control spool replaced')
        t,path=tempfile.mkstemp(prefix='.mode-control-',suffix='.tmp',dir=root);temp=Path(path).name
        try:
            require(stat.S_IMODE(os.fstat(t).st_mode)==0o600,'private control temp')
            with os.fdopen(t,'wb',closefd=False) as stream:stream.write(outer);stream.flush();os.fsync(t)
        finally:os.close(t)
        try:os.link(temp,name,src_dir_fd=fd,dst_dir_fd=fd,follow_symlinks=False)
        except FileExistsError:pass
        os.unlink(temp,dir_fd=fd);temp=None;os.fsync(fd)
        a=os.open(name,os.O_RDONLY|os.O_NOFOLLOW|os.O_NONBLOCK,dir_fd=fd)
        try:
            st=os.fstat(a);require(stat.S_ISREG(st.st_mode) and st.st_uid==os.geteuid() and stat.S_IMODE(st.st_mode)==0o600 and st.st_nlink==1 and st.st_size==len(outer) and hmac.compare_digest(os.read(a,len(outer)+1),outer),'changed immutable control frame')
        finally:os.close(a)
    finally:
        if temp is not None:os.unlink(temp,dir_fd=fd);os.fsync(fd)
        os.close(fd)
    return root/name
