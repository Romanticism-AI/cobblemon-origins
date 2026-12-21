"""Analytical candidate hunt capacity, not a spawn or market simulation.
One shared bed each, proposed renewability, conditional victory/drop rates.
Travel, deaths, contention and any unknown saved-absence interval only worsen
optimistic throughput. No rate or lifetime balance is approved here."""
from argparse import ArgumentParser
from pathlib import Path
from collections import Counter,defaultdict
from hashlib import sha256
from math import ceil,log,log1p
import json,statistics
from fifty_scope import ARCHIVE,STAGE,POLICY,read_policy
from reward_outbox import source_book
from hunt_progression import XP

def rounded(v):return round(v,2)
def audit(policy_path,catalog):
    slots,gates=read_policy(policy_path);loot_policy,profiles,rows=source_book(catalog)
    # Minecraft day is 24,000 ticks. Night-only or dusk-night windows can limit
    # admission. Ignoring outside-window active battles is a planning estimate,
    # not a proven hard capacity bound. All-day sites have no such multiplier.
    duty={'any':1.0,'night':10000/24000,'dusk-night':11000/24000}
    periods=(20,45,90);population=(1,4,8,16);results=[];rare=[]
    for realm in ('Articuno','Zapdos','Moltres'):
        for level in range(3,10):
            achieved=0 if level==3 else 3 if level<=6 else 6
            eligible=[s for s in slots.values() if s.realm==realm and level-1<=s.level<=level and gates[s.slot]<=achieved]
            if not eligible:raise ValueError('candidate progression softlock '+realm+str(level))
            wins=XP[level]-XP[level-1];models=[]
            for cycle in periods:
                low=sum(3600*duty[s.window]/(s.cooldown_max/20+cycle) for s in eligible)
                high=sum(3600*duty[s.window]/(s.cooldown_min/20+cycle) for s in eligible)
                models.append({'assumedFightPlusDurableRetirementSeconds':cycle,'lowWinsPerHourShared':rounded(low),'highWinsPerHourShared':rounded(high),
                    'perPlayerMinutesAtLowerCapacity':{str(n):rounded(60*wins*n/low) for n in population}})
            results.append({'realm':realm,'characterLevel':level,'requiredSuccessfulWinsForLevel':wins,'tierMilestoneBeforeLevel':achieved,'eligibleSharedBeds':len(eligible),
                'eligibleAllDayBeds':sum(s.window=='any' for s in eligible),'slots':[s.slot for s in eligible],'models':models})
        for s in slots.values():
            if s.realm!=realm:continue
            p=profiles[s.family];drop=next(x for x in p.drops if x.category=='rare_signature');chance=drop.chance_percent/100
            # Independent candidate conditional roll, all successes; no pity.
            mean=1/chance;p90=ceil(log(.1)/log1p(-chance));cycle=45+s.cooldown_max/20
            rare.append({'realm':realm,'slot':s.slot,'family':s.family,'species':s.species,'level':s.level,'proposedRare':drop.name,'proposedPercent':drop.chance_percent,
                'meanWins':rounded(mean),'winsFor90Percent':p90,'modeledSoloMinutesMeanFullCycle':rounded(mean*cycle/60/duty[s.window]),
                'modeledSoloMinutes90PercentFullCycle':rounded(p90*cycle/60/duty[s.window]),'window':s.window})
    bottlenecks=sorted(results,key=lambda r:r['models'][1]['lowWinsPerHourShared'])[:6]
    scope={'schema':'origins/fifty-hunt-capacity-off/1','archive':ARCHIVE,'stage':STAGE,'policy':POLICY,'lootPolicy':loot_policy,'catalog':sha256(catalog).hexdigest(),
      'scope':'proposed, shared single bed per slot, fight plus save duration hypotheticals, duty-window approximation only, excludes travel and all latency beyond assumed duration',
      'ratesApproved':False,'nativeObserved':False,'runtimeActivated':False,'levels':results,'rare':rare,
      'criticalCapacityBeds':[{k:r[k] for k in ('realm','characterLevel','eligibleSharedBeds','eligibleAllDayBeds','slots')}|{'lower45SecondWinsPerHourShared':r['models'][1]['lowWinsPerHourShared'],'eightPlayerMinutesModeled':r['models'][1]['perPlayerMinutesAtLowerCapacity']['8']} for r in bottlenecks],
      'rareMedianProposedPercent':statistics.median(r['proposedPercent'] for r in rare),'recommendedNext':'Build separately reviewed multiple safe native beds in same ecological hunt area, prioritizing the smallest eligible pool; do not lower rarity or bypass saved native absence to hide supply bottlenecks.'}
    return scope
if __name__=='__main__':
    p=ArgumentParser(description=__doc__);p.add_argument('policy',type=Path);p.add_argument('catalog',type=Path);a=p.parse_args();print(json.dumps(audit(a.policy,a.catalog.read_bytes()),indent=2,sort_keys=True))
