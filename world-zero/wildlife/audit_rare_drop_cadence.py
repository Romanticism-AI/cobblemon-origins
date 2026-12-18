"""Measure the reviewed proposal's drop cadence, without awarding or simulating native kills."""
from argparse import ArgumentParser
from hashlib import sha256
import json
from math import ceil, log, log1p
from pathlib import Path
from statistics import median

from canonical_drop_tables import REALMS, compile_tables


def cadence(percent):
    if type(percent) is not int or not 0 < percent < 100:
        raise ValueError('requires an explicit proposal chance strictly between 0 and 100')
    p = percent/100
    return {
        'chancePerEligibleVictoryPercent': percent,
        'meanVictoriesToFirst': round(1/p, 3),
        'victoriesForAtLeastHalfChance': ceil(log(.5)/log1p(-p)),
        'victoriesForAtLeastNinetyPercentChance': ceil(log(.1)/log1p(-p)),
        'noRareAfter10VictoriesPercent': round(100*(1-p)**10, 2),
        'noRareAfter30VictoriesPercent': round(100*(1-p)**30, 2),
    }


def audit(raw):
    profiles = compile_tables(raw)
    records, missing = [], []
    for profile in sorted(profiles.values(), key=lambda item:item.family):
        identity = {'family':profile.family, 'species':profile.native_id,
                    'catalogRealmProposals':list(profile.realms), 'designApproval':profile.design_approval}
        if not profile.drops:
            missing.append(identity)
            continue
        common = next(drop for drop in profile.drops if drop.category!='rare_signature')
        rare = next(drop for drop in profile.drops if drop.category=='rare_signature')
        records.append({
            **identity, 'rareProposalName':rare.name, **cadence(rare.chance_percent),
            'meanCommonUnitsPer100Victories':common.units*common.chance_percent,
            'meanRareUnitsPer100Victories':rare.units*rare.chance_percent,
        })
    realms={}
    for realm in sorted(REALMS):
        known = [r for r in records if realm in r['catalogRealmProposals']]
        distribution = [r['chancePerEligibleVictoryPercent'] for r in known]
        realms[realm] = {
            'explicitChanceRows':len(distribution),
            'missingChanceRows':sum(realm in r['catalogRealmProposals'] for r in missing),
            'minimumRareProposalPercent':min(distribution, default=None),
            'maximumRareProposalPercent':max(distribution, default=None),
            'unweightedMedianRareProposalPercent':median(distribution) if distribution else None,
        }
    return {'schema':'origins/rare-drop-cadence/1', 'catalogSha256':sha256(raw).hexdigest(),
            'rareProposalsWithRates':len(records), 'familiesWithoutReviewedRates':missing,
            'realmsMayOverlap':True, 'perRealmUnweightedProposalCoverage':realms,
            'scope':'independent proposed rolls conditional on eligible victories, not spawn availability or time',
            'implementedNativeDrops':False, 'grantedLoot':False, 'rngOrPityRulesChanged':False,
            'records':records}


if __name__=='__main__':
    p=ArgumentParser(description=__doc__)
    p.add_argument('--catalog', required=True, type=Path)
    p.add_argument('--out', required=True, type=Path)
    a=p.parse_args()
    with a.catalog.open('rb') as f:
        result=audit(f.read(2_000_001))
    with a.out.open('x') as f:
        json.dump(result,f,indent=2,sort_keys=True)
        f.write('\n')
