"""Verify three exact native architectural two-seat contact candidates.
The actual egg models/guardian entities are not created or approved.
"""
from argparse import ArgumentParser
from fractions import Fraction as F
from functools import lru_cache
from itertools import product
from math import floor,dist
from pathlib import Path
from zipfile import ZipFile
import sys,json
ROOT=Path(__file__).resolve().parents[2]
sys.path[:0]=[str(ROOT/'encounters'),str(ROOT/'continental'),str(ROOT/'platform')]
from stage33_egg_contacts import CONTACTS,CONTACTS_SHA,CONTACT_GEOMETRY_SHA,canonical
from stage33_return_routes import ROUTES,GEOMETRY_PROOF_SHA
from verify_stage33_return_geometry import COMPARISON,digest,require
from check_stage33_guardian_witnesses import GEOMETRY,STAGE,PACKSET,PREFIX
from galespine_lee_spall import records,payload,chunk_key
from offline_anvil import parse_chunk,WETLAND_PLANTS,COOK_PLANTS
from rimecross_valley import floors
from verify_capstone_return_routes import find_path

def ray(a,b,at):
    """Exact rational voxel interval traversal to centre of target,
    omitting zero-length grazes. Native first-block raycast remains required."""
    cuts={F(0),F(1)}
    for u,v in zip(a,b):
        if u==v:continue
        for q in range(floor(min(u,v))+1,floor(max(u,v))+1):
            t=(q-u)/(v-u)
            if 0<t<1:cuts.add(t)
    ts=sorted(cuts);cells=[]
    for start,stop in zip(ts,ts[1:]):
        t=(start+stop)/2;p=tuple(floor(u+(v-u)*t) for u,v in zip(a,b))
        cells.append(p)
        if at(p)!='air':return p,cells
    return None,cells

def verify(archive):
    pin=digest(archive.read_bytes());require(pin in (GEOMETRY,STAGE),'exact Stage33 source required')
    prefix=PREFIX if pin==STAGE else ''
    p=Path(__file__).with_name('stage33-guardian-witness-comparison.json');raw=p.read_bytes()
    require(digest(raw)==COMPARISON,'changed exact Stage33 region inventory');regions=json.loads(raw)['stageRegions']
    route_raw=Path(__file__).with_name('stage33-native-return-geometry.json').read_bytes()
    require(digest(route_raw)==GEOMETRY_PROOF_SHA,'changed exact egress proof')
    rows=[]
    with ZipFile(archive) as z:
        require(len(z.namelist())==len(set(z.namelist())),'duplicate archive member')
        for site,(target,adjacent,pads) in CONTACTS.items():
            tx,ty,tz,m=target;first=ROUTES[site][1][0][:3]
            rc=tx//512,tz//512;name=f'region/r.{rc[0]}.{rc[1]}.mca';raw=z.read(prefix+name)
            require(digest(raw)==regions[name],'wrong exact ritual region')
            packets=records(raw)
            @lru_cache(None)
            def chunk(cx,cz):
                if (cx//32,cz//32)!=rc:return None
                packet=packets.get(chunk_key(cx,cz))
                return parse_chunk(payload(packet),cx,cz,extra_dry={'moss_block'},persistent_spruce=True,wetland_plants=True,
                    cook_plants=True,commercial_shelf=True,stormfern_hosts=True,meltwater_sources=True) if packet else None
            def at(p):
                x,y,z=p;c=chunk(x//16,z//16)
                return c.get((x%16,y,z%16),'minecraft:air').removeprefix('minecraft:') if c is not None else None
            require(at(target[:3])==m and all(at(q[:3])==q[3] for q in adjacent),'changed exact architectural contact')
            require(len(set(p[:3] for p in pads))==2 and dist(pads[0][:3],pads[1][:3])>=2,'aliased personal pad')
            cells={target[:3]:m,**{q[:3]:q[3] for q in adjacent}}
            loaded=set();raycells=set();maximum=0
            for x,y,zz,support in pads:
                require(at((x,y-1,zz))==support and at((x,y,zz))==at((x,y+1,zz))=='air','changed exact ritual pad')
                cells.update({(x,y-1,zz):support,(x,y,zz):'air',(x,y+1,zz):'air'})
                for cx in range((x-5)//16,(x+5)//16+1):
                    for cz in range((zz-5)//16,(zz+5)//16+1):
                        require(chunk(cx,cz) is not None,'unknown native ray envelope');loaded.add((cx,cz))
                for dx,dz,dy in product((F(-3,10),F(0),F(3,10)),(F(-3,10),F(0),F(3,10)),(F(-3,40),F(0),F(3,40))):
                    a=(x+F(1,2)+dx,y+F(162,100)+dy,zz+F(1,2)+dz);b=tuple(q+F(1,2) for q in target[:3])
                    d=dist(a,b);maximum=max(maximum,d)
                    hit,seen=ray(a,b,at);require(d<=4.25 and hit==target[:3],'native geometric first hit blocked')
                    raycells.update(seen)
            # Reciprocal dry paths through the actual local authored terrain,
            # not the ray proof or a teleport. Conservative non-support flora.
            xs=[tx,first[0],*(q[0] for q in pads)];zs=[tz,first[2],*(q[2] for q in pads)]
            blocks={};forbid={v.removeprefix('minecraft:') for v in WETLAND_PLANTS|COOK_PLANTS}|{'water','spruce_leaves'}
            for cx in range((min(xs)-16)//16,(max(xs)+16)//16+1):
                for cz in range((min(zs)-16)//16,(max(zs)+16)//16+1):
                    c=chunk(cx,cz)
                    if c is None:continue
                    for (lx,y,lz),v in c.items():
                        m=v.removeprefix('minecraft:');blocks[cx*16+lx,y,cz*16+lz]='spruce_leaves' if m in forbid else m
            f=floors(blocks);paths=[find_path(blocks,f,q[:3],first) for q in pads]
            rows.append(dict(site=site,region=name,regionSha256=regions[name],target=list(target),adjacent=[list(q) for q in adjacent],pads=[list(q) for q in pads],
                checkedNativeCells=len(cells),nativeRayWitnessCells=len(raycells),positiveCentreRays=54,maxCentreDistance=round(maximum,6),loadedRayChunks=[list(q) for q in sorted(loaded)],
                reciprocalDryEdgesToEgress=[len(l)-1 for l in paths],geometryOnly=True))
    require(len(rows)==3 and sum(x['positiveCentreRays'] for x in rows)==162,'incomplete proof')
    return dict(schema='origins/stage33-capstone-architectural-contact-review/1',stageArchiveSha256=STAGE,mapGeometrySha256=GEOMETRY,
        stagePacksetSha256=PACKSET,returnGeometryProofSha256=GEOMETRY_PROOF_SHA,contactCatalogSha256=CONTACTS_SHA,
        rows=rows,eggModelInstalled=False,guardianApproved=False,activation=False,approval=False)

if __name__=='__main__':
    p=ArgumentParser(description=__doc__);p.add_argument('archive',type=Path);p.add_argument('--out',type=Path,required=True);a=p.parse_args()
    result=verify(a.archive);data=canonical(result)+b'\n'
    require(digest(data)==CONTACT_GEOMETRY_SHA,'changed exact capstone contact proof')
    with a.out.open('xb') as f:f.write(data)
    print(digest(data));print([(r['site'],r['reciprocalDryEdgesToEgress']) for r in result['rows']])
