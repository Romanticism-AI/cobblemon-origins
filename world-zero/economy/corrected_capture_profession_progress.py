"""Read-only profession contribution from exact already paid capture stock.
Copper wash Miner +5 per real three-hit payout; plain Copper Ingot refine
Blacksmith +5 per paid one-unit conversion. No duplicate grants or inventory write.
"""
from dataclasses import dataclass
import json
from corrected_capture_stock import Journal as Stock,HIT,RAW,hit_event,auth,h
from corrected_capture_miss_return import Journal as Returned
from corrected_owner_fence import Plan,canonical,need
from final_gather_profession_progress import CURVE as MINER_CURVE
from corrected_workshop_paid import CURVE as SMITH_CURVE
from bisect import bisect_right
MINER_AWARD=5;SMITH_AWARD=5;MINER_CAP=720;SMITH_CAP=576
@dataclass(frozen=True)
class Contribution:
 minerXP:int;smithXP:int;minerLevel:int;smithLevel:int;paidCopper:int;paidRefined:int;evidenceSha:str
def xp_amount(copper,refined):
 need(type(copper)is int and copper>=0 and type(refined)is int and 0<=refined<=copper,'exact lifetime paid copper and refine counts')
 return min(MINER_CAP,copper*MINER_AWARD),min(SMITH_CAP,refined*SMITH_AWARD)
def parse_plan(raw):
 d=json.loads(raw);d.pop('schema');p=Plan(**d);need(p.valid() and canonical(p.body())==raw,'exact corrected stock shared scope');return p
class CaptureProfession:
 def __init__(self,stock,returned=None):
  need(type(stock)is Stock and (returned is None or type(returned)is Returned and returned.stock is stock),'exact corrected native paid stock and optional returned stock source')
  self.stock=stock;self.returned=returned;self.shared=stock.shared
 def _three_hits(self,p,o,row,cache):
  node=row[3];need(node in self.stock.book.nodes and self.stock.book.nodes[node]['resource']==RAW and self.stock.book.nodes[node]['realm']==o.before.realm,'exact paid native realm copper wash')
  if node not in cache:
   found=[]
   for raw,tag in self.stock.db.execute("SELECT raw,tag FROM hits WHERE json_extract(CAST(raw AS TEXT),'$[1].node')=?",(node,)):
    x=auth(raw,tag,self.stock.keys['hit'],HIT)
    need(x['node']==node and x['scope']==self.stock.scope and x['source']==self.stock.book.identity and x['event']==hit_event(self.stock.book.geometry,x['actor'],x['session'],x['node'],x['marker'],x['tick']),'exact independent copper hit source')
    found.append((x,h(raw)))
   found.sort(key=lambda v:v[0]['tick']);cache[node]=([x['tick'] for x,_ in found],found)
  times,found=cache[node];end=bisect_right(times,o.observed);hits=found[max(0,end-3):end];need(len(hits)==3 and hits[-1][0]['event']==p.nonce and hits[-1][1]==o.source and hits[-1][0]['tick']==o.observed and all((x['actor'],x['session'],x['node'],x['marker'])==(p.owner,p.session,node,hits[-1][0]['marker']) for x,_ in hits) and all(6<=b[0]['tick']-a[0]['tick']<100 for a,b in zip(hits,hits[1:])),'exact paid copper three-hit native chain')
  return tuple(x['event'] for x,_ in hits)
 def calculate(self,owner):
  j=self.stock;shared=self.shared
  def outer():return shared.db.execute("SELECT nonce,revision FROM owner_operation WHERE owner=? AND lane='CAPTURE_STOCK' AND state='settled' ORDER BY revision",(owner,)).fetchall()
  begin=outer();normal=[parse_plan(r[0]) for r in j.db.execute("SELECT plan FROM orders WHERE owner=? AND phase='COMMITTED'",(owner,))]
  other=[] if self.returned is None else [parse_plan(r[0]) for r in self.returned.db.execute("SELECT plan FROM corrected_miss_return WHERE owner=? AND phase='COMMITTED'",(owner,))]
  events=sorted([(p,False) for p in normal]+[(p,True) for p in other],key=lambda e:e[0].revision);seen=[];trace=[];copper=refined=0;realm=None;rev=0;last=None;credits=(0,0,0,0);paid_hits=set();hit_cache={}
  for p,ret in events:
   need(p.owner==owner and p.lane=='CAPTURE_STOCK' and p.nonce!=last,'foreign paid native stock source')
   if ret:
    _,o,_=self.returned.row(p);v=self.returned.durable(p);action='return'
   else:
    row,o=j._row(p);v=j.durable(p);action=o.action
   if realm is None:realm=o.before.realm
   need((o.before.realm,o.before.revision,o.before.last_nonce,o.before.credits)==(realm,rev,last,credits) and o.after.revision==rev+1 and o.after.last_nonce==p.nonce,'changed exact cumulative native stock head')
   rev+=1;last=p.nonce;credits=o.after.credits
   release=shared.release_permit(p)
   if release is None:
    held=shared.outstanding(owner);need(held is not None and held[0]==p and p==events[-1][0],'unreleased stock outside held owner fence');continue
   need(release.payload==canonical(dict(plan=p.body(),phase='SETTLED',tick=v.settled_tick,receipt=v.receipt)),'wrong native stock release')
   seen.append((p.nonce,p.revision));ma=sa=0
   if action=='harvest_raw_copper':
    hits=self._three_hits(p,o,row,hit_cache);need(not paid_hits.intersection(hits),'native copper hit paid twice');paid_hits.update(hits)
    need(tuple(b-a for a,b in zip(o.before.credits,o.after.credits))==(0,1,0,0),'wrong paid native copper stock output');copper+=1;ma=MINER_AWARD
   elif action=='blacksmith_refine':
    need(tuple(b-a for a,b in zip(o.before.credits,o.after.credits))==(0,-1,1,0) and o.before.credits[1]>=1,'wrong paid native copper refinement');refined+=1;sa=SMITH_AWARD
   else:need(action in ('harvest_apricorn','artisan_assemble','ball_throw','return'),'unknown stock profession source')
   trace.append((p.nonce,p.revision,v.receipt,action,ma,sa))
  head=j.head(owner)
  if head is None:need(not events,'stock journal head absent')
  else:need(head==(realm if realm is not None else head[0],rev,last,credits),'native stock aggregate differs')
  need(begin==seen and outer()==begin,'missing or changed exact CAPTURE_STOCK release; no profession grant')
  miner,smith=xp_amount(copper,refined)
  evidence=h(canonical(dict(schema='origins/corrected-capture-profession/1',source=j.book.identity,owner=owner,world=shared.world,deployment=shared.deployment,realm=realm,trace=trace,miner=miner,smith=smith)))
  return Contribution(miner,smith,bisect_right(MINER_CURVE,miner),bisect_right(SMITH_CURVE,smith),copper,refined,evidence)
