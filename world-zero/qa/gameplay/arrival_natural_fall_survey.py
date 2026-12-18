"""Read-only conservative bounded drop search for the exact Twelve rehearsal."""
from collections import deque, Counter
from functools import lru_cache
from pathlib import Path
from argparse import ArgumentParser
import json
from arrival_home_return_columns import verify, pin, parse_chunk, payload, records, chunk_key, PINS, MARK, WORLD

R=48
MIN_DROP=25
MAX_ROAD=96
DIRECTIONS=((1,0),(0,1),(-1,0),(0,-1))
AIR='minecraft:air'
FULL=frozenset('andesite polished_andesite tuff polished_tuff tuff_bricks stone stone_bricks cracked_stone_bricks cobblestone deepslate cobbled_deepslate dirt coarse_dirt rooted_dirt grass_block gravel sand red_sand calcite basalt smooth_basalt polished_basalt blackstone polished_blackstone polished_blackstone_bricks terracotta cyan_terracotta orange_terracotta gray_terracotta mud_bricks packed_mud packed_ice snow_block spruce_planks oak_planks dark_oak_planks mangrove_planks smooth_stone bricks'.split())
def solid(b):
    return b.startswith('minecraft:') and b.split(':')[1] in FULL

def survey(block,home):
    x0,y0,z0=home
    def within(x,y,z):
        return abs(x-x0)<=R and abs(z-z0)<=R and max(-60,y0-36)<=y<=min(300,y0+65)
    def air(x,y,z):
        return block(x,y,z)==AIR
    def safe(x,y,z):
        return within(x,y,z) and solid(block(x,y-1,z)) and air(x,y,z) and air(x,y+1,z)
    if not safe(*home):
        raise ValueError('stock starting pad is not within conservative geometry')
    path={home:None}
    d={home:0}
    q=deque([home])
    candidates=[]; depth_hist=Counter()
    while q:
        p=q.popleft()
        x,y,z=p
        for dx,dz in DIRECTIONS:
            a,c=x+dx,z+dz
            # Hop up single full block, or step down by one; two verified body
            # cells plus one extra head cell before a hop. No ladders/slabs/water assumed.
            for dy in (0,1,-1):
                v=(a,y+dy,c)
                if d[p]<MAX_ROAD and v not in path and safe(*v) and (
                    dy==0 or (air(x,y+2,z) if dy==1 else air(a,y+1,c))):
                    path[v]=p;d[v]=d[p]+1;q.append(v)
            if not within(a,y,c) or not (air(a,y,c) and air(a,y+1,c)):
                continue
            drop=next((n for n in range(1,77) if not air(a,y-n,c)),None)
            if drop is None or not solid(block(a,y-drop,c)):
                continue
            depth=drop-1
            depth_hist[depth]+=1
            if depth<MIN_DROP:
                continue
            floor=y-depth
            # One cell past the first falling cell and ± one lateral: same flat
            # firm landing and entirely literal air; no reliance on fixed-speed drift.
            flight={(x+dx*t-dz*h,z+dz*t+dx*h) for t in (1,2) for h in (-1,0,1)}
            if not all(within(fx,floor,fz) and solid(block(fx,floor-1,fz))
                       and all(air(fx,fy,fz) for fy in range(floor,y+2)) for fx,fz in flight):
                continue
            if (a-x0)**2+(c-z0)**2<36 or not safe(x-dx,y,z-dz):
                continue
            candidates.append((d[p],-depth,p,(dx,dz),sorted(flight),floor))
    fresh=[]
    for n,nd,lip,heading,flight,land in sorted(candidates)[:3]:
        rev=[];ptr=lip
        while ptr is not None:
            rev.append(ptr);ptr=path[ptr]
        fresh.append(dict(edges=n,depth=-nd,lip=lip,heading=heading,walk=list(reversed(rev)),
                          landingFeetY=land,landingCells=flight))
    scaffold=[]
    # Offline fallback: cardinal walk from a dry build base. Look for rooted
    # air-only footprint and exact separate floor 10+ blocks from home.
    for p in sorted(path,key=lambda p:(d[p],p)):
        x,y,z=p
        for dx,dz in DIRECTIONS:
            def cell(t,h):return x+dx*t-dz*h,z+dz*t+dx*h
            if min((fx-x0)**2+(fz-z0)**2 for fx,fz in (cell(t,h) for t in range(6) for h in range(-1,2)))<100:
                continue
            if not all(within(fx,y,fz) and safe(fx,y,fz) and
                       all(air(fx,yy,fz) for yy in range(y,y+32)) for fx,fz in
                       (cell(t,h) for t in range(6) for h in range(-1,2))):
                continue
            ix,iz=cell(-1,0)
            if not safe(ix,y,iz):
                continue
            rev=[];ptr=p
            while ptr is not None:
                rev.append(ptr);ptr=path[ptr]
            scaffold.append(dict(base=p,heading=[dx,dz],walk=list(reversed(rev)),edges=d[p],
                 flatFloorY=y-1,feetY=y,checkedAirInclusive=[y,y+31],
                 footprint=[cell(t,h) for t in range(6) for h in range(-1,2)]))
            return dict(reached=len(path),maxObservedSolidLandingDrop=max(depth_hist,default=None),
                        candidates=fresh,scaffold=scaffold)
    return dict(reached=len(path),maxObservedSolidLandingDrop=max(depth_hist,default=None),
                candidates=fresh,scaffold=scaffold)


def scaffold_plan(block,home,w):
    x,y,z=w['base']; dx,dz=w['heading']
    back={(-1,0):'east',(1,0):'west',(0,1):'north',(0,-1):'south'}[(dx,dz)]
    def xyz(t,h,n):return x+dx*t-dz*h,y+n,z+dz*t+dx*h
    blocks={}
    def put(t,h,n,m):
        p=xyz(t,h,n)
        if p in blocks or block(*p)!=AIR or (p[0]-home[0])**2+(p[2]-home[2])**2<100:
            raise ValueError('scaffold is not an additive outside-pad edit')
        blocks[p]=m
    for n in range(26):
        put(1,0,n,'minecraft:stone_bricks')
        put(0,0,n,'minecraft:ladder[facing='+back+',waterlogged=false]')
    for t,h in ((1,-1),(1,1),(2,-1),(2,0),(2,1)):
        put(t,h,25,'minecraft:stone_bricks')
    landing=[xyz(t,h,0) for t in (3,4,5) for h in (-1,0,1)]
    for px,py,pz in landing:
        if not solid(block(px,py-1,pz)) or any(
            block(px,yy,pz)!=AIR or (px,yy,pz) in blocks for yy in range(py,py+29)
        ):
            raise ValueError('closed signed fall or invalid landing material')
    return dict(additions=[[*p,m] for p,m in sorted(blocks.items())],ladderFacing=back,topFeet=xyz(0,0,26),
                upperDeckCenters=[xyz(1,0,26),xyz(2,0,26)],fallDirection=[dx,dz],
                minDrop=26,landingCells=landing,minLandingHorizontalOffsetSquared=min(
                    (px-home[0])**2+(pz-home[2])**2 for px,_,pz in landing),
                noWorldOrPackFilesWritten=True)

def main(root):
    proof=verify(root)
    marker=json.loads(pin(root/'Waterworks-Twelve-Fields.json',MARK))
    @lru_cache(maxsize=24)
    def region(rx,rz):
        reg=f'region/r.{rx}.{rz}.mca'
        sh=marker['regions'].get(reg)
        return records(pin(root/WORLD/reg,sh)) if sh else {}
    @lru_cache(maxsize=420)
    def chunk(cx,cz):
        record=region(cx//32,cz//32).get(chunk_key(cx,cz))
        return parse_chunk(payload(record),cx,cz) if record else None
    def block(x,y,z):
        b=chunk(x//16,z//16)
        return b.get((x%16,y,z%16),AIR) if b is not None else 'unknown'
    worlds={r:survey(block,h) for r,(h,_) in PINS.items()}
    for realm,e in worlds.items():
        if not e['candidates'] and e['scaffold']:
            e['scaffold'][0]['candidateOnly']=scaffold_plan(block,PINS[realm][0],e['scaffold'][0])
    return dict(geometry=proof['geometrySha256'], radius=R,maxWalkEdges=MAX_ROAD, minDrop=MIN_DROP,
                worlds=worlds,gameplayVerified=False)
if __name__=='__main__':
    p=ArgumentParser(description=__doc__);p.add_argument('root',type=Path)
    print(json.dumps(main(p.parse_args().root),indent=2))
