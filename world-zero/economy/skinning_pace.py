"""Quantitative sandbox for optional Skinning craft rates; not field telemetry."""
from argparse import ArgumentParser
from dataclasses import dataclass,asdict
from fractions import Fraction
from hashlib import sha256
from math import comb
import json
from pathlib import Path
import sys
from types import MappingProxyType

sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from crafting_profession_levels import CURVE  # noqa: E402


@dataclass(frozen=True)
class Pace:
    name: str
    repeat: int
    first_base: int
    first_bonus: int

    @property
    def first_award(self):
        return self.first_base+self.first_bonus

    @property
    def pin(self):
        body=['origins/skinning-pace/1',self.name,self.repeat,self.first_base,self.first_bonus,CURVE]
        return sha256(json.dumps(body,separators=(',',':')).encode()).hexdigest()

    def gain(self,xp,completed):
        if type(xp) is not int or type(completed) is not int or not 0<=xp<=CURVE[-1] or completed<0:
            raise ValueError('invalid durable Skinning account')
        return min(CURVE[-1]-xp,self.first_award if completed==0 else self.repeat)

    def reaches(self,xp):
        if type(xp) is not int or not 0<=xp<=CURVE[-1]:
            raise ValueError('invalid Skinning threshold')
        if xp==0:return 0
        remaining=max(0,xp-self.first_award)
        return 1+(remaining+self.repeat-1)//self.repeat


SOURCE_MARSH_HIDE_PERCENT=75
LEGACY='legacy_v1'
REVIEW='local_alpha_low_cadence_v2'
PACE=MappingProxyType({p.name:p for p in (
    Pace(LEGACY,8,8,8),
    Pace(REVIEW,64,24,8),
    Pace('local_alpha_mid_cadence_v2',48,24,8),
    Pace('local_alpha_high_cadence_v2',24,24,8),
)})


def probability_finished(needed, attempts, chance):
    """Exact binomial tail for independent eligible victories, using rational arithmetic."""
    if (type(needed) is not int or type(attempts) is not int or needed<0 or attempts<0
            or attempts>2500 or not isinstance(chance,Fraction) or not 0<chance<=1):
        raise ValueError('invalid bounded modeled distribution')
    if needed==0:return Fraction(1)
    if attempts<needed:return Fraction(0)
    return sum((comb(attempts,hits)*chance**hits*(1-chance)**(attempts-hits)
                for hits in range(needed,attempts+1)),Fraction(0))


def p90_victories(needed,chance):
    if needed==0:return 0
    lo,hi=needed,needed
    while probability_finished(needed,hi,chance)<Fraction(9,10):
        hi=min(2500,hi*2)
        if hi==2500 and probability_finished(needed,hi,chance)<Fraction(9,10):
            raise ValueError('quantile outside audit bound')
    while lo<hi:
        mid=(lo+hi)//2
        if probability_finished(needed,mid,chance)>=Fraction(9,10):hi=mid
        else:lo=mid+1
    return lo


def audit():
    rows=[]
    for name,p in PACE.items():
        costs=[p.reaches(threshold) for threshold in CURVE]
        needed=costs[-1]
        for chance in (Fraction(1,2),Fraction(SOURCE_MARSH_HIDE_PERCENT,100),Fraction(9,10)):
            p90=p90_victories(needed,chance)
            for victories_per_hour in (6,12,24,48):
                for paid_capacity in (4,12,30):
                    hunt_mean=needed/chance/victories_per_hour
                    hunt_p90=Fraction(p90,victories_per_hour)
                    supply=Fraction(needed,paid_capacity)
                    rows.append(dict(lane=name,chance=float(chance),
                        hypothetical_eligible_wins_per_hour=victories_per_hour,hypothetical_paid_batches_per_hour=paid_capacity,
                        paid_batches_to_cap=needed,expected_hunt_hours=round(float(hunt_mean),4),
                        p90_hunt_victories=p90,p90_hunt_hours=round(float(hunt_p90),4),
                        minimum_supply_hours=round(float(supply),4),
                        ideal_overlapped_mean_hours_floor=round(float(max(hunt_mean,supply)),4),
                        ideal_overlapped_p90_hours_floor=round(float(max(hunt_p90,supply)),4),
                        modeled_serial_mean_hours=round(float(hunt_mean+supply),4)))
    return dict(schema='origins/skinning-paced-sensitivity/1',modeled_only=True,measured_field_cadence=False,
                supported_source_yield_probability=SOURCE_MARSH_HIDE_PERCENT/100,suggested_offline_lane=REVIEW,
                cap=CURVE[-1],curve=CURVE,
                profiles=[{**asdict(p),'identity_pin':p.pin,'paid_order_first':p.first_award,
                           'paid_orders_per_level':[p.reaches(x) for x in CURVE]} for p in PACE.values()],
                rows=rows)


if __name__=='__main__':
    p=ArgumentParser(description=__doc__)
    p.add_argument('--out',type=Path,required=True)
    a=p.parse_args()
    with a.out.open('x') as f:
        f.write(json.dumps(audit(),indent=2)+'\n')
