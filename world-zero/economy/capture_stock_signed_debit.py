"""Strict fresh stock v9: exact native signed selected one-unit debit spool
must be verified and committed with local STARTED before any stock settlement.
No source-file re-reading is needed for exact durable restart proof.
"""
from hmac import digest,compare_digest
from uuid import UUID
from capture_stock_miss_return_journal import CaptureSupplyWithMissReturn
from capture_stock_throw_correlation import CaptureStageScope
from capture_ball_economy_review import BALL,canon,h,need
from mode_capture_paid_debit import PaidDebitAuthority,PaidDebitEvidence,DOMAIN

SCHEMA='origins/capture-supply-ledger/9/cb094-v2-paid-native-debit'
def expected(p,scope,binding,observed):
 s=binding.seat;mode=CaptureStageScope(UUID(scope.deployment),UUID(scope.world));slot=p.request.slot
 before=p.before.cells[slot];after=p.after.cells[slot]
 return mode,dict(scope=mode.fields(),slot=s.slot,generation=s.generation,actor=UUID(scope.owner).hex,session=UUID(scope.session).hex,
  entity=UUID(observed.nativeOriginal).hex,pokemon=UUID(observed.pokemon).hex,ballReservation=UUID(scope.nonce).hex,paidBallProofSha=s.paidBallProofSha,
  unitFingerprint=s.modeUnitFingerprint,ballItem=BALL,witness=s.modeWitness,projectile=UUID(observed.projectile).hex,throwTick=observed.actualTick,selected=slot,beforeCount=before.count,afterCount=0 if after is None else after.count)
class CaptureSupplySignedDebit(CaptureSupplyWithMissReturn):
 _schema=SCHEMA
 def __init__(self,path,review,registry,shared,barter_native_key,stock_native_key,throw_native_key,miss_native_key,return_native_key,debit_authority,**kwargs):
  need(type(debit_authority) is PaidDebitAuthority and type(debit_authority.key) is bytes and len(debit_authority.key)==32 and any(debit_authority.key) and debit_authority.key not in (barter_native_key,stock_native_key,throw_native_key,miss_native_key,return_native_key,*shared.keys.values(),shared._coordinator),'exact independent native paid debit spool authority required')
  self._debit_authority=debit_authority
  super().__init__(path,review,registry,shared,barter_native_key,stock_native_key,throw_native_key,miss_native_key,return_native_key,**kwargs)
 def _extra_init(self):
  super()._extra_init()
  self.db.execute('CREATE TABLE signed_stock_debit_refusal(nonce TEXT PRIMARY KEY,projectile TEXT NOT NULL,proof TEXT NOT NULL,payload BLOB NOT NULL,tag BLOB NOT NULL)')
  self.db.execute('CREATE TABLE signed_stock_debit(nonce TEXT PRIMARY KEY,projectile TEXT NOT NULL UNIQUE,proof TEXT NOT NULL UNIQUE,payload BLOB NOT NULL,tag BLOB NOT NULL)')
 def _exact_debit(self,p,scope,binding,observed,payload,tag,proof):
  _,fields=expected(p,scope,binding,observed)
  need(type(payload) is bytes and type(tag) is bytes and len(tag)==32 and payload==canon([DOMAIN,fields]) and h(payload)==proof==observed.independentNativeProof and compare_digest(tag,digest(self._debit_authority.key,payload,'sha256')),'exact authenticated actual native paid debit original/count differs')
 def _prepare_signed_debit(self,p,scope,binding,observed):
  need(self.db.execute('SELECT 1 FROM signed_stock_debit_refusal WHERE nonce=?',(scope.nonce,)).fetchone() is None,'genuine incompatible paid native debit permanently held')
  mode,_=expected(p,scope,binding,observed)
  e=self._debit_authority.read(observed.independentNativeProof,mode)
  need(type(e) is PaidDebitEvidence and e==self._debit_authority.read(observed.independentNativeProof,mode),'no immutable exact actual paid debit source')
  try:
   self._exact_debit(p,scope,binding,observed,e.payload,e.seal,e.proofSha)
   need(self.db.execute('SELECT 1 FROM signed_stock_debit WHERE nonce=? OR projectile=? OR proof=?',(scope.nonce,observed.projectile,e.proofSha)).fetchone() is None,'native paid debit already consumed')
  except ValueError:
   # Authentic but incompatible actual physical debit cannot be silently
   # replaced by a later source. Preserve signed bytes and hold owner.
   with self.tx():self.db.execute('INSERT INTO signed_stock_debit_refusal VALUES(?,?,?,?,?)',(scope.nonce,observed.projectile,e.proofSha,e.payload,e.seal))
   self.shared.quarantine(scope)
   raise
  return e
 def _record_signed_debit(self,p,scope,binding,observed,evidence):
  need(type(evidence) is PaidDebitEvidence and self.db.execute('SELECT 1 FROM signed_stock_debit WHERE nonce=? OR projectile=? OR proof=?',(scope.nonce,observed.projectile,evidence.proofSha)).fetchone() is None,'native paid debit already consumed')
  self._exact_debit(p,scope,binding,observed,evidence.payload,evidence.seal,evidence.proofSha)
  self.db.execute('INSERT INTO signed_stock_debit VALUES(?,?,?,?,?)',(scope.nonce,observed.projectile,evidence.proofSha,evidence.payload,evidence.seal))
 def _check_signed_debit(self,p,scope,binding,observed):
  need(self.db.execute('SELECT 1 FROM signed_stock_debit_refusal WHERE nonce=?',(scope.nonce,)).fetchone() is None,'incompatible signed native debit held')
  row=self.db.execute('SELECT projectile,proof,payload,tag FROM signed_stock_debit WHERE nonce=?',(scope.nonce,)).fetchone()
  need(row is not None and row[0]==observed.projectile,'missing immutable actual native paid debit')
  self._exact_debit(p,scope,binding,observed,row[2],row[3],row[1])
