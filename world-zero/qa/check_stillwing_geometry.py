"""Audit physical Stillwing Sanctuary arrival voxels; never certifies Minecraft runtime."""
import argparse
from collections import deque
import json
from pathlib import Path

AIR={'air','cave_air','void_air'}
SAFE_FLOOR={'stone','tuff','andesite','polished_andesite','cobblestone','gravel','grass_block','dirt',
            'coarse_dirt','podzol','snow_block','spruce_planks','stripped_spruce_log','stone_bricks',
            'mossy_stone_bricks','calcite','smooth_stone','cobbled_deepslate','deepslate_bricks',
            'oxidized_copper','packed_mud','mud_bricks','packed_ice','blue_ice','dirt_path','moss_block'}
def base_id(b):
    return b.split('[',1)[0].removeprefix('minecraft:')

def audit(data, spawn, bounds, checkpoints, *, route_bounds=None):
    layers={(x,y,z):base_id(b) for x,y,z,b in data['blocks']}
    terrain=data['terrain']
    w,d=data['width'],data['depth']
    assert len(terrain)==d and all(len(row)==w for row in terrain)
    def voxel(x,y,z):
        if not (0<=x<w and 0<=z<d) or y<data['base_y']:return 'void'
        if (x,y,z) in layers:return layers[x,y,z]
        h,block,water=terrain[z][x]
        if y<h:return 'stone'
        if y==h:return base_id(block)
        return 'water' if water is not None and y<=water else 'air'
    def standing(x,y,z,headroom=2):
        return voxel(x,y-1,z) in SAFE_FLOOR and all(voxel(x,y+k,z) in AIR for k in range(headroom))
    sx,sy,sz=spawn
    assert tuple(data['spawn']) in ((sx,sz),(sx,sy,sz)) and data.get('spawn_y',sy)==sy, 'Export spawn differs from contract'
    for x in range(sx-2,sx+3):
        for z in range(sz-2,sz+3):
            assert standing(x,sy,z,3),f'Unsafe or obstructed spawn pad at {x,sy,z}'
    x0,z0,x1,z1=bounds
    assert x0<=sx<=x1 and z0<=sz<=z1
    def component(start, box, max_delta=1):
        ax,az,bx,bz=box
        seen={start}; q=deque([start])
        while q:
            x,y,z=q.popleft()
            for u,v in ((x+1,z),(x-1,z),(x,z+1),(x,z-1)):
                if not (ax<=u<=bx and az<=v<=bz):continue
                for delta in range(-max_delta,max_delta+1):
                    f=y+delta
                    # A rising edge also clears the old column at the next head height.
                    if delta==1 and voxel(x,y+2,z) not in AIR:continue
                    if delta==-1 and voxel(u,y+1,v) not in AIR:continue
                    p=(u,f,v)
                    if p not in seen and standing(*p):seen.add(p);q.append(p)
        return seen
    safe=component(spawn,bounds)
    assert len(safe)>=25,'Protected court does not contain the safe arrival pad'
    if route_bounds is None:
        route_bounds=(max(1,x0-75),max(1,z0-30),min(w-2,x1+30),min(d-2,z1+110))
    rx0,rz0,rx1,rz1=route_bounds
    assert 0<=rx0<=sx<=rx1<w and 0<=rz0<=sz<=rz1<d, 'Route bounds must contain spawn and stay on the map'
    ext=component(spawn,route_bounds)
    for label,xyz in checkpoints:
        assert xyz in ext, f'Unreachable no-jump checkpoint {label}: {xyz}'
    return len(safe),len(ext)

def parse_xyz(string):return tuple(map(int,string.split(',')))
if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('world',type=Path)
    p.add_argument('--spawn',default=(158,112,116),type=parse_xyz)
    p.add_argument('--court',default=(143,96,175,130),type=parse_xyz)
    p.add_argument('--route-bounds',type=parse_xyz,help='xmin,zmin,xmax,zmax; optionally include adjoining regions')
    p.add_argument('--checkpoint',action='append',default=[],help='English name=x,y,z (feet)')
    a=p.parse_args()
    cp=[(name,parse_xyz(coordinates)) for name,coordinates in (v.split('=',1) for v in a.checkpoint)]
    n,m=audit(json.loads(a.world.read_text(encoding='utf8')),a.spawn,a.court,cp,route_bounds=a.route_bounds)
    print(f'PASS voxel audit only: 25 flat dry spawn cells, {n} connected court cells, {m} route cells, {len(cp)} requested exits. Minecraft runtime NOT checked.')
