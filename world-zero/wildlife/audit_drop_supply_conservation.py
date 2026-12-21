"""Exact proposed drop supply and inferred empty-inventory pressure. No native wins, issuance or prices."""
from argparse import ArgumentParser
from collections import defaultdict
from fractions import Fraction
from hashlib import sha256
import json
from pathlib import Path

from canonical_drop_tables import compile_tables, Drop, _validate_drops
from hunt_cohort_placement import compile_plan, MATRIX
from propose_early_drop_tables import proposal

WINS=10
STACK=64

def joint_basis_points(common:int, rare:int):
    if type(common) is not int or type(rare) is not int or not 0<rare<common<100:
        raise ValueError('reviewed independent common/rare percentage pair required')
    return {'none':(100-common)*(100-rare),'commonOnly':common*(100-rare),
            'rareOnly':(100-common)*rare,'both':common*rare}

def convolve(a,b):
    out=[0]*(len(a)+len(b)-1)
    for i,x in enumerate(a):
        for j,y in enumerate(b):
            out[i+j]+=x*y
    return out

def unit_weights(rates):
    """Exact Poisson-binomial integer coefficients; denominator is 100**len(rates)."""
    out=[1];n=0
    for rate in rates:
        if type(rate) is not int or not 0<=rate<=100:raise ValueError('invalid exact percent')
        out=convolve(out,(100-rate,rate));n+=1
    assert sum(out)==100**n
    return out

def stack_weights(unit, stack=STACK):
    if type(stack) is not int or stack<=0:raise ValueError('invalid stack size')
    out=[0]*((len(unit)-1+stack-1)//stack+1)
    for units,weight in enumerate(unit):out[(units+stack-1)//stack]+=weight
    assert sum(out)==sum(unit)
    return out

def expectation(weights):
    return Fraction(sum(i*x for i,x in enumerate(weights)),sum(weights))

def tail(weights, minimum):
    return Fraction(sum(weights[minimum:]),sum(weights))

def rounded(value):
    return round(float(value),6)

def percent(value):
    return rounded(value*100)

def scenario(rows, tables, wins_each=WINS):
    if type(wins_each) is not int or not 1<=wins_each<=20:raise ValueError('bounded hypothetical cohort wins required')
    if not rows:raise ValueError('no cohort assigned')
    # Exact fixed count per cohort; not a spawn-weight simulation.
    if len({(r['realm'],r['family']) for r in rows})!=len(rows):raise ValueError('duplicate cohort')
    by_item=defaultdict(list);meta={};common=Fraction(0);rare=Fraction(0);rare_fail=Fraction(1)
    for row in rows:
        drops=tables[row['family']]
        _validate_drops(drops)
        for d in drops:
            key=d.name.casefold()
            contract=(d.name,d.category)
            if key in meta and meta[key]!=contract:raise ValueError('item category/identity overlap')
            meta[key]=contract
            by_item[key].extend([d.chance_percent]*wins_each)
            ev=Fraction(d.chance_percent*wins_each,100)
            if d.category=='rare_signature':
                rare+=ev
                rare_fail*=Fraction(100-d.chance_percent,100)**wins_each
            else:common+=ev
    slots=[1];supply=[];expected_rare_distinct=Fraction(0)
    for key,rates in sorted(by_item.items()):
        units=unit_weights(rates)
        by_stack=stack_weights(units)
        slots=convolve(slots,by_stack)
        label,category=meta[key]
        ev=expectation(units)
        assert ev==Fraction(sum(rates),100)
        if category=='rare_signature':expected_rare_distinct+=tail(units,1)
        supply.append((ev,dict(name=label,category=category,expectedUnits=rounded(ev),
            maximumUnits=len(rates),probabilityAtLeastOnePercent=percent(tail(units,1)))))
    assert sum(ev for ev,item in supply)==common+rare
    assert sum(slots)==100**(len(rows)*wins_each*2)
    shared=sorted((x for x in supply if x[1]['category']=='common_shared'),key=lambda x:(-x[0],x[1]['name']))
    all_supply=sorted(supply,key=lambda x:(-x[0],x[1]['name']))
    return dict(cohorts=len(rows),eligibleWins=len(rows)*wins_each,winsEach=wins_each,
        expectedCommonUnits=rounded(common),expectedRareUnits=rounded(rare),expectedTotalUnits=rounded(common+rare),
        probabilityAnyRarePercent=percent(1-rare_fail),expectedDistinctRareSignatures=rounded(expected_rare_distinct),
        distinctPossibleItemIdentities=len(by_item),maximumEmptyStartingStacks=len(slots)-1,
        expectedEmptyStartingStacks=rounded(expectation(slots)),
        probabilityExceedsFreeSlotsPercent={str(i):percent(tail(slots,i+1)) for i in (9,18,36)},
        mostSuppliedShared=[x[1] for x in shared[:5]],
        itemSupply=[x[1] for x in all_supply],
        exactRollMassConserved=True)

def audit(raw,matrix=MATRIX):
    canonical=compile_tables(raw)
    canonical_tables={p.family:p.drops for p in canonical.values() if p.drops}
    draft=proposal(raw)
    early={r['family']:tuple(Drop(d['name'],d['category'],d['chance_pct'],d['units']) for d in r['drops']) for r in draft['rows']}
    if set(early)&set(canonical_tables) or len(early)!=13 or len(canonical_tables)!=77:
        raise ValueError('proposal and canonical coverage separation drifted')
    tables={**canonical_tables,**early}
    placement=compile_plan(raw,matrix)
    records=[]
    for r in draft['rows']:
        a,b=early[r['family']]
        _validate_drops((a,b))
        common=a if a.category!='rare_signature' else b
        rare=b if b.category=='rare_signature' else a
        weights=joint_basis_points(common.chance_percent,rare.chance_percent)
        assert sum(weights.values())==10_000
        c20=unit_weights([common.chance_percent]*20)
        r20=unit_weights([rare.chance_percent]*20)
        cohorts=[c for c in placement['cohorts'] if c['family']==r['family']]
        records.append(dict(family=r['family'],species=r['species'],nameBasis=r['drops'],
            plannedCohorts=[dict(realm=c['realm'],level=c['level'],source=c['source'],district=c['district']) for c in cohorts],
            jointOutcomeBasisPoints=weights,expectedCommonUnitsPer100=common.chance_percent,
            expectedRareUnitsPer100=rare.chance_percent,maximumItemsPerEligibleVictory=2,
            commonAtLeast5After20Percent=percent(tail(c20,5)),
            commonAtLeast10After20Percent=percent(tail(c20,10)),
            rareAtLeast1After20Percent=percent(tail(r20,1)),
            firstRareByEligibleVictories=r['first_rare_by_eligible_victories'],
            optionalUse=r['optional_use_rationale'],approvedRate=False))
    realms={}
    for realm in sorted({r['realm'] for r in placement['cohorts']}):
        selected=[r for r in placement['cohorts'] if r['realm']==realm]
        bands={str(i):scenario([r for r in selected if r['band']==i],tables) for i in (1,2,3)}
        levels={str(i):scenario([r for r in selected if r['level']==i],tables) for i in range(1,11)}
        realms[realm]={'threeLevelBands':bands,'perLevel':levels,'wholeProposedCampaign':scenario(selected,tables),
                       'wholeCampaignSensitivity':{str(k):scenario(selected,tables,k) for k in (5,20)}}
    return dict(schema='origins/drop-supply-conservation-review/1',catalogSha256=sha256(raw).hexdigest(),
        matrixSha256=placement['matrixSha256'],canonicalTablesUnchanged=77,earlyProposalOnlyTables=13,
        nativeSpawnsOrRewards=False,approvedNewRates=False,nativeEligibilityObserved=False,
        actualMarketPricesKnown=False,rareRequiredByProgression=False,inventoryStackSizeCandidate=STACK,
        assumptions='Fixed equal hypothetical eligible victories per placed cohort, independent prior rates; no spawn/kill frequency, other inventory, item sinks, market prices or native delivery assumed. Empty starting slots, each identity stacks separately.',
        proposedFirst13=records,realms=realms)

if __name__=='__main__':
    p=ArgumentParser(description=__doc__);p.add_argument('--catalog',required=True,type=Path);p.add_argument('--out',required=True,type=Path)
    args=p.parse_args();report=audit(args.catalog.read_bytes())
    with args.out.open('x') as o:json.dump(report,o,indent=2,allow_nan=False);o.write('\n')
