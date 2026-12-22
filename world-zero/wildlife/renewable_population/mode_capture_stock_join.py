"""Independent exact V2 wildlife terminal ↔ durable CAPTURE_STOCK join.
No stock mutation, refund, owner unlock or synthetic receipt authority.
"""
from dataclasses import dataclass
from hashlib import sha256
from pathlib import Path
from uuid import UUID
import json,sys,sqlite3
from cadence import require,Refused
from fifty_scope import canonical,validhex
CALLBACK='ORIGINS-STAGE33-NATIVE-CAPTURE-CALLBACK-V2'
IDLE='ORIGINS-STAGE33-NATIVE-RELEASED-IDLE-V2'
SUCCESS='EXACT_NATIVE_CAPTURE_TERMINAL';FAILURE='EXACT_NATIVE_CAPTURE_FAILED'
@dataclass(frozen=True)
class CaptureStockOutcome:
    outcome:object;evidence:dict
@dataclass(frozen=True)
class StockJoin:
    paid_reservation:str;projectile:str;native_debit:str;receipt:str;native_file:str;evidence:bytes
    def fields(self):
        return dict(paidReservation=self.paid_reservation,projectile=self.projectile,nativeDebitProofSha=self.native_debit,stockReceiptSha=self.receipt,nativeFileSha=self.native_file)

class CaptureStockTerminalVerifier:
    def __init__(self,stock,debit_authority):
        economy=Path(__file__).resolve().parents[2]/'economy'
        if str(economy) not in sys.path:sys.path.append(str(economy))
        from capture_stock_v2_journal import CaptureSupplyV2,SCHEMA
        from capture_stock_barter import FencePlan
        from capture_stock_throw_correlation import PaidThrowEvidence
        v8=False;v9=False
        exact=(type(stock) is CaptureSupplyV2 and SCHEMA=='origins/capture-supply-ledger/7/cb094-v2-head-paid-target-throw' and stock._schema==SCHEMA)
        if not exact:
            try:
                from capture_stock_miss_return_journal import CaptureSupplyWithMissReturn,SCHEMA as MISS_SCHEMA
                exact=type(stock) is CaptureSupplyWithMissReturn and MISS_SCHEMA=='origins/capture-supply-ledger/8/cb094-v2-miss-return' and stock._schema==MISS_SCHEMA;v8=exact
            except ImportError:pass
        if not exact:
            try:
                from capture_stock_signed_debit import CaptureSupplySignedDebit,SCHEMA as SIGNED_SCHEMA
                exact=type(stock) is CaptureSupplySignedDebit and SIGNED_SCHEMA=='origins/capture-supply-ledger/9/cb094-v2-paid-native-debit' and stock._schema==SIGNED_SCHEMA;v8=exact;v9=exact
            except ImportError:pass
        from mode_capture_paid_debit import PaidDebitAuthority
        require(exact and type(debit_authority) is PaidDebitAuthority and (not v9 or debit_authority is stock._debit_authority),'exact fresh paid target v7/v8/v9 stock and independent actual native debit authority required')
        self.stock=stock;self.plan_type=FencePlan;self.evidence_type=PaidThrowEvidence;self.debit=debit_authority;self.v8=v8;self.v9=v9
        self.keys=tuple(stock.shared.keys.values())+(stock.shared._coordinator,stock._native_key,stock._stock_native_key,stock._throw_native_key,debit_authority.key)+((stock._miss_key,stock._return_key) if v8 else ())
        require(len(set(self.keys))==len(self.keys),'separate exact native paid debit key must not be reused by stock lanes')
    def review(self,kind,scope,e,actual):
        try:return self._verify(kind,scope,e,actual)
        except (ValueError,TypeError,KeyError,AttributeError,ArithmeticError,RuntimeError,sqlite3.Error):return None
    def _verify(self,kind,scope,e,actual):
        require(kind in (SUCCESS,FAILURE) and type(e) is dict and type(actual) is dict,'actual native capture terminal evidence required')
        keys={'scope','slot','generation','actor','session','entity','pokemon','ballReservation','paidBallProofSha','unitFingerprint','ballItem','witness','projectile','paidDebitProofSha','throwTick','hitTick','eventTick','outcome','location'}
        require(set(actual)==keys and actual['scope']==scope.fields() and e['mode']=='CAPTURE_ONLY','wrong full native opaque capture callback shape')
        require(all(actual[k]==e[k] for k in ('slot','generation','actor','session','entity','pokemon','paidBallProofSha','witness'))
          and actual['ballReservation']==e['ball_reservation'] and actual['actor']==e['capture_actor'] and actual['session']==e['capture_session']
          and actual['eventTick']==e['event_tick']==e['now'] and actual['ballItem']=='cobblemon:poke_ball','signed terminal/full native callback identity mismatch')
        require(all(validhex(actual[k],32) for k in ('actor','session','entity','pokemon','ballReservation','projectile')) and len({actual[k] for k in ('actor','session','entity','pokemon','ballReservation','projectile')})==6
          and all(validhex(actual[k],64) for k in ('paidBallProofSha','unitFingerprint','witness','paidDebitProofSha')) and all(type(actual[k]) is int for k in ('generation','throwTick','hitTick','eventTick'))
          and 0<=actual['throwTick']<=actual['hitTick']<=actual['eventTick']<=2**63-1,'native callback chronology or aliases malformed')
        success=kind==SUCCESS
        require(actual['outcome']==('CAPTURED' if success else 'FAILED_ROLL') and actual['location'] in (('PARTY','PC') if success else ('WILD_RELEASED',)), 'wrong native capture result/location')
        cb=sha256(canonical([CALLBACK,actual])).hexdigest()
        require(e['captureCallbackProofSha' if success else 'actualFailureProofSha']==cb,'native signed terminal callback digest differs')
        if not success:
            idle=sha256(canonical([IDLE,actual,'OWNER_ABSENT','PARTY_PC_BACKUP_ABSENT','NATIVE_LOCK_RELEASED'])).hexdigest()
            require(e['releasedOriginalIdleProof']==idle,'native signed released idle digest differs')
        stock=self.stock;nonce=str(UUID(hex=actual['ballReservation']))
        if self.v8:require(stock.db.execute("SELECT phase FROM missed_returns WHERE prior_throw=?",(nonce,)).fetchone() is None,'paid projectile already has independent missed return custody')
        # Derive the exact immutable stock scope from the independently durable
        # stock proof itself. Caller supplies neither scope plan nor paid proof.
        row=stock.db.execute("SELECT kind,scope FROM stock_v2_proof WHERE nonce=?",(nonce,)).fetchone()
        require(row is not None and row[0]=='THROW' and type(row[1]) is bytes,'actual native stock throw not durably committed')
        fields=json.loads(row[1]);plan=self.plan_type(**{k:fields[k] for k in ('world','deployment','owner','session','nonce','lane','revision','observed','expires','intent')})
        require(plan.valid() and plan.lane=='CAPTURE_STOCK' and canonical(plan.body())==row[1]
          and plan.nonce==nonce and UUID(plan.world)==scope.world and UUID(plan.deployment)==scope.deployment
          and UUID(plan.owner).hex==actual['actor'] and UUID(plan.session).hex==actual['session'],'foreign actual persisted stock plan')
        # Read actual separately signed native decrement; count/selected
        # must agree with the exact durable stock projection, not only digest.
        order=stock._order(plan.nonce,throw=True);projection=order[2];selected=projection.request.slot
        from mode_capture_paid_debit import SEAT
        expected={k:actual[k] for k in SEAT|{'projectile','throwTick'}};expected['selected']=selected
        before=projection.before.cells[selected];after=projection.after.cells[selected]
        require(before is not None,'native paid selected stock absent')
        if self.v9:
            # v9 atomically preserved exact native signed debit payload/tag
            # with STARTED; its detached source need not survive a restart.
            from mode_capture_paid_debit import DOMAIN as DEBIT_DOMAIN
            row=stock.db.execute('SELECT projectile,proof,payload,tag FROM signed_stock_debit WHERE nonce=?',(nonce,)).fetchone()
            require(row is not None and UUID(row[0]).hex==actual['projectile'] and row[1]==actual['paidDebitProofSha'],'actual v9 durable signed paid debit missing')
            f=dict(expected,beforeCount=before.count,afterCount=0 if after is None else after.count)
            raw=canonical([DEBIT_DOMAIN,f]);require(row[2]==raw and sha256(raw).hexdigest()==row[1] and hmac.compare_digest(hmac.digest(self.debit.key,raw,'sha256'),row[3]),'actual v9 persisted signed paid debit changed')
        else:
            debit=self.debit.match(actual['paidDebitProofSha'],scope,expected)
            require(debit is not None and debit.fields['beforeCount']==before.count and debit.fields['afterCount']==(0 if after is None else after.count),'native paid decrement does not match durable exact selected stock count')
        first=stock.durable_paid_throw(plan);second=stock.durable_paid_throw(plan)
        require(type(first) is self.evidence_type and type(second) is self.evidence_type and first==second and first.scope==plan
          and first.matches_native_token(actual) and first.actual.independentNativeProof==actual['paidDebitProofSha']
          and validhex(first.receipt,64) and validhex(first.nativeFileSha,64),'native callback has no exact independently SETTLED same-file paid stock throw')
        return StockJoin(nonce,actual['projectile'],actual['paidDebitProofSha'],first.receipt,first.nativeFileSha,canonical(actual))
