"""Survey a starter-only Emberwell dry apron reserve, no terrain authoring or activation."""
import argparse
from collections import deque
from gzip import decompress
from io import BytesIO
import json
from pathlib import Path
from zipfile import ZipFile
from stage_private_three_broad_fabric import GEO,reader
from compose_private_three_broad_fields import MASK,parse_masks,read,strict,req

PAD=(-896,104,673)
CONTACTS=((-913,98,704),(-925,100,728))
WINDOW=(-1042,-914,685,776)
ADJ=((1,0),(-1,0),(0,1),(0,-1))
def neighbors(x,z):return ((x+a,z+b) for a,b in ADJ)

def breadth(start,available):
    dist={start:0};q=deque([start])
    while q:
        p=q.popleft()
        for n in available(p):
            if n not in dist:
                dist[n]=dist[p]+1;q.append(n)
    return dist

def survey(terrain,mask):
    m=parse_masks(strict(decompress(read(mask,MASK,'exact realm mask'))))['moltres']
    with ZipFile(BytesIO(read(terrain,GEO,'exact broad terrain'))) as z:
        b=reader(z.read)
        from galespine_lee_spall import records,payload
        from offline_anvil import parse_chunk
        # Decode the full height range of every native section in the selected sector.
        occupied=set()
        floors={}
        x0,x1,z0,z1=WINDOW
        for rx in range((x0-10)//512, -810//512+1):
            for rz in range(570//512,(z1+10)//512+1):
                region=f'region/r.{rx}.{rz}.mca'
                for key,pkt in records(z.read(region)).items():
                    cx,cz=rx*32+key%32,rz*32+key//32
                    if not (x0-26<=cx*16<=-800 and 550<=cz*16<=z1+22):continue
                    for (x,y,z_),v in parse_chunk(payload(pkt),cx,cz,extra_dry={'moss_block'},persistent_spruce=True).items():
                        p=(cx*16+x,cz*16+z_);occupied.add(p)
                        floors[p]=max(floors.get(p,-65),y+1)
        def passable(p):
            x,y,z=p
            for a,c in neighbors(x,z):
                h=floors.get((a,c))
                if h is not None and abs(h-y)<=1 and b(x,max(y,h)+1,z)==b(a,max(y,h)+1,c)=='minecraft:air':
                    yield (a,h,c)
        distances=breadth(PAD,passable)
        req(all(p in distances for p in CONTACTS),'old Emberwell road contacts not reachable')
        old_cost=breadth(CONTACTS[0],passable)[CONTACTS[1]]
        def in_mask(p):
            x,z=p
            return bool(m.get((x//16,z//16),(0,)*16)[z%16]&(1<<(x%16)))
        mouths=((-914,704),(-926,728))
        allowed=set()
        for x in range(x0,x1+1):
            for z in range(z0,z1+1):
                p=(x,z)
                if p in occupied or not in_mask(p):continue
                seams=set(neighbors(x,z))&occupied
                if seams and not any(abs(x-a)+abs(z-c)<=2 for a,c in mouths):continue
                allowed.add(p)
        req(set(mouths)<=allowed,'both exact mouths must remain empty and in assigned mask')
        footprint=breadth(mouths[0],lambda q:(p for p in neighbors(*q) if p in allowed))
        req(mouths[1] in footprint,'same vacant owned reserve must join both contacts')
        # Capacity envelope only. Future authored lower trail must not shorten the old route.
        shell=sorted({n for p in footprint for n in neighbors(*p) if n in occupied})
        return dict(schema='origins/cinderseed-apron-siting-only/1',geom=GEO,mask=MASK,
                    realm='moltres',plannedName='Cinderseed Apron',readOnly=True,terrainChanged=False,activated=False,
                    reservedEmptyColumns=len(footprint),windowXZ=list(WINDOW),floor3Air=[
                      {'contact':list(p),'fromEmberwellEdges':distances[p],
                       'floor':b(p[0],p[1]-1,p[2]),'headspace': [b(p[0],p[1]+i,p[2]) for i in range(3)]}
                      for p in CONTACTS],oldRoadEdges=old_cost,minimumNewConnectionPlanarEdges=footprint[mouths[1]]+2,
                    exactMouths=[list(p) for p in mouths],candidateOldSeamColumns=shell,verticalGradeProven=False,walkProven=False,
                    suggestedLevelTwoActivity='read sheltered root benches; gather Cinder Thyme for a first Cook smoke-salt broth; no resource placed')
if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('terrain',type=Path);p.add_argument('mask',type=Path)
    print(json.dumps(survey(**vars(p.parse_args())),indent=2,sort_keys=True))
