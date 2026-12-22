"""Archive exact never-dispatched corrected native returned item plan only
after independently authenticated common EXPIRED. No inventory or credit."""
from corrected_capture_miss_return import Journal,auth,sign,canonical,need
EXPIRED='ORIGINS-STAGE33-CORRECTED-MISS-RETURN-UNSTARTED-EXPIRED-V1'
def cancel_unstarted(returns,p,now):
 need(type(returns)is Journal and type(now)is int and now>p.expires,'actual corrected return reservation still current')
 permit=returns.shared.release_permit(p);need(permit is not None and permit.payload==canonical(dict(plan=p.body(),phase='EXPIRED',tick=p.expires)),'exact independent common unstarted EXPIRED proof required')
 returns.db.execute('CREATE TABLE IF NOT EXISTS corrected_miss_return_expired(nonce PRIMARY KEY,priorThrow,returnedItem,raw BLOB NOT NULL,tag BLOB NOT NULL)')
 previous=returns.db.execute('SELECT raw,tag FROM corrected_miss_return_expired WHERE nonce=?',(p.nonce,)).fetchone()
 if previous is not None:
  v=auth(previous[0],previous[1],returns.pre_key,EXPIRED);need(v['plan']==p.body() and v['expiryPermit']==dict(raw=permit.payload.hex(),tag=permit.tag.hex()),'changed archived native return expiry');return permit
 r,o,prior=returns.row(p);need(r[0]=='PREPARED' and all(v is None for v in r[6:]),'dispatched native returned pickup cannot expire')
 from dataclasses import asdict
 v=dict(plan=p.body(),priorPlan=prior.body(),order=asdict(o),preflight=dict(raw=r[4].hex(),tag=r[5].hex()),expiryPermit=dict(raw=permit.payload.hex(),tag=permit.tag.hex()),observed=now)
 raw,tag=sign(EXPIRED,v,returns.pre_key)
 with returns.stock.tx():
  need(returns.row(p)==(r,o,prior) and returns.shared.release_permit(p)==permit,'changed actual unstarted return expiry')
  returns.db.execute('INSERT INTO corrected_miss_return_expired VALUES(?,?,?,?,?)',(p.nonce,prior.nonce,o.request.returnedItemEntity,raw,tag))
  need(returns.db.execute("DELETE FROM corrected_miss_return WHERE nonce=? AND phase='PREPARED' AND started IS NULL",(p.nonce,)).rowcount==1,'actual unstarted return archive mismatch')
 return permit
