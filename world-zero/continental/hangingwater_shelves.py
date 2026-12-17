"""Authored Moraine–Iceglass continental leg; no changes to the existing Moraine terrain."""
from argparse import ArgumentParser
from collections import defaultdict, deque
from hashlib import sha256
from math import hypot, sin
import gzip
import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from sparse_world import run as compile_job
import continental as macro
import freight_and_outwash as sparse
import moraine_approach as moraine
from moraine_seam import cross, ease

# Low scoured aprons give way to layered cliffs. Waypoints are selected here
# explicitly; the continental allocation's schematic polyline is not meshed.
OUTLET = (-2046, 107, -1324)
SADDLE = (-1970, 117, -1450)
SHELF = (-1746, 123, -1608)
TAIL = (-1456, 131, -1926)
BREAKS = ('intake_terrace', 'boulder_rack', 'raised_footway', 'slate_pilings',
          'relay_outwash', 'ice_gate', 'upper_footway', 'relay_approach')
TRAIL = (
    OUTLET, (-2062,106,-1347), (-2070,107,-1373), (-2063,108,-1400), (-2080,110,-1428),
    (-2068,112,-1454), (-2040,114,-1466), (-2018,115,-1460), (-2004,116,-1441), SADDLE,
    (-1940,117,-1456), (-1907,115,-1469), (-1860,114,-1478), (-1832,114,-1495),
    (-1809,116,-1517), (-1798,118,-1554), (-1778,121,-1584), SHELF,
    (-1728,124,-1645), (-1732,125,-1674), (-1758,126,-1700), (-1770,127,-1734),
    (-1769,128,-1773), (-1752,128,-1807), (-1728,127,-1835), (-1688,127,-1869),
    (-1637,128,-1889), (-1593,128,-1883), (-1563,130,-1898), (-1533,131,-1904),
    (-1513,132,-1919), (-1484,132,-1938), TAIL)
# A former inspection berth high enough to look back down the footway.
SPUR = ((-1758,126,-1700),(-1742,127,-1703),(-1731,128,-1712),(-1714,129,-1714))

def exit_from_existing(world, start):
    dist=sparse.vox_walk(world, start)
    cols={(x,z) for x,y,z in world}
    options=[]
    for x,h,z in dist:
        if z>=start[2] or hypot(x-start[0],z-start[2])>24 or (x,z-1) in cols:
            continue
        if (x,h+2,z) in world:
            continue
        options.append((abs(x-start[0])*2+max(0,z-start[2]+6), -z, x, h, z))
    if not options:
        raise ValueError('No authenticated south edge of the existing Moraine terrain')
    _,_,x,h,z=min(options)
    return (x,h,z),(x,h,z-1)

def generate(raw):
    base, previous, _, _, _ = moraine.terrain(raw)
    baseline = {**base, **previous}
    old_columns = {(x,z) for x,y,z in baseline}
    last, first = exit_from_existing(baseline, moraine.END)
    x,y,z=first
    lead=(first,(x,y,z-12),(-1829,92,-1172),(-1872,94,-1183),
          (-1905,96,-1200),(-1953,99,-1227),(-1982,101,-1256),(-2000,104,-1298),OUTLET)
    spine = cross(lead+TRAIL[1:])
    spur = cross(SPUR)
    lane={**spine, **spur}
    claims={}
    for (x,z),height in lane.items():
        if (x,z) in old_columns:
            raise ValueError(f'New track re-enters old geometry at {(x,z)}')
        span=14 + round(3*sin(x*.041+z*.067))
        for u in range(x-span,x+span+1):
            for v in range(z-span,z+span+1):
                if (u,v) in old_columns:
                    continue
                d=hypot(x-u,z-v)
                if d>span:
                    continue
                rec=(d,height,x,z)
                if (u,v) not in claims or rec<claims[u,v]:
                    claims[u,v]=rec

    rock={}
    for (x,z),(d,feet,u,v) in claims.items():
        off=(x-u)-.45*(z-v)
        # Downhill exposure, outwash terraces, then cleaved shelf. The trail
        # on the rock toe is broad; outside it high walls grow on one side.
        bias=(-8 if off>0 else 6) if z>-1450 else (-10 if off>0 else 11)
        erosion=2.5*sin(x*.111-z*.088)+1.2*sin(x*.377+z*.218)
        bank=feet-1+round(bias*ease((d-3)/6)+erosion*ease((d-2)/6))
        top=lane.get((x,z),bank+1)-1
        ledge=-1815<=z<=-1610
        if d<=2:
            cap='polished_tuff' if ledge and abs(off)<2 else 'andesite'
        elif d<5 or sin(x*.17+z*.26)>.18:
            cap='tuff' if z>-1490 else 'andesite'
        else:
            cap='stone' if off<0 else 'calcite'
        underside=5 if d>12 else (10 if ledge else 7)
        for h in range(top-underside,top+1):
            rock[x,h,z]=cap if h==top else ('tuff' if (h+z//7)%7<2 else 'stone')

    # Broken wall fins at the inspection berth form asymmetrical sightlines.
    # Feet and head clearance of the authored lane stay untouched.
    for x,z,h in ((-1748,-1709,131),(-1739,-1716,131),(-1729,-1721,134),
                  (-1721,-1720,134),(-1715,-1719,133)):
        if (x,z) not in claims or (x,z) in lane:
            continue
        floor=max(k for k in range(110,139) if (x,k,z) in rock)
        for k in range(floor+1,h+1):
            rock[x,k,z]='polished_tuff' if k==h else 'tuff'

    world={**baseline, **rock}
    go=sparse.vox_walk(world,moraine.END)
    back=sparse.vox_walk(world,TAIL)
    for (x,z),h in lane.items():
        if (x,h,z) not in go:
            raise ValueError(f'Authored route contains a blocked ground step at {(x,h,z)}')
    if moraine.END not in back or go.get(TAIL,0)<1100:
        raise ValueError('Expected a continuous, reversible long approach')
    if len({(x,z) for x,y,z in rock} & old_columns):
        raise ValueError('Prior placement would be modified')

    # One write job per geographical band with deterministic ties at chunk edges.
    pos={q:i for i,q in enumerate(spine)}
    segments={}
    by_chunk=defaultdict(list)
    straight=list(spine)
    for x,y,z in rock:
        by_chunk[x//16,z//16].append((x,y,z))
    cut=(0,175,394,620,865,1080,1310,1540)
    for (cx,cz),keys in sorted(by_chunk.items()):
        u,v=cx*16+7.5,cz*16+7.5
        near=min(((u-x)**2+(v-z)**2,pos[x,z]) for x,z in straight)[1]
        tag=BREAKS[sum(near>=n for n in cut)-1]
        part=segments.setdefault(tag,{})
        for key in keys:
            part[key]=rock[key]
    if set(segments)!=set(BREAKS) or max(map(len,segments.values()))>90_000:
        raise ValueError({name:len(voxels) for name,voxels in segments.items()})

    receipt=dict(schema='origins.world-zero.articuno.hangingwater-shelves.v1',
        from_feet=list(moraine.END), to_feet=list(TAIL), preserved_join=list(last), new_join=list(first),
        exact_dry_steps=go[TAIL], exact_return_steps=back[moraine.END],
        walk_seconds_at_reference=round(go[TAIL]/macro.PACE,1),
        exact_new_columns=len({(x,z) for x,y,z in rock}), exact_new_blocks=len(rock),
        untouched_dependency_blocks=len(baseline),
        previous_leg='stillwing-to-moraine',
        status='offline terrain proof; no dungeon or sanctuary relocation',
        authored_route=[(x,h,z) for (x,z),h in spine.items()], inspection_berth=list(SPUR[-1]),
        full_from_stillwing_steps=sparse.vox_walk(world,moraine.START)[TAIL],
        installed=False)
    return receipt, {key:segments[key] for key in BREAKS}

def build(continent, output):
    mask=continent/'Continental-Masks.json.gz'
    raw=gzip.decompress(mask.read_bytes())
    proof, groups=generate(raw)
    output.mkdir(parents=True,exist_ok=True)
    proof['mask_sha256']=sha256(raw).hexdigest()
    proof['jobs']={}
    for key,voxels in groups.items():
        job=output/f'{key}.json'
        job.write_text(json.dumps(sparse.job_for('articuno',key,voxels,raw),separators=(',',':'))+'\n')
        target=output/key
        result=compile_job(mask,job,target,.90)
        pack=target/'ORIGINS-Sparse-Terrain-Job.zip'
        proof['jobs'][key]={'sha256':sha256(pack.read_bytes()).hexdigest(),
                           'blocks':result['authored_block_count'],
                           'chunks':result['authored_chunk_count'],
                           'explicit_install_function':result['explicit_install_function']}
    (output/'Moraine-Iceglass-Approach-Proof.json').write_text(json.dumps(proof,indent=2)+'\n')
    return proof

if __name__=='__main__':
    parser=ArgumentParser(description=__doc__)
    parser.add_argument('--continent',type=Path,required=True)
    parser.add_argument('--output-dir',type=Path,required=True)
    args=parser.parse_args()
    print(json.dumps({k:v for k,v in build(args.continent,args.output_dir).items()
                      if k!='authored_route'}, indent=2))
