"""Real private immutable native debit receipt spool + SQLite, synthetic signed native events."""
from dataclasses import replace
from pathlib import Path
from hmac import digest
import os
from test_capture_stock_miss_return import ReturnTest,id
from capture_stock_signed_debit import CaptureSupplySignedDebit,expected
from capture_ball_economy_review import canon,h
from mode_capture_paid_debit import PaidDebitAuthority,DOMAIN,KIND
class SignedDebitTest(ReturnTest):
 ledger_cls=CaptureSupplySignedDebit
 debit_key=b'D'*32
 def extra_args(self,temp):
  root=Path(temp)/'debit-source';root.mkdir(mode=0o700,exist_ok=True)
  return (*self.extra_keys,PaidDebitAuthority(root,self.debit_key))
 def before_start_throw(self,j,host,p,scope):
  m,fields=expected(p,scope,host.projected,host.throw)
  def publish(fields):
   raw=canon([DOMAIN,fields]);proof=h(raw)
   path=j._debit_authority.root/(proof+'.receipt')
   d=dict(kind=KIND,scope=m.fields(),fields=fields,nativeTag=digest(self.debit_key,raw,'sha256').hex(),regionalPayload=None,regionalTag=None,ballPayload=None,ballTag=None)
   path.write_bytes(canon(d));os.chmod(path,0o600)
   return proof
  # Existing syntactically valid but unknown proof cannot start.
  with self.assertRaises(ValueError):j.start_throw(host,p.request.nonce)
  if scope.owner==id(2):
   wrong=dict(fields,beforeCount=fields['beforeCount']+1,afterCount=fields['afterCount']+1)
   host.throw=replace(host.throw,independentNativeProof=publish(wrong))
  else:host.throw=replace(host.throw,independentNativeProof=publish(fields))
 def after_first_throw(self,f,j,host,scope,rev,tag,settle_tag):
  # Readback verifies the immutable signed debit persisted in SQLite, not a
  # fresh spool claim. Remove test-only source after exact durable settlement.
  proof=host.throw.independentNativeProof
  (j._debit_authority.root/(proof+'.receipt')).unlink()
  self.assertEqual(j.durable_paid_throw(scope).actual.independentNativeProof,proof)
  # Stored debit tampering refuses even when shared settlement existed.
  old=j.db.execute('SELECT tag FROM signed_stock_debit WHERE nonce=?',(scope.nonce,)).fetchone()[0]
  j.db.execute('UPDATE signed_stock_debit SET tag=? WHERE nonce=?',(b'x'*32,scope.nonce))
  with self.assertRaises(ValueError):j.durable_paid_throw(scope)
  j.db.execute('UPDATE signed_stock_debit SET tag=? WHERE nonce=?',(old,scope.nonce))
  super().after_first_throw(f,j,host,scope,rev,tag,settle_tag)
