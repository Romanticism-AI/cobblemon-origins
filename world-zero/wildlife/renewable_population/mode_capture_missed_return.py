"""Distinct actual native missed return settlement. Never catch or failed-roll."""
from dataclasses import dataclass
from hashlib import sha256
from pathlib import Path
from uuid import UUID
import hmac,json,sqlite3
from cadence import require,Receipt,_digest,Refused
from fifty_scope import canonical,validhex
from saved_absence import read,_finger
from fifty_spawn_worker import root_safe
import stat
MISS='ORIGINS-STAGE33-MISSED-NATIVE-RETURN-PICKUP-V1'
SOURCE='MISSED_NATIVE_RETURN_PICKUP'
TERMINAL='EXACT_NATIVE_CAPTURE_MISSED_RETURN'
REASON='NATIVE_CAPTURE_MISSED_RETURN'
SAVE='NATIVE_CAPTURE_MISSED_RETURN_SAVE_ABSENCE'
REMOVAL='ORIGINS-STAGE33-MODE-CAPTURE-MISSED-ORIGINAL-REMOVAL-V2'
PERMIT='ORIGINS-STAGE33-MODE-CAPTURE-MISSED-REMOVAL-PERMIT-V2'
@dataclass(frozen=True)
class MissOutcome:
    evidence:dict;tag:bytes
@dataclass(frozen=True)
class MissJoin:
    paid_reservation:str;projectile:str;receipt:str;native_file:str;evidence:bytes;tag:bytes
    return_reservation:str;returned_item:str;miss_proof:str;native_debit:str;prior_receipt:str;prior_file:str
    def fields(self):
        return dict(paidReservation=self.paid_reservation,projectile=self.projectile,stockReceiptSha=self.receipt,nativeFileSha=self.native_file,
            returnReservation=self.return_reservation,returnedItemEntity=self.returned_item,missProofSha=self.miss_proof,nativeDebitProofSha=self.native_debit,
            priorStockReceiptSha=self.prior_receipt,priorNativeFileSha=self.prior_file,missTag=self.tag.hex())
    def terminal_fields(self):
        return dict(missProofSha=self.miss_proof,returnStockReceiptSha=self.receipt,returnNativeFileSha=self.native_file,returnReservation=self.return_reservation,returnedItemEntity=self.returned_item,nativeDebitProofSha=self.native_debit)

def review(verifier,scope,opaque):
    try:return _review(verifier,scope,opaque)
    except (ValueError,TypeError,KeyError,AttributeError,RuntimeError,sqlite3.Error):return None
def _review(verifier,scope,opaque):
    from mode_capture_stock_join import CaptureStockTerminalVerifier
    from capture_stock_miss_return_journal import scope_from
    from capture_stock_miss_return import miss_fields
    require(type(verifier) is CaptureStockTerminalVerifier and verifier.v8 and type(opaque) is MissOutcome and type(opaque.evidence) is dict and type(opaque.tag) is bytes,'actual v8/v9 settled physical missed return required')
    f=opaque.evidence;stock=verifier.stock;prior=str(UUID(hex=f['ballReservation']))
    require(f['scope']==scope.fields() and f['outcome']==SOURCE and f['ballItem']=='cobblemon:poke_ball','wrong exact actual missed return source')
    raw=canonical([MISS,f]);proof=sha256(raw).hexdigest()
    require(hmac.compare_digest(opaque.tag,hmac.digest(stock._miss_key,raw,'sha256')),'wrong actual native missed pickup HMAC')
    row=stock.db.execute('SELECT nonce,phase,prior_scope,scope,proof FROM missed_returns WHERE prior_throw=?',(prior,)).fetchone()
    require(row is not None and row[1]=='COMMITTED' and row[3] is not None and row[4] is not None,'actual physical return credit not durably committed')
    prior_scope=scope_from(row[2]);return_scope=scope_from(row[3]);d=json.loads(row[4])
    require(d['miss']==raw.hex() and d['missTag']==opaque.tag.hex() and d['tick']==f['pickupTick'],'actual retained native missed source differs')
    paid=stock.durable_paid_throw(prior_scope);rr,p,prior_again=stock._miss_row(return_scope.nonce)
    require(prior_again==prior_scope and miss_fields(p,paid,d['tick'])==f,'actual native returned entity/reservation/projectile mismatch')
    s=stock.durable_miss_return(return_scope);s2=stock.durable_miss_return(return_scope);permit=stock.shared.release_permit(return_scope)
    require(s==s2 and permit is not None and permit.payload==canonical(dict(plan=return_scope.body(),phase='SETTLED',tick=s.settled_tick,receipt=s.receipt)),
        'actual returned stock shared SETTLED not released')
    # v9 durable_paid_throw independently rechecks the stored native debit;
    # v8 must still read its immutable signed debit source.
    if not verifier.v9:
        from mode_capture_paid_debit import SEAT
        selected=stock._order(prior_scope.nonce,throw=True)[2].request.slot
        expected={k:f[k] for k in SEAT|{'projectile','throwTick'}};expected['selected']=selected
        require(verifier.debit.match(f['paidDebitProofSha'],scope,expected) is not None,'actual original paid debit source missing')
    return MissJoin(prior,f['projectile'],s.receipt,s.native_file,canonical(f),opaque.tag,return_scope.nonce,f['returnedItemEntity'],proof,f['paidDebitProofSha'],paid.receipt,paid.nativeFileSha)

def receipt(verifier,scope,e,opaque):
    joined=review(verifier,scope,opaque)
    if joined is None:return None
    f=opaque.evidence
    if e.get('mode')!='CAPTURE_ONLY' or e.get('reason')!=REASON or any(e.get(k)!=f[k] for k in ('slot','generation','actor','session','entity','pokemon','paidBallProofSha')) or e.get('ball_reservation')!=f['ballReservation'] or e.get('event_tick')!=f['pickupTick'] or e.get('now')!=f['pickupTick'] or any(e.get(k)!=v for k,v in joined.terminal_fields().items()):return None
    from capture_generation_scope import OUTCOME
    return Receipt(sha256(canonical([OUTCOME,TERMINAL,scope.fields(),e])).hexdigest(),_digest([TERMINAL,scope.fields(),e]))

def settle_from_spool(pop,root,serial):
    """Actual immutable source + independently SETTLED stock return -> one actual wildlife terminal."""
    require(validhex(serial,64) and pop.outcomes is not None and pop.outcomes.capture_stock is not None,'exact retained capture/stock authority')
    parent=root_safe(root);path=root/(serial+'.receipt');before=path.lstat()
    require(stat.S_IMODE(before.st_mode)==0o600 and before.st_nlink==1,'unsafe native missed source')
    raw=read(root,path.name,8192);require(_finger(path.lstat())==_finger(before) and (parent.st_dev,parent.st_ino)==(root.stat().st_dev,root.stat().st_ino),'changed native missed source')
    d=json.loads(raw);require(canonical(d)==raw and set(d)=={'kind','scope','fields','nativeTag','regionalPayload','regionalTag','ballPayload','ballTag'}
       and d['kind']==SOURCE and d['scope']==pop.scope_fields and all(d[k] is None for k in ('regionalPayload','regionalTag','ballPayload','ballTag')),'wrong exact missed envelope')
    f=d['fields'];require(sha256(canonical([MISS,f])).hexdigest()==serial,'wrong actual missed native serial')
    opaque=MissOutcome(f,bytes.fromhex(d['nativeTag']));joined=review(pop.outcomes.capture_stock,pop.scope,opaque)
    require(joined is not None,'no actual independently durable returned stock')
    return pop.capture_missed_return(f['slot'],f['generation'],UUID(hex=f['entity']),UUID(hex=f['pokemon']),UUID(hex=f['actor']),UUID(hex=f['session']),UUID(hex=f['ballReservation']),f['pickupTick'],opaque)

def signed_missed_removal(pop,slot,generation,observed,expires,key):
    from cadence import _tick
    from mode_capture_spawn_ack import Ack
    require(pop.outcomes is not None and pop.outcomes.capture_stock is not None and type(key) is bytes and len(key)==32 and any(key),'exact independent missed removal permit key')
    other=pop.outcomes.capture_stock.keys+pop.outcomes.keys+(pop.authority._native,pop.authority._regional,pop.authority._ball)
    if pop.outcomes.capture_saved is not None:other+=pop.outcomes.capture_saved.keys
    if pop.outcomes.capture_online is not None:other+=pop.outcomes.capture_online.independent_keys
    if pop.outcomes.ordinary_online is not None:other+=pop.outcomes.ordinary_online.independent_keys
    if pop.outcomes.ordinary_saved is not None:other+=pop.outcomes.ordinary_saved.keys
    require(key not in other,'separate actual ledger removal permit key')
    _tick(observed);_tick(expires);require(observed<=expires<=observed+20,'bounded missed removal permit')
    with pop._tx() as tx:
        g=tx.execute('SELECT * FROM generations WHERE slot=? AND generation=?',(slot,generation)).fetchone();r=pop._slot(tx,slot)
        require(g is not None and g['generation']==r['generation']==generation and g['phase']==r['state']=='TERMINAL' and g['terminal_kind']==r['terminal_kind']==REASON and g['terminal_tick']<=observed,'not actual retained missed return terminal')
        pop._require_retained_stock(tx,g);e=json.loads(g['terminal_context'])
        out=dict(scope=pop.scope_fields,slot=slot,generation=generation,entity=g['entity'],pokemon=g['pokemon'],actor=e['actor'],session=e['session'],
            terminalSerial=g['terminal_serial'],missProofSha=e['missProofSha'],returnStockReceiptSha=e['returnStockReceiptSha'],returnNativeFileSha=e['returnNativeFileSha'],returnReservation=e['returnReservation'],returnedItemEntity=e['returnedItemEntity'],observed=observed,expires=expires)
        payload=canonical([PERMIT,out]);return Ack(payload,hmac.digest(key,payload,'sha256'))
