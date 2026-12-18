"""Plan an exact dry native-client Stormlee/Leegrass round-trip, no teleport actions."""
from argparse import ArgumentParser
from collections import deque
from hashlib import sha256
import json
from math import dist, floor
from pathlib import Path
from zipfile import ZipFile

from gustbreak_private_habitats import pin,read_region
from leegrass_native_smoke import SEVEN
from leegrass_private_habitat import REGION, REGION_SHA, STAND


def plan(path):
    pin(path.read_bytes(),SEVEN)
    with ZipFile(path) as archive:
        raw=archive.read(REGION);pin(raw,REGION_SHA)
        blocks=read_region(raw,1,0)
    home=(672,79,290);gate=(736,72,374);loom=(783,72,410)
    def support(p):
        x,y,z=p
        base=blocks.get((x,y-1,z))
        return base if base and base not in {'spruce_leaves','spruce_log','stripped_spruce_log'} and not any(
            (x,y+i,z) in blocks for i in range(3)) else None
    def step(start,end):
        if not support(start) or not support(end):raise ValueError('Unsafe exact destination')
        prev={start:None};q=deque([start])
        while q:
            p=q.popleft()
            if p==end:
                out=[]
                while p is not None:out.append(p);p=prev[p]
                return out[::-1]
            x,y,z=p
            for dx,dz in ((1,0),(0,1),(-1,0),(0,-1)):
                for dy in (0,1,-1):
                    n=(x+dx,y+dy,z+dz)
                    if n not in prev and support(n):prev[n]=p;q.append(n)
        raise ValueError('No exact bidirectional dry route')
    old=step(home,gate);new=step(gate,loom);scout=step(loom,STAND)
    def ray(spot, target):
        a=(spot[0]+.5,spot[1]+1.62,spot[2]+.5)
        b=tuple(v+.5 for v in target)
        n=round(dist(a,b)*36)
        for i in range(1,n+1):
            hit=tuple(floor(v+(w-v)*i/n) for v,w in zip(a,b,strict=True))
            if hit in blocks:return hit==target
        return False
    ornaments=[]
    for p,m in blocks.items():
        if m in {'copper_block','stripped_spruce_log','spruce_planks'} and dist(p,loom)<11 and ray(loom,p):
            ornaments.append(dict(point=p,material=m))
    ornaments.sort(key=lambda w:(dist(w['point'],loom),w['point']))
    if not ornaments:raise ValueError('No visible exact Lee Loom marker')
    coordinates=old+new[1:]+scout[1:]
    cells=[dict(feet=p,floor=support(p)) for p in coordinates]
    return dict(schema='origins/leegrass-signed-ordinary-walk/1',archive=SEVEN,region=REGION_SHA,
                native_player_tested=False,old_edges=len(old)-1,gate_to_loom_edges=len(new)-1,
                loom_to_scout_edges=len(scout)-1,gate=gate,loom=loom,stand=STAND,
                landmarkSight=ornaments[:3],course=cells)


if __name__=='__main__':
    p=ArgumentParser(description=__doc__)
    p.add_argument('terrain',type=Path)
    a=p.parse_args()
    print(json.dumps(plan(a.terrain),indent=2))
