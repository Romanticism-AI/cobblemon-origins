"""Ground-traversability diagnostic for authored blocks; not a Minecraft physics simulation."""
from collections import deque
import argparse
import json
from pathlib import Path

from export_minecraft import AIR, WATER, SUPPORT_EXCEPTIONS, read_plan

PASS = AIR | {'minecraft:short_grass','minecraft:tall_grass','minecraft:fern','minecraft:sugar_cane',
              'minecraft:torch','minecraft:wall_torch','minecraft:snow'}

def report(plan):
    def at(x,y,z):
        if (x,y,z) in plan.overlays:
            return plan.overlays[x,y,z].split('[')[0]
        top,surface,water=plan.terrain[z][x]
        if y<plan.base_y: return 'minecraft:air'
        if y<top: return 'minecraft:stone'
        if y==top: return surface.split('[')[0]
        if water is not None and y<=water: return WATER
        return 'minecraft:air'
    ymax=max(max(top for top,*_ in row) for row in plan.terrain)
    ymax=max(ymax,max((y for _,y,_ in plan.overlays),default=ymax))+1
    positions=set()
    for z in range(plan.depth):
        for x in range(plan.width):
            for y in range(plan.base_y+1,ymax+1):
                solid=at(x,y-1,z)
                if solid not in SUPPORT_EXCEPTIONS and solid not in PASS and at(x,y,z) in PASS and at(x,y+1,z) in PASS:
                    positions.add((x,y,z))
    reached={plan.spawn}
    frontier=deque([plan.spawn])
    while frontier:
        x,y,z=frontier.popleft()
        for u,v in ((x-1,z),(x+1,z),(x,z-1),(x,z+1)):
            for h in (y-1,y,y+1):
                dst=(u,h,v)
                if dst in positions and dst not in reached:
                    if h>y and at(x,h+1,z) not in PASS: continue
                    if h<y and at(u,y+1,v) not in PASS: continue
                    reached.add(dst)
                    frontier.append(dst)
    results={}
    for identifier,site in sorted(plan.sites.items()):
        x,z=site['x'],site['z']
        at_site=sorted((p for p in reached if (p[0],p[2])==(x,z)),key=lambda p:p[1])
        nearest=None if not reached else min(reached,key=lambda p:((p[0]-x)**2+(p[2]-z)**2,p))
        results[identifier]={'name':site['name'],'exact_foot_positions':at_site,
             'min_horizontal_distance':round(((nearest[0]-x)**2+(nearest[2]-z)**2)**.5,2) if nearest else None,
             'nearest_reachable':nearest}
    return {'method':'Conservative block-grid walk, cardinal moves, feet/head clear, y step −1…+1',
            'spawn':plan.spawn,'walkable_voxels':len(positions),'reachable_voxels':len(reached),'sites':results,
            'limits':'Conservative; no swim, parkour, ladders, mobs, or verification of client rendering.'}

if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('authored_geometry',type=Path)
    parser.add_argument('--include-return-deck',action='store_true')
    args=parser.parse_args()
    print(json.dumps(report(read_plan(json.loads(args.authored_geometry.read_text(encoding='utf-8')),
                                      include_return_deck=args.include_return_deck)),ensure_ascii=False,indent=2))
