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
        self.food,self.cook,self.shared=food,cook,cook.shared;self.alchemy=None

    def attach_alchemy(self,alchemy):
        from corrected_alchemy_paid import CorrectedAlchemyJournal
        need(type(alchemy)is CorrectedAlchemyJournal and alchemy.shared is self.shared and alchemy.book.identity==self.cook.book.identity and (self.alchemy is None or self.alchemy is alchemy),'exact same corrected regional Alchemy source');self.alchemy=alchemy

    def _outer(self,owner):
        return self.shared.db.execute("SELECT nonce,revision,lane FROM owner_operation WHERE owner=? AND lane IN ('FOOD_HARVEST','COOK','ALCHEMY') AND state='settled' ORDER BY revision",(owner,)).fetchall()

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
        outer=self._outer(owner);harvest=self._read_plans(self.food,owner,'FOOD_HARVEST');cook=self._read_plans(self.cook,owner,'COOK');alchemy={} if self.alchemy is None else self._read_plans(self.alchemy,owner,'ALCHEMY')
        need(not harvest.keys()&cook.keys() and not alchemy.keys()&(harvest.keys()|cook.keys()) and len(outer)==len(harvest)+len(cook)+len(alchemy),'missing or duplicate independently released edible payment')
        units=[0]*len(GRADES);trace=[];last_food=('',0);previous=0
        for nonce,revision,lane in outer:
            source=harvest if lane=='FOOD_HARVEST' else cook if lane=='COOK' else alchemy
            need(nonce in source and type(revision)is int and revision>previous,'exact shared edible chronology')
            p,v,t=source[nonce];need(p.revision==revision,'changed independently settled edible revision');previous=revision
            if lane=='FOOD_HARVEST':
                need((t.priorEvent,t.priorSharedRevision)==last_food,'edible harvest prior native chain changed')
                last_food=(nonce,revision);grade=(t.site.realm,t.grade);amount=1
            elif lane=='COOK':
                grade=(t.recipe.realm,t.recipe.quality);amount=-t.recipe.cost
                need(t.gate.custody_sha==self._evidence(owner,units,trace),'paid Cook source did not bind exact available edible credits')
            else:
                grade,amount=alchemy_raw(t);amount=-amount
                need(self.alchemy.material_budget is not None,'exact independently protected Alchemy binder source')
                materials,material_sha=self.alchemy.material_budget.ledger(owner,before_revision=p.revision)
                need(t.gate.custody_sha==alchemy_custody(self._evidence(owner,units,trace),material_sha,t) and units[GRADES.index(grade)]>=-amount+t.recipe.raw_reserve and materials.get((t.recipe.material,t.recipe.material_grade),0)>=1 and sum(materials.get((t.recipe.material,g),0) for g in (1,2,3))>=1+t.recipe.material_reserve,'paid Alchemy source/reserves did not bind exact edible and binder credit')
            need(grade in GRADES,'foreign edible source grade')
            ix=GRADES.index(grade);need(units[ix]+amount>=0,'edible credits overdrawn')
            units[ix]+=amount;trace.append((nonce,revision,v.receipt,lane,*grade,amount))
        need(outer==self._outer(owner),'edible source changed during reconstruction')
        return Credit(tuple(units),self._evidence(owner,units,trace))

    def require(self,t):
        c=self.calculate(t.request.owner)
        need(t.gate.custody_sha==c.evidence_sha and c.count(t.recipe.realm,t.recipe.quality)>=t.recipe.cost,'insufficient independently paid same-grade ingredients or stale edible custody proof')
        return c


def alchemy_raw(t):
    # The raw food grade is Q1 Pith for either Salve recipe, Q2 Sootcap
    # for Chalk; Alchemy output quality is not the raw ingredient grade.
    grade=(1,1) if t.recipe.realm==1 else (3,2)
    raw=0;binder=0
    for slot,n in t.debits:
        c=t.before.cells[slot]
        if (c.digest,c.key,c.grade)==(t.recipe.raw,None,None):raw+=n
        elif (c.key,c.grade)==(t.recipe.material,t.recipe.material_grade):binder+=n
        else:raise ValueError('foreign exact Alchemy ingredient debit')
    need(grade in GRADES and raw==t.recipe.raw_cost and binder==1,'exact Alchemy raw/binder pay cost')
    return grade,raw

def alchemy_custody(food_sha,material_sha,t):
    return h(canonical(dict(schema='origins/corrected-alchemy-custody/1',edible=food_sha,material=material_sha,owner=t.request.owner,nonce=t.request.nonce,realm=t.recipe.realm,quality=t.recipe.quality,debits=t.debits)))
