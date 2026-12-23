"""Exact released native edible stock provenance across FOOD_HARVEST and COOK.

One harvested unit credits only its signed realm/grade. Inventory remains a
separate requirement; no trade, transfer or uncredited native stack admission.
Read-only reconstruction: no second independently mutable balance to drift.
"""
from dataclasses import dataclass
from corrected_owner_fence import Plan,canonical,need,uid
from stage33_cook_paid import h
import json
SCHEMA='origins/corrected-edible-credit/1'
GRADES=((1,1),(2,1),(2,2),(3,1),(3,2),(3,3))

@dataclass(frozen=True)
class Credit:
    units:tuple
    evidence_sha:str
    def count(self,realm,grade):
        need((realm,grade) in GRADES,'unknown native edible quality')
        return self.units[GRADES.index((realm,grade))]

class FoodCredit:
    def __init__(self,food,cook):
        from corrected_food_nodes import Journal
        from corrected_cook_paid import CorrectedCookJournal
        need(type(food)is Journal and type(cook)is CorrectedCookJournal and food.shared is cook.shared and food.book.sources.identity==cook.book.identity,'exact corrected food and Cook journals')
        self.food,self.cook,self.shared=food,cook,cook.shared

    def _outer(self,owner):
        return self.shared.db.execute("SELECT nonce,revision,lane FROM owner_operation WHERE owner=? AND lane IN ('FOOD_HARVEST','COOK') AND state='settled' ORDER BY revision",(owner,)).fetchall()

    def _read_plans(self,j,owner,lane):
        phases="('COMMITTED','RELEASED')" if lane=='FOOD_HARVEST' else "('COMMITTED')"
        out={}
        for raw, in j.db.execute(f"SELECT scope FROM orders WHERE owner=? AND phase IN {phases}",(owner,)):
            d=json.loads(raw);d.pop('schema');p=Plan(**d)
            need(p.valid() and p.owner==owner and p.lane==lane and canonical(p.body())==raw and p.nonce not in out,'exact immutable corrected edible plan')
            v=j.durable(p);permit=self.shared.release_permit(p)
            if permit is None:
                held=self.shared.outstanding(owner)
                need(held is not None and held[0]==p and held[1] in ('started','quarantined'),'unreleased edible payment outside current native owner fence')
                continue
            need(permit.payload==canonical(dict(plan=p.body(),phase='SETTLED',tick=v.settled_tick,receipt=v.receipt)),'exact independently released edible payment')
            row,o=j.row(p)
            if lane=='FOOD_HARVEST':need(row[0]=='RELEASED','released native edible marker chain not locally acknowledged')
            out[p.nonce]=(p,v,o)
        return out

    def _evidence(self,owner,units,trace):
        return h(canonical(dict(schema=SCHEMA,source=self.food.book.identity,cook=self.cook.book.identity,stage=self.shared.stage,geometry=self.shared.geometry,packset=self.shared.packset,world=self.shared.world,deployment=self.shared.deployment,owner=owner,grades=GRADES,units=units,trace=trace)))

    def calculate(self,owner):
        need(uid(owner),'exact native edible owner')
        outer=self._outer(owner);harvest=self._read_plans(self.food,owner,'FOOD_HARVEST');cook=self._read_plans(self.cook,owner,'COOK')
        need(not harvest.keys()&cook.keys() and len(outer)==len(harvest)+len(cook),'missing or duplicate independently released edible payment')
        units=[0]*len(GRADES);trace=[];last_food=('',0);previous=0
        for nonce,revision,lane in outer:
            source=harvest if lane=='FOOD_HARVEST' else cook
            need(nonce in source and type(revision)is int and revision>previous,'exact shared edible chronology')
            p,v,t=source[nonce];need(p.revision==revision,'changed independently settled edible revision');previous=revision
            if lane=='FOOD_HARVEST':
                need((t.priorEvent,t.priorSharedRevision)==last_food,'edible harvest prior native chain changed')
                last_food=(nonce,revision);grade=(t.site.realm,t.grade);amount=1
            else:
                grade=(t.recipe.realm,t.recipe.quality);amount=-t.recipe.cost
                need(t.gate.custody_sha==self._evidence(owner,units,trace),'paid Cook source did not bind exact available edible credits')
            need(grade in GRADES,'foreign edible source grade')
            ix=GRADES.index(grade);need(units[ix]+amount>=0,'edible credits overdrawn')
            units[ix]+=amount;trace.append((nonce,revision,v.receipt,lane,*grade,amount))
        need(outer==self._outer(owner),'edible source changed during reconstruction')
        return Credit(tuple(units),self._evidence(owner,units,trace))

    def require(self,t):
        c=self.calculate(t.request.owner)
        need(t.gate.custody_sha==c.evidence_sha and c.count(t.recipe.realm,t.recipe.quality)>=t.recipe.cost,'insufficient independently paid same-grade ingredients or stale edible custody proof')
        return c
