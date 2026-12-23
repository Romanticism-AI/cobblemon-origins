"""Read-only exact durable signature pilot material debits in shared owner order.
No inference from actualGrade or current item count; no signature/title grants.
"""
from corrected_owner_fence import need,canonical
def attach(signature,shared):
 from corrected_signature_journal import CorrectedSignatureJournal
 need(type(signature)is CorrectedSignatureJournal and signature.common is shared and signature.gear.common is shared and signature.db is signature.gear.db and signature.gear.signature is signature,'exact independently settled signature source')
 return signature
def released(signature,shared,owner):
 attach(signature,shared);out=[];seen=[]
 outer=shared.db.execute("SELECT nonce,revision FROM owner_operation WHERE owner=? AND lane='SIGNATURE_CRAFT' AND state='settled' ORDER BY revision",(owner,)).fetchall()
 for nonce,revision in signature.committed_operations(owner):
  r=signature.gear.settled_receipt(nonce)
  if r is None:
   hold=shared.outstanding(owner);need(hold is not None and hold[0].nonce==nonce and hold[0].revision==revision and hold[1] in ('started','quarantined'),'unreleased signature outside exact common owner fence');continue
  p=r.plan.owner_plan;need((p.owner,p.nonce,p.revision,p.lane)==(owner,nonce,revision,'SIGNATURE_CRAFT'),'foreign exact signature paid source')
  rows=r.plan.body['craft']['debits'];need(type(rows)is list and rows,'missing actual signature material debit slots')
  debits=[];slots=set()
  for d in rows:
   need(type(d)is dict and set(d)=={'slot','key','grade','before','after'} and type(d['slot'])is int and 0<=d['slot']<36 and d['slot'] not in slots and type(d['key'])is str and type(d['grade'])is int and type(d['before'])is int and type(d['after'])is int and 0<=d['after']<d['before']<=64,'exact native paid signature debit')
   slots.add(d['slot'])
   if d['key'].startswith('material/'):
    need(d['grade'] in (1,2,3),'exact native paid signature grade');debits.append((d['key'][9:],d['grade'],d['before']-d['after']))
   else:need(d['key'].startswith('origins:drop_') and d['grade']==0,'foreign signature source')
  seen.append((nonce,revision));out.append((p,r.receipt_sha,tuple(debits)))
 need(seen==outer and outer==shared.db.execute("SELECT nonce,revision FROM owner_operation WHERE owner=? AND lane='SIGNATURE_CRAFT' AND state='settled' ORDER BY revision",(owner,)).fetchall(),'missing exact signature paid source')
 return tuple(out)
