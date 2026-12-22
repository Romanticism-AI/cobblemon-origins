"""Actual settled DROP-credit accounting for basic and signature crafting.
No physical inventory-only credit or old-stage mailbox adoption."""
from collections import Counter
from hmac import digest
from corrected_owner_fence import canonical,need
from corrected_drop_journal import CorrectedDropJournal
from corrected_gear_journal import CorrectedGearJournal
from corrected_signature_journal import CorrectedSignatureJournal,h,parse_plan
from corrected_signature_payment import CREDIT,DROP,charges,credit_payload,independent,pending
from corrected_gear_admission import Signed
class CorrectedDropCreditBudget:
 def __init__(self,drop,gear):
  need(type(drop)is CorrectedDropJournal and type(gear)is CorrectedGearJournal and drop.common is gear.common,"exact same corrected DROP/gear owner fence")
  self.drop,self.gear,self.common=drop,gear,drop.common
 def ledger(self,owner):
  def outer():return self.common.db.execute("SELECT nonce,lane,revision FROM owner_operation WHERE owner=? AND state='settled' AND lane IN ('DROP','GEAR_CRAFT','SIGNATURE_CRAFT') ORDER BY revision",(owner,)).fetchall()
  prior=outer();stock=Counter();trace=[]
  for nonce,lane,revision in prior:
   delta=Counter()
   if lane=="DROP":
    r=self.drop.settled_receipt(nonce);need(r is not None and r.plan.owner_plan.owner==owner and r.plan.owner_plan.revision==revision,"missing exact settled DROP native source")
    for x in r.plan.body["placements"]:delta[x["item"]]+=x["after"]-x["prior"]
   else:
    r=self.gear.settled_receipt(nonce);need(r is not None and r.plan.owner_plan.owner==owner and r.plan.owner_plan.revision==revision and r.plan.owner_plan.lane==lane,"missing exact settled gear consumption")
    if lane=="GEAR_CRAFT":
     d=self.gear.settled_frame_debit(nonce);need(d is not None,"exact actual basic common debit missing")
     if d["common"].startswith("origins:drop_"):delta[d["common"]]-=d["commonCount"]
    else:
     for x in r.plan.body["craft"]["debits"]:
      if x["key"].startswith("origins:drop_"):need(x["grade"]==0,"drop grade must be zero");delta[x["key"]]-=x["before"]-x["after"]
   for item,n in delta.items():
    need(item in self.drop.book.items and type(n)is int and n!=0,"exact canonical DROP commodity debit/grant")
    stock[item]+=n;need(stock[item]>=0,"DROP credit spent before independently earned")
   trace.append((nonce,lane,revision,r.receipt_sha,sorted(delta.items())))
  need(outer()==prior,"changed DROP/gear credit source")
  return dict(stock),h(canonical(dict(schema="origins/corrected-drop-credit-budget/1",scope=self.drop.scope,owner=owner,trace=trace)))
 def sign_signature_credit(self,signature,raw,key,now):
  need(type(signature)is CorrectedSignatureJournal and signature is self.gear.signature and signature.common is self.common,"exact same signature consumption ledger")
  independent(signature,key);need(key not in (self.drop.key,self.drop.roll_key),"independent DROP credit signer");g=parse_plan(raw);pending(signature,g);p=g.owner_plan;need(p.observed<=now<=min(p.expires,p.observed+40),"expired exact DROP signature credit")
  def source():
   stock,evidence=self.ledger(p.owner);need(all(stock.get(c["key"],0)>=c["units"] and c["grade"]==0 for c in charges(g,DROP)),"insufficient independently earned DROP credit")
   return h(canonical(dict(ledger=evidence,intent=p.intent,charges=charges(g,DROP))))
  first=source();need(source()==first,"changed DROP credit during source proof");payload=credit_payload(g,DROP,first)
  return Signed(payload,digest(key,(CREDIT+"\0"+DROP+"\0").encode("ascii")+payload,"sha256"))
