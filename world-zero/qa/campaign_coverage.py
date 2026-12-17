"""Trace the authored milestone footprint, without certifying playable encounters."""
from argparse import ArgumentParser
import json
from pathlib import Path
import sys

ROOT=Path(__file__).resolve().parents[1]
for district in ('articuno','zapdos','moltres'):
    sys.path.insert(0,str(ROOT/district))
from shelterwood_sector import walk as articuno_walk
from galescar_shelf import walk as zapdos_walk
from stillwing_terrain import paths as moltres_walk

EXPECTED={
    'Articuno':('moraine_intake','iceglass_relay','whiteout_roost'),
    'Zapdos':('reedglass_sluice','fulgar_runworks','thunderhead_array'),
    'Moltres':('cinderline_quarry','blackglass_hoist','ashen_crown'),
}
WALKER={'Articuno':articuno_walk,'Zapdos':zapdos_walk,'Moltres':moltres_walk}


def audit_one(realm,path):
    d=json.loads(path.read_text(encoding='utf-8'))
    fn=WALKER[realm]
    points=fn(d,tuple([d['spawn'][0],d['spawn_y'],d['spawn'][1]])) if realm=='Moltres' else fn(d)
    sites=d['sites']
    report=[]
    last=None
    for level,key in zip((3,6,10),EXPECTED[realm]):
        if key not in sites:
            report.append({'level':level,'site_key':key,'geometry':'missing'})
            continue
        s=sites[key]
        if s.get('kind')!='dungeon':
            raise ValueError(f'{realm}: {key} is not authored as a dungeon')
        feet=(s['x'],s['feet_y'],s['z'])
        if feet not in points:
            raise ValueError(f'{realm}: unreachable dungeon {key} at {feet}')
        steps=points[feet]
        if last is not None and steps-last<50:
            raise ValueError(f'{realm}: {key} too close to the prior milestone ({steps-last} steps)')
        last=steps
        report.append({'level':level,'site':s['name'],'feet':feet,'shortest_walk_from_sanctuary':steps,
                       'geometry':'approach_verified','gameplay':'not_certified'})
    return {'realm':realm,'candidate_footprint':[d['width'],d['depth']],
            'reachable_foot_positions':len(points),'milestones':report}


if __name__=='__main__':
    args=ArgumentParser(description=__doc__)
    for realm in EXPECTED:
        args.add_argument('--'+realm.lower(),required=True,type=Path)
    args.add_argument('--output',type=Path)
    p=args.parse_args()
    records=[audit_one(realm,getattr(p,realm.lower())) for realm in EXPECTED]
    data={'only_checks':['geometry reachability','milestone spacing'],'player_gameplay_verified':False,'realms':records}
    raw=json.dumps(data,ensure_ascii=False,indent=2)+'\n'
    if p.output:p.output.write_text(raw,encoding='utf-8')
    else:print(raw,end='')
