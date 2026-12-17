"""Offline Articuno ridge circuit: Iceglass Relay approach to Whiteout Roost."""
from collections import defaultdict
from hashlib import sha256
import json
from math import hypot, sin
from pathlib import Path

import continental as geo
import freight_and_outwash as sparse
from hangingwater_shelves import TAIL as ICEGLASS
from moraine_approach import unpack
from moraine_seam import cross, ease

GATE=(-1456,123,-1941)
WHITEOUT=(-694,166,-2330)
# The patrol follows the high cirque's rim, not a ruler across the basin.
RIDGE=(GATE,(-1461,124,-1958),(-1477,126,-1981),(-1497,127,-2007),
       (-1516,129,-2038),(-1521,131,-2077),(-1507,133,-2121),(-1491,136,-2156),
       (-1500,139,-2195),(-1494,140,-2236),(-1468,141,-2268),(-1453,144,-2309),
       (-1437,145,-2344),(-1407,147,-2370),(-1374,150,-2393),(-1320,152,-2408),
       (-1278,154,-2426),(-1240,155,-2463),(-1194,156,-2488),(-1154,156,-2497),
       (-1109,157,-2485),(-1063,158,-2464),(-1013,159,-2483),(-955,160,-2469),
       (-924,161,-2437),(-899,163,-2405),(-874,163,-2382),(-822,163,-2390),
       (-782,164,-2372),(-740,165,-2351),WHITEOUT)
LOOK=((-1278,154,-2426),(-1260,155,-2412),(-1244,157,-2396),(-1230,158,-2396))

def construct(raw, iceglass_jobs):
    stable={}
    for path in sorted(iceglass_jobs):
        data=json.loads(path.read_text())
        if data['mask_sha256']!=sha256(raw).hexdigest():
            raise ValueError('Iceglass geometry does not match this mask')
        voxels=unpack(data)
        if stable.keys() & voxels.keys():
            raise ValueError('Overlapping prior Iceglass jobs')
        stable.update(voxels)
    if len(stable)!=357347:
        raise ValueError('Expected exact completed Iceglass shelf approach')
    previous_columns={(x,z) for x,y,z in stable}
    main=cross(RIDGE);side=cross(LOOK)
    lane={**main,**side}
    nearest={}
    for (x,z),feet in lane.items():
        if (x,z) in previous_columns:
            raise ValueError('Would write over the prior route')
        width=12+round(2.3*sin(x*.053+z*.061))
        for u in range(x-width,x+width+1):
            for v in range(z-width,z+width+1):
                if (u,v) in previous_columns:
                    continue
                distance=hypot(u-x,v-z)
                if distance>width:
                    continue
                score=(distance,feet,x,z)
                if (u,v) not in nearest or score<nearest[u,v]:
                    nearest[u,v]=score
    new={}
    for (x,z),(d,feet,u,v) in nearest.items():
        inner=(z-v)+.25*(x-u)>0
        surge=sin(x*.057-z*.061)
        height=lane.get((x,z),feet+round(((-13 if inner else 10)+3*surge)*ease((d-2)/6)))-1
        if d<3:
            surface='andesite' if not (-2430<z<-2380 and x<-1200) else 'polished_tuff'
        elif inner:
            surface='calcite' if surge>-.3 else 'tuff'
        else:
            surface='snow_block' if surge>-.48 else 'calcite'
        for y in range(height-(8 if d<6 else 5),height+1):
            new[x,y,z]=surface if y==height else ('calcite' if (y-x//8+z//13)%11 in (0,1) else 'stone')
    # Old observation buttresses on outer side of the dry, signed route.
    for x,z,top in ((-1244,-2389,165),(-1235,-2389,164),(-1229,-2388,165)):
        if (x,z) in nearest and (x,z) not in lane:
            d,feet,u,v=nearest[x,z]
            for y in range(feet-3,top+1):
                new[x,y,z]='polished_tuff' if y==top else 'tuff'
    world={**stable,**new}
    f=sparse.vox_walk(world,ICEGLASS)
    r=sparse.vox_walk(world,WHITEOUT)
    if ICEGLASS not in r or any((x,y,z) not in f for (x,z),y in lane.items()):
        raise ValueError('Whiteout route or watch spur cannot be traversed in both directions')
    if not 1200<=f[WHITEOUT]<=2200:
        raise ValueError('Mandatory path does not fit the continental scale')
    phase={}
    ordered=tuple(main)
    parts=defaultdict(dict)
    for key,value in new.items():
        x,y,z=key
        chunk=x//16,z//16
        if chunk not in phase:
            j=min(range(len(ordered)),key=lambda i:(chunk[0]*16+7.5-ordered[i][0])**2+
                                                   (chunk[1]*16+7.5-ordered[i][1])**2)
            phase[chunk]=f'cirque_{1+j//200:02d}'
        parts[phase[chunk]][key]=value
    if max(map(len,parts.values()))>90000:
        raise ValueError('Oversize Whiteout authoring band')
    return dict(schema='origins.world-zero.whiteout-cirque.v1',installed=False,
                from_feet=ICEGLASS,to_feet=WHITEOUT,exact_steps=f[WHITEOUT],reverse_steps=r[ICEGLASS],
                walk_at_reference_s=round(f[WHITEOUT]/geo.PACE,1),authored_blocks=len(new),
                authored_columns=len(nearest),preserved_iceglass_blocks=len(stable),
                spur_end=LOOK[-1],route=[(x,y,z) for (x,z),y in main.items()]),dict(sorted(parts.items()))
