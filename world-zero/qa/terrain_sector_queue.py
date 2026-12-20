"""Exact terrain edge audit: select broad authoring sectors, never a generated map."""
from argparse import ArgumentParser
from collections import Counter,defaultdict
from functools import partial
from hashlib import sha256
from pathlib import Path
from zipfile import ZipFile
import json

import realm_footprint as foot

SECTOR=128
DIRECTIONS=((1,0),(-1,0),(0,1),(0,-1))

def sector(x,z):return x//SECTOR,z//SECTOR

def candidate_rows(reserve,authored,edges):
    result=[]
    for realm in foot.REALMS:
        keys={k[1:] for k,v in reserve.items() if k[0]==realm and v>=SECTOR*SECTOR//2}
        candidates=[]
        for sx,sz in keys:
            key=(realm,sx,sz);area=reserve[key];built=authored[key];unbuilt=area-built
            if not (edges[key]>0 and unbuilt>=area//2):continue
            nearby=sum(authored[(realm,sx+dx,sz+dz)] for dx,dz in DIRECTIONS)
            # Edge exposure directly borders unfinished reserve. Prefer large
            # missing area at real contacts, then existing nearby terrain.
            score=edges[key]*unbuilt
            candidates.append(dict(sector=[sx,sz],boundsXZ=[sx*SECTOR,sz*SECTOR,(sx+1)*SECTOR-1,(sz+1)*SECTOR-1],
                reservedColumns=area,authoredColumns=built,unbuiltColumns=unbuilt,
                exposedAdjacentCells=edges[key],neighborAuthoredColumns=nearby,priority=score))
        candidates.sort(key=lambda row:(-row['priority'],-row['neighborAuthoredColumns'],row['sector']))
        result.append({'realm':realm,'prioritySectors':candidates[:16]})
    return result

def audit(archive,mask):
    exact,_=foot.source_identity(archive,False,True)
    masks,totals=foot.owners(foot.bounded_read(mask))
    reserves=Counter()
    for (cx,cz),realms in masks.items():
        sx,sz=sector(cx*16,cz*16)
        for realm,rows in realms.items():reserves[(realm,sx,sz)]+=sum(r.bit_count() for r in rows)
    def owner(x,z):
        chunk=(x//16,z//16)
        bit=1<<(x%16)
        for realm,rows in masks.get(chunk,{}).items():
            if rows[z%16]&bit:return realm
        return None
    columns=set();authored=Counter();occupied=set()
    decoder=partial(foot.parse_chunk,persistent_spruce=True,extra_dry={'moss_block'})
    with ZipFile(archive) as z:
        for name in z.namelist():
            matched=foot.GEOMETRY_REGION.fullmatch(name)
            if not matched:continue
            for cx,cz,data in foot.region_chunks(z.read(name),*map(int,matched.groups()),decoder=decoder):
                if (cx,cz) in occupied:raise ValueError('duplicate native chunk')
                occupied.add((cx,cz))
                used,_=foot.chunk_measures(data,masks.get((cx,cz),{}))
                for (x,v),realm in used.items():
                    world=(cx*16+x,cz*16+v)
                    columns.add(world)
                    if realm!=foot.OUTSIDE:authored[(realm,*sector(*world))]+=1
    edges=Counter()
    for x,z in columns:
        realm=owner(x,z)
        if realm is None:continue
        for dx,dz in DIRECTIONS:
            q=(x+dx,z+dz)
            if q not in columns and owner(*q)==realm:
                edges[(realm,*sector(*q))]+=1
    if exact!=foot.source_identity(archive,False,True)[0]:raise ValueError('source changed during audit')
    fields=[]
    for r in foot.REALMS:
        area=sum(v for (realm,*_),v in reserves.items() if realm==r)
        built=sum(v for (realm,*_),v in authored.items() if realm==r)
        if area!=totals[r] or not 0<built<area:raise ValueError('reserve accounting drift')
        fields.append(dict(realm=r,reservedColumns=area,authoredColumns=built,fractionAuthored=built/area))
    return {'schema':'origins/terrain-sector-planning/1','geometrySHA256':exact,
            'maskSHA256':foot.MASK,'sectorSizeForAuthoringOnly':SECTOR,'nativeChunks':len(occupied),
            'fields':fields,'sectorPriority':candidate_rows(reserves,authored,edges),
            'selectionMeaning':'authoring batches, not square world borders or new gameplay zones',
            'terrainCreated':False,'clientVisualVerified':False}

if __name__=='__main__':
    p=ArgumentParser(description=__doc__);p.add_argument('archive',type=Path);p.add_argument('mask',type=Path);p.add_argument('out',type=Path)
    a=p.parse_args()
    with a.out.open('x') as f:json.dump(audit(a.archive,a.mask),f,indent=2);f.write('\n')
