"""Plan reproducible reciprocal long hikes from the exact reviewed Anvil, not a player test."""
from argparse import ArgumentParser
from collections import defaultdict
from hashlib import sha256
from heapq import heappop, heappush
from itertools import count
import json
from pathlib import Path
import re
import sys
from zipfile import ZipFile
from zlib import decompress

from reviewed_rehearsal import PIN_FILE,classify

ROOT=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(ROOT/'platform'))
from offline_anvil import parse_chunk

ARCHIVE=(-90,76,-101)
GOALS={
    'articuno':((-222,80,-227),(-223,80,-227),(-1176,116,-502)),
    'zapdos':((223,75,-99),(224,75,-99),(672,79,290)),
    'moltres':((-147,79,301),(-148,79,301),(-896,104,673)),
}
REGION=re.compile(r'ORIGINS-Private-Rehearsal/region/r\.(-?\d+)\.(-?\d+)\.mca\Z')
STEPS=((-1,0),(1,0),(0,-1),(0,1))
AIR='minecraft:air'
FLOORS=frozenset('minecraft:'+n for n in '''andesite basalt blackstone calcite clay cobblestone
coarse_dirt cobbled_deepslate copper_block dark_oak_planks deepslate dirt grass_block granite packed_mud
podzol polished_andesite polished_basalt polished_blackstone polished_tuff prismarine quartz_block
smooth_basalt snow_block spruce_planks stone stone_bricks terracotta tuff white_terracotta
cut_copper oxidized_cut_copper exposed_cut_copper cobbled_deepslate mud_bricks'''.split())


def region_chunks(payload,rx,rz,*,decoder=parse_chunk):
    if len(payload)<8192:raise ValueError('truncated Anvil header')
    for i in range(1024):
        offset=int.from_bytes(payload[4*i:4*i+3],'big')*4096
        sectors=payload[4*i+3]
        if not offset and not sectors:continue
        if offset<8192 or not sectors or offset+sectors*4096>len(payload) or payload[offset+4]!=2:
            raise ValueError('invalid or unreviewed Anvil compression')
        length=int.from_bytes(payload[offset:offset+4],'big')
        if not 2<=length<=sectors*4096-4:raise ValueError('invalid Anvil chunk size')
        cx,cz=rx*32+i%32,rz*32+i//32
        yield cx,cz,decoder(decompress(payload[offset+5:offset+4+length]),cx,cz)


def installed_blocks(path):
    blocks={}
    with ZipFile(path) as archive:
        for member in archive.namelist():
            match=REGION.fullmatch(member)
            if not match:continue
            for cx,cz,data in region_chunks(archive.read(member),*map(int,match.groups())):
                for (x,y,z),block in data.items():
                    # Reviewed route envelope covers central/west/south/east
                    # joins and sanctuaries, not mountains beyond each home.
                    x+=16*cx;z+=16*cz
                    if -1220<=x<=710 and -550<=z<=710 and 64<=y<=140:
                        blocks[x,y,z]=block
    if not blocks:raise ValueError('no native route cells')
    return blocks


def navigator(blocks):
    feet=defaultdict(dict)
    for (x,y,z),block in blocks.items():
        if block in FLOORS and blocks.get((x,y+1,z),AIR)==AIR and blocks.get((x,y+2,z),AIR)==AIR:
            feet[x,z][y+1]=block
    def close_heads(a,b):
        x,y,z=a;u,v,w=b
        if y==v:return True
        lo,hi=(a,b) if y<v else (b,a)
        # A normal jump/step-down between the two solids in either direction:
        # reserve the third voxel over the lower takeoff and the additional
        # jump arc head cell over the higher landing.
        return (blocks.get((lo[0],lo[1]+2,lo[2]),AIR)==AIR
                and blocks.get((hi[0],hi[1]+2,hi[2]),AIR)==AIR)
    def one(p):
        x,y,z=p
        for d,(dx,dz) in enumerate(STEPS):
            u,w=x+dx,z+dz
            for v in (y,y-1,y+1):
                q=u,v,w
                if v in feet.get((u,w),{}) and close_heads(p,q):
                    yield q,d

    def route(start,target):
        if not all(p[1] in feet.get((p[0],p[2]),{}) for p in (start,target)):
            raise ValueError(f'unsafe route endpoint {start} or {target}')
        serial=count()
        head=start,-1
        distance={head:0}; prev={}
        frontier=[(0,next(serial),head)]
        while frontier:
            cost,_,state=heappop(frontier)
            if cost!=distance[state]:continue
            p,d=state
            if p==target:
                out=[]
                while state!=head:
                    out.append(state[0]);state=prev[state]
                return [start]+out[::-1]
            for q,j in one(p):
                other=q,j
                value=cost+10+min(abs(p[1]-q[1]),1)*20+(0 if d in (-1,j) else 7)
                if value<distance.get(other,float('inf')):
                    distance[other]=value;prev[other]=state
                    heappush(frontier,(value,next(serial),other))
        raise ValueError(f'no jump-safe connector from {start} to {target}')
    return feet,route


def plan(path):
    source=classify(path)
    if source['reviewed'] is None:raise ValueError('world does not match an exact reviewed private rehearsal')
    blocks=installed_blocks(path)
    if source!=classify(path):raise ValueError('archive changed during geometry read')
    feet,route=navigator(blocks)
    result={}
    for realm,anchors in GOALS.items():
        first,last,home=anchors
        before=route(ARCHIVE,first);after=route(last,home)
        if (last[1] not in feet.get((last[0],last[2]),{}) or
                abs(first[0]-last[0])+abs(first[2]-last[2])!=1 or first[1]!=last[1]):
            raise ValueError('reviewed border is not consecutive')
        positions=before+after
        if len(positions)!=len(set(positions)) or not 1050<=len(positions)<=1700:
            raise ValueError(f'connector length/loops differ: {realm} {len(positions)-1}')
        assert positions[len(before)-1:len(before)+1]==[first,last]
        rows=[(x,y,z,feet[x,z][y][10:]) for x,y,z in positions]
        result[realm]={'cells':rows,'steps':len(rows)-1,'border_step':len(before),
                       'outward_jumps':sum(b[1]>a[1] for a,b in zip(rows,rows[1:])),
                       'return_jumps':sum(b[1]<a[1] for a,b in zip(rows,rows[1:]))}
    return {'schema':'origins/archive-safe-hike-plan/1','source_archive_sha256':source['archive_sha256'],
            'geometry_sha256':json.loads(PIN_FILE.read_text())[source['reviewed']]['geometry_sha256'],'routes':result,
            'route_geometry_only':True,'player_walk_verified':False}


if __name__=='__main__':
    cli=ArgumentParser(description=__doc__)
    cli.add_argument('reviewed_archive',type=Path)
    cli.add_argument('output',type=Path)
    args=cli.parse_args()
    encoded=json.dumps(plan(args.reviewed_archive),separators=(',',':'),sort_keys=True)+'\n'
    with args.output.open('x') as output:output.write(encoded)
    print(sha256(encoded.encode()).hexdigest())
