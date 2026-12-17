"""Stormlee to Reedglass: dormant sparse continental route off the Lockbank proof."""
import argparse
from collections import defaultdict
import gzip
import json
from math import hypot,sin
from pathlib import Path

import continental as geography
import freight_and_outwash as old
from moraine_approach import through_surface
from moraine_seam import cross,ease

START=(672,78,336)
END=(1568,65,672)
IN=(1286,69,294)
OUT=(1534,69,287)
IN_OLD=(1287,69,294)
OUT_OLD=(1533,69,287)
APPROACH=(START,(706,77,358),(728,76,396),(715,75,416),(729,74,452),
 (758,73,481),(763,72,532),(796,72,554),(806,72,605),(847,72,626),
 (889,71,615),(920,71,634),(958,71,625),(1004,70,658),(1040,69,674),
 (1075,69,672),(1093,69,639),(1112,68,631),(1106,68,608),(1115,68,569),
 (1144,67,544),(1155,67,502),(1187,67,459),(1212,68,439),(1199,68,413),
 (1210,68,367),(1220,69,325),(1244,69,303),(1270,69,301),IN)
DEPARTURE=(OUT,(1552,69,301),(1558,69,351),(1566,68,381),(1571,68,421),
 (1555,68,452),(1564,67,489),(1593,67,519),(1599,66,549),(1580,66,583),
 (1588,66,632),(1602,65,661),END)
SIDE=((1004,70,658),(1012,72,631),(1042,73,616),(1074,72,615),(1091,70,630),(1093,69,639))
FERRY=((1571,68,421),(1591,68,422),(1602,67,429),(1607,67,437))


def surfaces(voxels):
    t={}
    for x,y,z in voxels:t[x,z]=max(y,t.get((x,z),y))
    return t


def build_terrain():
    base,water,oldpath,oldside,*_=old.zapdos()
    prev=surfaces(base)
    reserved=set(prev)|{(x,z) for x,y,z in water}
    inbound,outbound=cross(APPROACH),cross(DEPARTURE)
    spur,ferry=cross(SIDE),cross(FERRY)
    main={**inbound,**through_surface(prev,IN_OLD,old.ZAP_PATH[0]),**oldpath,
          **through_surface(prev,old.ZAP_PATH[-1],OUT_OLD),**outbound}
    paths=(inbound,outbound,spur,ferry)
    candidates={}
    for band,path in enumerate(paths):
        for (x,z),y in path.items():
            for u in range(x-15,x+16):
                for v in range(z-15,z+16):
                    if (u,v) in reserved:continue
                    d=hypot(u-x,v-z)
                    if d>13+3*sin(x*.043+z*.069)+1.8*sin(x*.23-z*.084):continue
                    rank=(d,band,y,x,z)
                    if (u,v) not in candidates or rank<candidates[u,v]:candidates[u,v]=rank
    lane={**inbound,**outbound,**spur,**ferry}
    cells={};tops={}
    for (x,z),(d,band,y,u,v) in candidates.items():
        # Positive slope on the lee side of the west-bank levee; floodwash
        # side has a fast drop and broad, low shelves, not Articuno's notch.
        side=x-u-.39*(z-v)
        if z<440 and x>1500:side=-side
        if band==2:
            rise=-6 if side<0 else -2
        elif band==3:
            rise=2 if side<0 else -5
        else:
            rise=4.6 if side<0 else -3.8
        mound=1.35*sin(x*.127+z*.17)*ease((d-2)/7)
        top=round(y-1+rise*ease((d-1.65)/8)+mound)
        if (x,z) in lane:top=lane[x,z]-1
        tops[x,z]=top
        levee=(780<x<900 and z>588) or (1070<x<1150 and 550<z<681) or (1510<x<1605 and 390<z<660)
        foot=('polished_tuff' if levee else 'andesite') if d<1.4 else ('clay' if side>=2 and rise<0 else 'tuff')
        if d>6 and sin((x+z*.41)*.14)>.56 and rise>0:foot='basalt'
        for h in range(top-6,top+1):
            cells[x,h,z]=foot if h==top else ('andesite' if h==top-1 else 'stone')
    # Exposed cut in the levee bank marks freight entry turns. Banks never create water.
    for x,z in [(821,613),(894,619),(1063,677),(1132,557),(1566,413),(1597,552)]:
        for u,v in [(x,z),(x+1,z),(x+1,z+1),(x-1,z+1)]:
            if (u,v) not in tops or (u,v) in lane:continue
            y=tops[u,v]
            for h in (y+1,y+2):cells[u,h,v]='basalt' if (u+v)%3 else 'andesite'
    # Remains of landing spars: no extra water placements are manufactured.
    for x,z in [(1603,434),(1606,432),(1609,436),(1610,438)]:
        if (x,z) not in tops or (x,z) in lane:continue
        y=tops[x,z]
        for h in (y+1,y+2):cells[x,h,z]='dark_oak_planks'
    if reserved&{(x,z) for x,y,z in cells}:raise ValueError('Would change Lockbank terrain or retained water')
    return base,water,cells,main,(spur,ferry,oldside)


def divide(cells,main):
    chain=[];d=0;last=None
    for x,z in main:
        if last:d+=hypot(x-last[0],z-last[1])
        chain.append((x,z,d));last=x,z
    ids={}
    for cx,cz in {(x//16,z//16) for x,y,z in cells}:
        z,x=cz*16+7.5,cx*16+7.5
        along=min((hypot(x-a,z-b),d) for a,b,d in chain)[1]
        ids[cx,cz]='freight_'+str(int(along//190)+1).zfill(2)
    out={}
    for (x,y,z),v in cells.items():out.setdefault(ids[x//16,z//16],{})[x,y,z]=v
    return dict(sorted(out.items()))


def prove():
    dry,wet,new,main,loops=build_terrain()
    connected=old.vox_walk({**dry,**wet,**new},START)
    for k in (main,*loops):
        missing=[(x,y,z) for (x,z),y in k.items() if (x,y,z) not in connected]
        if missing:raise ValueError(('Disconnected exact route',len(missing),missing[:15]))
    jobs=divide(new,main)
    for n,b in jobs.items():
        if len(b)>90_000:raise ValueError(('Too large for bounded freight job',n,len(b)))
    return dict(name='Stormlee to Reedglass',status='complete_macro_geometry_not_installed',realm='zapdos',
        start=START,end=END,model_walk_s=411.8,model_track_blocks=1693,physical_steps=connected[END],
        walk_at_reference_s=round(connected[END]/geography.PACE,1),walkable_feet=len(connected),
        original_lockbank_dry_voxels=len(dry),original_retained_water_preview_voxels=len(wet),new_dry_voxels=len(new),
        shore_overlook=list(FERRY[-1]),shore_overlook_steps=connected[FERRY[-1]],raised_bypass_from=list(SIDE[0]),raised_bypass_to=list(SIDE[-1]),
        original_joins=[[IN,IN_OLD],[OUT,OUT_OLD]],
        bands=[dict(id=n,voxels=len(b),chunks=len({(x//16,z//16) for x,y,z in b})) for n,b in jobs.items()],
        route=[(x,y,z) for (x,z),y in main.items()]),jobs


def main():
    c=argparse.ArgumentParser(description=__doc__)
    c.add_argument('--mask',type=Path,required=True);c.add_argument('--out',type=Path,required=True);c.add_argument('--band')
    opts=c.parse_args();raw=opts.mask.read_bytes()
    if raw[:2]==b'\x1f\x8b':raw=gzip.decompress(raw)
    report,jobs=prove()
    if opts.band is not None and opts.band not in jobs:c.error('Select one of '+', '.join(jobs))
    opts.out.mkdir(parents=True,exist_ok=True)
    (opts.out/'Stormlee-Reedglass-Approach-Proof.json').write_text(json.dumps(report,indent=2)+'\n')
    if opts.band:
        job=old.job_for('zapdos',opts.band,jobs[opts.band],raw)
        (opts.out/f'Reedglass-{opts.band}-Sparse-Job.json').write_text(json.dumps(job,separators=(',',':'))+'\n')
    print({k:v for k,v in report.items() if k!='route'})


if __name__=='__main__':main()
