"""Exact optional skill-sidegrade recipe expansion. No native craft/XP/issuance."""
from argparse import ArgumentParser
from collections import Counter
from dataclasses import replace
from math import comb
from pathlib import Path
from types import MappingProxyType
import json
from signature_recipes import (WORLD,PROPOSALS,Proposal,RecipeBook,_compile_recipes,
                               _quote_review_math,report)
from hunt_cohort_placement import compile_plan

# Real material graph only. None of these names alias old numeric materials.
# Explicit regional kit identities differ across gear construction.
ADDITIONS=(
    ('F016','Ribshell Buckler','shield',5,12, (('frostpine_timber',2),('frostiron_ingot',2))),
    ('F023','Reed Loom Focus','relic',5,12, (('frostpine_timber',2),('frostiron_brace',1))),
    ('F014','Wickglass Lantern','relic',4,11, (('frostpine_timber',1),('frostiron_ingot',1),('frostiron_brace',1))),
    ('F019','Cliffhook Bracers','relic',4,11, (('frostpine_timber',2),('frostiron_brace',2))),
    ('F038','Herbal Wind Fan','weapon',4,11, (('stormfern_wrap',1),('stormfern_fiber',3))),
    ('F042','Crosswind Anklets','feet',4,11, (('stormfern_wrap',2),('stormfern_fiber',1))),
    ('F047','Bipolar Fork','weapon',4,11, (('stormfern_wrap',1),('stormfern_fiber',2))),
    ('F052','Briar Crest','head',4,11, (('stormfern_wrap',2),('stormfern_fiber',3))),
    ('F078','Basalt Bellows','relic',4,11, (('cistern_fitting',1),('blackglass_copper',2))),
    ('F065','Cinderrail Focus','weapon',4,11, (('cistern_fitting',1),('blackglass_rivet',2))),
    ('F076','Strata Ram','weapon',4,11, (('cistern_fitting',1),('blackglass_rivet',2),('blackglass_copper',2))),
    ('F077','Brine Sifter','relic',4,11, (('cistern_fitting',2),('blackglass_rivet',1))),
)
RESERVE={'Articuno':'frostpine_timber','Zapdos':'stormfern_wrap','Moltres':'cistern_fitting'}

def compile_review(catalog,workshop,runtime):
    r=json.loads(catalog);batches={x['id']:x for x in r['batch']}
    placement=compile_plan(catalog)
    by_family={x['family']:x for x in placement['cohorts'] if x['family'] in {a[0] for a in ADDITIONS}}
    if len(by_family)!=len(ADDITIONS):raise ValueError('Missing distinct rooted proposal')
    proposals=list(PROPOSALS);site_meta={}
    for f,name,slot,c,s,mats in ADDITIONS:
        row=by_family[f];realm=row['realm'];grade=row['band']
        proposals.append(Proposal(f,row['species'].split(':')[1],realm,row['niche'],row['level'],
            name,slot,batches[f]['recipe']['profession'],grade,c,s,mats,RESERVE[realm]))
        site_meta[f]=row
    if Counter(p.realm for p in proposals)!=Counter({'Articuno':5,'Zapdos':5,'Moltres':5}):
        raise ValueError('Asymmetric reviewed regional families')
    book=_compile_recipes(catalog,workshop,runtime,proposals,pilot_only=False)
    # Separate review book never makes a quote payable, even where the earlier
    # three-pilot book is independently eligible for quote arithmetic.
    closed={key:replace(v,blockers=(*v.blockers,'regional_review_not_payable')) for key,v in book.recipes.items()}
    return RecipeBook(MappingProxyType(closed),book.registry),site_meta

def binomial_at_least(n,k,p):
    if n<k:return 0.0
    return 1-sum(comb(n,i)*p**i*(1-p)**(n-i) for i in range(k))

def completion_cdf(n,ordinary,short,c,rare):
    # P(common route OR rare route): disjoint C>=ordinary; short<=C<ordinary
    all_common=binomial_at_least(n,ordinary,c)
    enough_short=binomial_at_least(n,short,c)
    return min(1.0,max(0.0,all_common+(enough_short-all_common)*(1-(1-rare)**n)))

def opportunity_curve(recipe):
    p=recipe.source; c=recipe.common_pct/100;rare=recipe.rare_pct/100
    if not 0<rare<c<1:raise ValueError('Invalid catalog rates')
    survivals=[];p90=None
    for n in range(1001):
        probability=completion_cdf(n,p.substitute,p.common,c,rare)
        survivals.append(1-probability)
        if probability>=.9 and p90 is None:p90=n
        if 1-probability<1e-12:break
    if p90 is None or n==1000:raise ValueError('Unexpected nonconvergence')
    return {'expectedEligibleWinsAdaptive':round(sum(survivals),3),
            'p90EligibleWinsAdaptive':p90,
            'expectedEligibleWinsCommonOnly':round(p.substitute/c,3),
            'rareAloneMeanEligibleWins':round(1/rare,3),
            'hypotheticalSixWinsPerHourMeanMinutes':round(sum(survivals)*10,2),
            'hypotheticalSixWinsPerHourP90Minutes':p90*10,
            'excludesGatheringCraftingTravelAndSpawnAvailability':True}

def resource_bill(book,recipe,workshop):
    """Minimum ideal same-grade inputs for one craft; no yield or timing claim."""
    graph=json.loads(workshop)
    made={row['output']:row for row in graph['recipes']}
    external=Counter()
    stages=Counter()
    def expand(k,n,stack=()):
        if k in stack:raise ValueError('Cyclic resource bill')
        if k not in graph['items']:raise ValueError('Missing resource')
        if k not in made:
            if 'external' not in graph['items'][k]:raise ValueError('Missing terminal resource')
            external[k]+=n;return
        row=made[k];stages[row['id']]+=n
        for child,amount in row['inputs'].items():expand(child,n*amount,(*stack,k))
    for k,n in recipe.source.materials:expand(k,n)
    consumed=dict(sorted(external.items()));paid=dict(sorted(stages.items()))
    # Repair reserve is physically separate, never treated like another ingredient.
    from signature_recipes import REPAIR
    key,grades,n=REPAIR[recipe.source.realm]
    external.clear();stages.clear();expand(key,n)
    return {'minimumExternalResourceUnitsConsumed':consumed,
        'minimumIntermediateWorkshopOperations':paid,
        'extraSeparateRepairReserveTerminalUnits':dict(sorted(external.items())),
        'extraRepairReserveIntermediateOperations':dict(sorted(stages.items())),
        'recipeGrade':recipe.source.grade,'repairReserveAllowedGrades':grades,
        'excludesFailedGatheringRefiningAndToolWear':True}

def review_report(book,site_meta,workshop=None):
    if workshop is None:workshop=(WORLD/'profession_chains.json').read_bytes()
    d=report(book);d['schema']='origins/regional-signature-review/1'
    d['payable']=False;d['independentConditionalRollScenarioOnly']=True
    for row in d['recipes']:
        recipe=book.recipes[row['output']];row['opportunityCurve']=opportunity_curve(recipe)
        row['minimumResourceBill']=resource_bill(book,recipe,workshop)
        source=site_meta.get(row['family'])
        if source is not None:
            row['plannedDistrict']=source['district'];row['siteStatus']=source['source']
        row['actualSpawnOrNativeIssuanceVerified']=False
    return d

if __name__=='__main__':
    p=ArgumentParser(description=__doc__)
    for k in ('catalog','runtime','out'):p.add_argument('--'+k,type=Path,required=True)
    a=p.parse_args();book,meta=compile_review(a.catalog.read_bytes(),(WORLD/'profession_chains.json').read_bytes(),a.runtime.read_bytes())
    with a.out.open('x') as f:json.dump(review_report(book,meta),f,indent=2,sort_keys=True,ensure_ascii=False);f.write('\n')
