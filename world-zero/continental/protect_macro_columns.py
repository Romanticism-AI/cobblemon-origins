"""Collect exact reviewed horizontal projections of original native guard cells.
No protected air column can become new macro terrain, even if currently empty.
"""
from argparse import ArgumentParser
from pathlib import Path
import json,sys
W=Path(__file__).resolve().parents[1];sys.path[:0]=[str(W/p) for p in ('','continental','qa','platform','zapdos','moltres','wildlife/renewable_population','articuno','economy')]
import verify_rimewood_pool_global as slots
from verify_early_nursery_world_combined import PROVIDER,SURVEY,LAYOUT
from verify_broad_corridor_landforms import SIGNED,h,need
BASE='3a2d1b8e4192121a1d121a8d27169aef06af604a35e7d5f43096cc4795ab7434'
DUNGEON='3ec7b4194443e26b63fb5ece6a913b072b10ee1ea5b49a3f30a5f35c9cc44d7a'
def collect(base,coverage,legacy,old_policy,provider,survey,layout,dungeons,signed,sources):
    need(tuple(h(p.read_bytes()) for p in (base,provider,survey,layout,dungeons,signed))==(BASE,PROVIDER,SURVEY,LAYOUT,DUNGEON,SIGNED),'wrong exact macro guard sources')
    raw=set();orig=slots.row
    def row(old,new,source_name,site_name,family,species,realm,level,bed,observer,cells):
        raw.update(cells)
        return orig(old,new,source_name,site_name,family,species,realm,level,bed,observer,cells)
    try:slots.row=row;found,_,count=slots.proof_slots(base,coverage,legacy,old_policy,sources)
    finally:slots.row=orig
    need(count==len(raw)==19141 and len(found)==72,'macro habitat guard census differs')
    guards={'habitat':{(x,z) for x,y,z in raw},'provider':set(),'nursery':set(),'dungeon':set(),'waypoint':set()}
    for _,_,x,y,z,m in json.loads(provider.read_bytes())['exactPhysicalStates']:guards['provider'].add((x,z))
    for r in json.loads(survey.read_bytes())['realms'].values():
        for x,y,z in r['route']:guards['nursery'].add((x,z))
        for n in r['nodes']:
            for k in ('host','stance'):
                x,y,z=n[k];guards['nursery'].add((x,z))
    for n in json.loads(layout.read_bytes())['nodes']:
        for v in n['states']:x,y,z=v['at'];guards['nursery'].add((x,z))
        for x,y,z in n['rayAirCells']:guards['nursery'].add((x,z))
    for rows in json.loads(dungeons.read_bytes()).values():guards['dungeon'].update(tuple(p) for p in rows)
    need(len(guards['dungeon'])==931,'dungeon projected guard census differs')
    for w in json.loads(signed.read_bytes())['candidateWaypoints']:
        x,y,z=w['feet'];guards['waypoint'].add((x,z))
    union=set().union(*guards.values());return {'schema':'origins/macro-protected-horizontal-columns/1','base':BASE,'rawHabitatCells':count,'protectedDungeons':DUNGEON,'byCategory':{k:len(v) for k,v in guards.items()},'uniqueColumns':len(union),'columns':sorted(union),'runtimeActivated':False}
if __name__=='__main__':
    p=ArgumentParser(description=__doc__)
    for k in ('base','coverage','legacy','old_policy','provider','survey','layout','dungeons','signed'):p.add_argument(k,type=Path)
    p.add_argument('sources',type=Path,nargs=7);print(json.dumps(collect(**vars(p.parse_args())),sort_keys=True,separators=(',',':')))
