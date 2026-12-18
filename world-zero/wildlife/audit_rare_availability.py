"""Illustrative time-to-rare tail by eligible encounter availability, never loot."""
import json
from math import ceil, floor, isfinite, log, log1p, sqrt


def scenario(chance_given_win, availability, *, opportunity_minutes=5, horizon_minutes=60):
    """A geometric first success over equal time slots; not fight frequency data."""
    if (any(type(x) not in (int, float) or not isfinite(x) or not 0 <= x <= 1
            for x in (chance_given_win, availability))
            or any(type(x) not in (int,float) or not isfinite(x) or x<=0
                   for x in (opportunity_minutes,horizon_minutes))):
        raise ValueError('expected valid probabilities, positive time and finite horizon')
    q=chance_given_win*availability
    count=floor(horizon_minutes/opportunity_minutes)
    if q==0:
        mean=sd=var=median=p90=None
        no_drop=1.
    else:
        mean=opportunity_minutes/q
        var=opportunity_minutes**2*(1-q)/q**2
        sd=sqrt(var)
        def quantile(quant):
            return opportunity_minutes*(1 if q==1 else ceil(log(1-quant)/log1p(-q)))
        median,p90=quantile(.5),quantile(.9)
        no_drop=(1-q)**count
    return {'eligibleWinsPerHourMean':60/opportunity_minutes*availability,
            'rareChanceConditionedOnWin':chance_given_win,'eligibleOpportunityFraction':availability,
            'opportunityMinutes':opportunity_minutes,'meanMinutesToRare':mean,
            'varianceMinutesSquared':var,'standardDeviationMinutes':sd,
            'medianMinutesToRare':median,'p90MinutesToRare':p90,'noRareChanceByHorizon':no_drop,
            'horizonMinutes':horizon_minutes}


def illustrative_report():
    return {'schema':'origins/rare-availability-hypotheses/1',
            'purpose':'illustration of first rare by eligible win availability, not a rate recommendation',
            'scenarioInputsFromLiveGameplay':False,'actuallyGrantsItems':False,
            'newDefaultRateApproved':False,'assumesIndependentFixedFiveMinuteOpportunities':True,
            'cases':[scenario(.05,a) for a in (1.,.5,.25,0)]}


if __name__=='__main__':
    print(json.dumps(illustrative_report(),indent=2,allow_nan=False))
