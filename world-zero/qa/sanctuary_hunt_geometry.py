"""Trace dry first-hunt routes on the exact latest private native terrain."""
from argparse import ArgumentParser
from collections import defaultdict,deque
from hashlib import sha256
import json
from pathlib import Path
from zipfile import ZipFile

from build_private_reviewed_six import coords,decode,records,payload
from offline_anvil import parse_chunk

GEOMETRY='fd095768747ab27f5d3d03ed908acb0aee3e1be496d3d274ee9541fe72aadf9a'
REHEARSAL='55cde72ff9a4a9d480fd7d4d1a4bdd2f8e5e4c9927d302414ca00d41d8329453'
TRIPS={
    'articuno':('Stillwing Sanctuary','Frostpine Hollow',(-1480,-1050,-655,-324)),
    'zapdos':('Stormlee Sanctuary','Rushwater Flats',(606,1060,219,709)),
    'moltres':('Emberwell Sanctuary','Ember Scrape',(-1155,-815,493,795)),
}
DECORATIVE={'minecraft:spruce_leaves'}
DELTAS=((1,0),(-1,0),(0,1),(0,-1))


def require(ok,message):
    if not ok:raise ValueError(message)


def body(z,regions,bounds):
    a,b,c,d=bounds
    result={}
    for name,meta in regions.items():
        rx,rz=coords(name)
        if 512*rx>b or 512*(rx+1)-1<a or 512*rz>d or 512*(rz+1)-1<c:continue
        raw=z.read(name)
        require(sha256(raw).hexdigest()==meta['sha256'],'unexpected exact region '+name)
        for key,blob in records(raw).items():
            cx,cz=32*rx+key%32,32*rz+key//32
            x0,z0=16*cx,16*cz
            if x0>b or x0+15<a or z0>d or z0+15<c:continue
            if name in {'region/r.-4.-2.mca','region/r.1.1.mca','region/r.4.-2.mca'}:
                chunk=parse_chunk(payload(blob),cx,cz,persistent_spruce=True,
                                  extra_dry={'moss_block'} if name=='region/r.4.-2.mca' else ())
            else:chunk=decode(blob,cx,cz,name)
            for (x,y,z0c),m in chunk.items():
                i,j=x+x0,z0c+z0
                if a<=i<=b and c<=j<=d:result[i,y,j]=m
    return result


def floor_index(voxels):
    floors=defaultdict(set)
    for (x,y,z),m in voxels.items():
        if m not in DECORATIVE and all((x,y+k,z) not in voxels for k in (1,2,3)):
            floors[x,z].add(y+1)
    return floors


def walk(voxels,floors,origin,dest):
    require(origin[1] in floors.get(origin[::2],()) and dest[1] in floors.get(dest[::2],()),
            f'unsound signed floor {origin} or {dest}')
    parents={origin:None};pending=deque([origin])
    while pending:
        here=pending.popleft()
        if here==dest:break
        x,y,z=here
        for i,k in DELTAS:
            a,c=x+i,z+k
            for b in sorted(floors.get((a,c),())):
                there=(a,b,c)
                if there in parents or abs(b-y)>1:continue
                t=min(y,b)+2
                if (x,t,z) in voxels or (a,t,c) in voxels:continue
                parents[there]=here;pending.append(there)
    if dest not in parents:return None,parents
    result=[dest]
    while parents[result[-1]] is not None:
        result.append(parents[result[-1]])
    return result[::-1],parents


def audit(geometry,rehearsal):
    require(sha256(geometry.read_bytes()).hexdigest()==GEOMETRY,'exact expanded geometry required')
    require(sha256(rehearsal.read_bytes()).hexdigest()==REHEARSAL,'exact English signed waypoints required')
    with ZipFile(rehearsal) as z:
        signed={p['name']:p for p in json.loads(z.read('Region-Preview-Verification.json'))['waypoints']}
    reports={}
    with ZipFile(geometry) as z:
        regions=json.loads(z.read('geometry-receipt.json'))['regions']
        require(len(regions)==42,'native region inventory differs')
        for realm,(home,hunt,scope) in TRIPS.items():
            start,end=map(lambda n:tuple(signed[n]['feet']),(home,hunt))
            require(signed[home]['realm']==signed[hunt]['realm']==realm,'signed realm mismatch')
            cells=body(z,regions,scope); floor=floor_index(cells)
            outbound,searched=walk(cells,floor,start,end)
            return_,rsearched=walk(cells,floor,end,start)
            require(bool(outbound)==bool(return_),'asymmetric walk solver')
            doc={'home':home,'hunt':hunt,'homeFeet':start,'huntFeet':end,'boundsXZ':scope,
                 'graphCanConnect':bool(outbound),'nativeMovementTested':False}
            if outbound:
                require(len(outbound)==len(return_),'asymmetric shortest cost')
                doc.update(reciprocalShortestEdges=len(outbound)-1,profileRise=max(p[1] for p in outbound)-min(p[1] for p in outbound),
                           exactPathCandidate=outbound)
            else:
                nearest=min(searched,key=lambda p:sum((x-y)**2 for x,y in zip(p,end)))
                reverse=min(rsearched,key=lambda p:sum((x-y)**2 for x,y in zip(p,start)))
                doc.update(boundsLimited=True,nearestReachableFromHome=nearest,nearestReachableFromHunt=reverse)
            reports[realm]=doc
    return {'schema':'origins/private-sanctuary-first-hunt-geometry/1','geometry':GEOMETRY,
            'scope':'offline support and clearance graph, no waits or actual travel','trips':reports}


if __name__=='__main__':
    p=ArgumentParser(description=__doc__)
    p.add_argument('geometry',type=Path);p.add_argument('rehearsal',type=Path)
    a=p.parse_args();print(json.dumps(audit(a.geometry,a.rehearsal),indent=2))
