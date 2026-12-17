"""Stillwing to Moraine, bounded selectable construction bands sharing one verified terrain walk."""
from argparse import ArgumentParser
from collections import defaultdict,deque
from math import hypot,sin
from pathlib import Path
import gzip
import json

import continental as cont
import freight_and_outwash as sparse
import moraine_seam as original

START=(-1243,116,-502)
END=(-1792,91,-1120)
# Follows the approved continental corridor but bends on practical grade. Stretched shoulder
# turns are placed where foot traffic can see the moraine, never by a scaled Lab spline.
ENTRY=(START,(-1259,113,-489),(-1271,108,-478),(-1295,102,-480),(-1301,97,-493),
       (-1300,93,-511),(-1309,87,-521),(-1312,83,-530),(-1317,82,-530))
MORAINE=((-1517,88,-587),(-1532,89,-588),(-1548,91,-587),(-1568,90,-605),
         (-1604,89,-620),(-1651,90,-615),(-1680,91,-626),(-1718,92,-632),
         (-1767,92,-629),(-1808,94,-644),(-1851,96,-638),(-1882,98,-652),
         (-1918,99,-644),(-1949,97,-650),(-1984,95,-678),(-2023,95,-681),
         (-2053,93,-702),(-2094,93,-715),(-2128,94,-739),(-2121,94,-771),
         (-2099,94,-790),(-2083,93,-806),(-2064,92,-841),(-2057,94,-887),
         (-2050,97,-917),(-2020,99,-934),(-2007,98,-981),(-1980,97,-1017),
         (-1971,95,-1053),(-1919,94,-1082),(-1886,92,-1090),(-1830,92,-1082),
         (-1808,91,-1087),END)
LOOK=((-2053,93,-702),(-2054,94,-694),(-2075,96,-683),(-2091,96,-677))
BANDS=('lee_release','moraine_link','drift_bench','till_terrace','shear_bend','notch_walk','intake_slope','intake_apron')
SOURCE_BUDGET=85_000


def unpack(job):
    return {(c['cx']*16+x,y,c['cz']*16+z):m
        for c in job['chunks'] for x,z,a,b,m in c['columns'] for y in range(a,b+1)}


def terrain(mask):
    old,proof=original.build(json.loads(cont.PLAN.read_text()),mask)
    stable=unpack(old); oldtops={}
    for x,y,z in stable:oldtops[x,z]=max(y,oldtops.get((x,z),y))
    existing={(x,z):y for x,y,z in proof['path']}
    existing_look={(x,z):y for x,y,z in proof['overlook_path']}

    entry=original.cross(ENTRY);later=original.cross(MORAINE);look=original.cross(LOOK)
    first=through_surface(oldtops,(-1318,82,-530),original.KNOTS[0])
    tail=through_surface(oldtops,original.KNOTS[-1],(-1516,88,-587))
    passline={**entry,**first,**existing,**tail,**later}
    new={**entry,**later,**look}
    candidates={}
    for (x,z),h in new.items():
        for u in range(x-19,x+20):
            for v in range(z-19,z+20):
                if (u,v) in oldtops:continue
                dis=hypot(x-u,z-v)
                width=10+4.6*sin((x+z)*.044)+2.5*sin(x*.181-z*.197)
                if dis>max(6,width):continue
                rank=(dis,h,x,z)
                if (u,v) not in candidates or rank<candidates[u,v]:candidates[u,v]=rank
    heights={};cells={}
    for (x,z),(d,h,u,v) in candidates.items():
        # Distinct sloping terrain families. The north face sheds meltwater
        # into a hollow; the turnout above the shear is dry and locally broad.
        off=z-v-.21*(x-u)
        if z>-627:
            rise=(7 if off>0 else -7)
            fringe=2*sin(x*.164-z*.089)
        elif z>-800:
            rise=(-6 if off>0 else 8)
            fringe=2*sin(x*.137+z*.096)
        else:
            rise=(-9 if off>0 else 10)
            fringe=2.6*sin(x*.117-z*.102)
        top=round(h-1+rise*original.ease((d-1.5)/9.4)+fringe*original.ease((d-2)/8))
        if (x,z) in new:top=new[x,z]-1
        heights[x,z]=top
        crown='andesite' if d<1.6 else ('snow_block' if off>1 and sin(x*.3+z*.17)>.24 else 'tuff')
        for y in range(top-7,top+1):
            cells[x,y,z]=crown if y==top else ('andesite' if y==top-1 else 'stone')
    # At the slab notch one broken cross ledge crosses overhead; twin rock
    # remnants never occlude the two-block headroom below. Keep the floor dry.
    notch={(x,z):h for (x,z),h in later.items() if -909<=z<=-898}
    for (x,z),h in notch.items():
        if not -909<=z<=-898:continue
        for dx in (-3,3):
            q=(x+dx,z)
            if q in oldtops or q in new or q not in heights:continue
            for y in range(heights[q]+1,h+5):
                cells[x+dx,y,z]='andesite' if dz_family(z) else 'stone'
        if z%4!=0:
            for dx in (-2,-1,0,1,2):
                q=x+dx,z
                if q not in oldtops and q in heights and heights[q]<h+3 and (q not in new or h+3>=new[q]+3):
                    cells[x+dx,h+3,z]='andesite'
    if set(stable)&set(cells) or set(oldtops)&{(x,z) for x,y,z in cells}:
        raise ValueError('Previous Moraine Shelf column would be overwritten')
    return stable,cells,passline,look,existing_look


def through_surface(tops,start,end):
    q=deque([start]);parent={start:None}
    while q and end not in parent:
        x,y,z=q.popleft()
        for u,v in ((x-1,z),(x+1,z),(x,z-1),(x,z+1)):
            h=tops.get((u,v),-901)+1;p=u,h,v
            if abs(h-y)>1 or p in parent:continue
            parent[p]=(x,y,z);q.append(p)
    if end not in parent:raise ValueError(('No connectable original shelf edge',start,end))
    out=[];p=end
    while p:
        x,y,z=p;out.append(((x,z),y));p=parent[p]
    return dict(reversed(out))


def dz_family(z):return z%5<2


def by_chunks(new,lane):
    # Deterministically partition the *new* volume by nearest authored station.
    # Old shared boundary chunks can be revisited only in disjoint columns.
    cut=(0,185,425,635,845,1055,1265,1475)
    last=None;dist=0;chain=[]
    for (x,z),y in lane.items():
        if last:dist+=hypot(x-last[0],z-last[1])
        chain.append((x,z,dist));last=x,z
    used={(x//16,z//16) for x,y,z in new}
    assignments={}
    for cx,cz in used:
        x,z=cx*16+7.5,cz*16+7.5
        nearest=min((hypot(x-a,z-b),d) for a,b,d in chain)[1]
        i=sum(nearest>=v for v in cut)-1
        assignments[cx,cz]=BANDS[i]
    groups={k:{} for k in BANDS}
    for (x,y,z),v in new.items():groups[assignments[x//16,z//16]][x,y,z]=v
    return groups


def validate(mask):
    stable,new,main,look,oldlook=terrain(mask)
    world={**stable,**new}
    dist=sparse.vox_walk(world,START)
    for route in (main,look,oldlook):
        missing=[(x,y,z) for (x,z),y in route.items() if (x,y,z) not in dist]
        if missing:raise ValueError(('Walk route is not materially connected',len(missing),missing[:10]))
    groups=by_chunks(new,main)
    i=len(set((x,z) for x,y,z in world))
    proof=dict(schema='origins.world-zero.moraine-approach.v1',
        status='complete_bounded_geometry_leg_not_installed_no_dungeon_runtime',
        unchanged_first_seam_voxels=len(stable),new_voxels=len(new),terrain_columns=i,
        connected_feet=len(dist),shortest_physical_steps=dist[END],geometry_walk_seconds_at_reference=round(dist[END]/cont.PACE,1),
        modeled_planimetric_blocks=1467,modeled_friction_walk_seconds=370.5,
        time_scope='Reference speed, no sprint, combat, loading, doors, or player study',from_feet=list(START),to_feet=list(END),
        modeled_route_is_not_dependency='The verified build takes a hand-shaped path within the planned realm',
        protected_join_contacts=[[[-1317,82,-530],[-1318,82,-530]],[[-1517,88,-587],[-1516,88,-587]]],
        secondary_lookout=dict(feet=list(LOOK[-1]),walking_steps=dist[LOOK[-1]]),
        original_moraine_lookout=dict(feet=list(original.LOOK[-1]),walking_steps=dist[original.LOOK[-1]]),
        actual_route=[[x,y,z] for (x,z),y in main.items()],
        bands=[dict(id=k,exact_voxels=len(v),chunks=len({(x//16,z//16) for x,y,z in v})) for k,v in groups.items()])
    for key,v in groups.items():
        if not v or len(v)>SOURCE_BUDGET:raise ValueError(('Band write budget violation',key,len(v)))
    old_chunks={(x//16,z//16) for x,y,z in stable}
    new_chunks={(x//16,z//16) for x,y,z in new}
    proof['shared_seam_storage_chunks_no_shared_columns']=[list(p) for p in sorted(old_chunks&new_chunks)]
    return proof,groups


def main():
    p=ArgumentParser(description=__doc__);p.add_argument('--mask',type=Path,required=True)
    p.add_argument('--out',type=Path,required=True);p.add_argument('--band',choices=BANDS)
    a=p.parse_args();raw=a.mask.read_bytes()
    if raw[:2]==b'\x1f\x8b':raw=gzip.decompress(raw)
    proof,groups=validate(raw)
    a.out.mkdir(parents=True,exist_ok=True)
    (a.out/'Stillwing-Moraine-Approach-Proof.json').write_text(json.dumps(proof,indent=2)+'\n')
    if a.band:
        job=sparse.job_for('articuno',a.band,groups[a.band],raw)
        (a.out/f'Moraine-{a.band}-Sparse-Job.json').write_text(json.dumps(job,separators=(',',':'))+'\n')
    print({k:v for k,v in proof.items() if k!='actual_route'})


if __name__=='__main__':main()
