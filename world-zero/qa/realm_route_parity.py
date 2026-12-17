"""Keep reserved land parity separate from authored dry-route evidence."""
from argparse import ArgumentParser
import hashlib
import json
from pathlib import Path
import re

REALMS=('articuno','zapdos','moltres')
LEVELS=('3','6','10')
HEX=re.compile(r'^[a-f0-9]{64}$')


def digest(file):
    with file.open('rb') as stream:
        return hashlib.file_digest(stream,'sha256').hexdigest()


def exact_map(raw, keys, label, minimum=1):
    if (not isinstance(raw,dict) or set(raw)!=set(keys)
            or any(type(i) is not int or i<minimum for i in raw.values())):
        raise ValueError('Incomplete or invalid '+label)
    return {k:raw[k] for k in keys}


def range_summary(values, cap):
    smallest,largest=min(values.values()),max(values.values())
    return {'counts':values,'ratio_max_to_min':round(largest/smallest,4),
            'max_relative_gap_percent':round(100*(largest-smallest)/smallest,2),
            'allowed_relative_gap_percent':cap,
            'within_target':100*(largest-smallest)<=cap*smallest}


def report(plan, proof, geometry_sha):
    if (not isinstance(geometry_sha,str) or not HEX.fullmatch(geometry_sha)
            or proof.get('sha256')!=geometry_sha
            or proof.get('region_readback_verified') is not True
            or proof.get('native_minecraft_decode') is not True):
        raise ValueError('Require the exact geometry checked by the official Anvil decoder')
    if (plan.get('status')!='reserve_only_not_a_built_or_playable_continent'
            or plan.get('generated_blocks')!=0 or plan.get('installed') is not False):
        raise ValueError('Territory totals must describe a reservation, not a built or played map')
    territory=plan.get('territory')
    if not isinstance(territory,dict) or set(territory)!=set(REALMS):
        raise ValueError('Require all three irregular territory masks')
    fill={}
    for realm in REALMS:
        entry=territory[realm]
        if (not isinstance(entry,dict) or type(entry.get('envelope_fill')) not in (int,float)
                or not 0<entry['envelope_fill']<1
                or entry.get('shared_chunk_edge_components')!=1):
            raise ValueError('Territory is not a reviewed non-rectangular connected mask')
        fill[realm]=entry['envelope_fill']
    areas=exact_map({r:territory[r].get('cells') for r in REALMS},REALMS,'area counts')
    routes=proof.get('home_progression_steps')
    if (not isinstance(routes,dict) or set(routes)!=set(REALMS)
            or proof.get('milestone_approaches_reachable')!=9):
        raise ValueError('Require the nine authored milestone approaches')
    routes={r:exact_map(routes[r],LEVELS,f'{r} approach counts') for r in REALMS}
    if any(not all(a<b for a,b in zip(steps,steps[1:]))
           for steps in (list(routes[r].values()) for r in REALMS)):
        raise ValueError('Milestone order must increase away from each sanctuary')
    area=range_summary(areas,25)
    route={level:range_summary({r:routes[r][level] for r in REALMS},30) for level in LEVELS}
    return {'schema':'origins/realm-route-parity/1','authored_geometry_sha256':geometry_sha,
            'reserved_territory':{**area,'envelope_fill':fill,'unit':'reserved x/z cells'},
            'authored_dry_approach':route,'approach_unit':'computed dry foot transitions',
            'within_both_targets':area['within_target'] and all(r['within_target'] for r in route.values()),
            'excludes':['full territorial buildout','real-player travel time','combat and dungeon clears',
                        'visual or artwork acceptance']}


def parse():
    p=ArgumentParser(description=__doc__)
    p.add_argument('plan',type=Path)
    p.add_argument('proof',type=Path)
    p.add_argument('geometry',type=Path)
    a=p.parse_args()
    data=report(json.loads(a.plan.read_text()),json.loads(a.proof.read_text()),digest(a.geometry))
    data['plan_sha256']=digest(a.plan)
    data['region_receipt_sha256']=digest(a.proof)
    print(json.dumps(data,indent=2))
    return 0 if data['within_both_targets'] else 1


if __name__=='__main__':
    raise SystemExit(parse())
