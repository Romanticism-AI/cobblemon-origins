"""Opt-in, hand-authored entrance landform for the canonical Iceglass Relay."""
from hashlib import sha256
from math import atan2, degrees, floor, hypot

from freight_and_outwash import job_for, vox_walk
from moltres.ashford_channel import independent_walk
from sparse_world import bounded_read, parse_job, parse_masks, strict

JOB='iceglass_calving'
SOURCE='bbc2ad11fd68b11dd99b5233a27e52d2f6cc13072c7e5b163acc426f5392f193'
PROOF='0cb2908b10c2b3ed6546925ca53ad78fe22efce0a1f7d2807ba05ebf6c2af687'
SPINE=(-1456,131,-1926)
OLD_FRONT=(-1450,123,-1915)
FRONT=(-1450,123,-1914)
OUT=(-1445,122,-1919)
OLD_OUT=(-1446,122,-1919)
GROUNDING=(-1448,123,-1902)
# Short folded wedge under the incoming dry lip, rising to a single
# asymmetric crown east of the route. Each row is a hand-sectioned
# elevation from west to east; no noise, mirror or prefab.
CONTOURS={
    -1917:(-1446,(128,127,124,120)),
    -1916:(-1447,(127,131,131,129,126,122,119)),
    -1915:(-1447,(128,132,134,133,131,128,124,120)),
    -1914:(-1447,(129,133,135,136,134,131,128,124,120)),
    -1913:(-1447,(130,134,137,137,135,133,130,127,123)),
    -1912:(-1447,(130,135,137,138,136,134,132,128,123)),
    -1911:(-1447,(130,134,136,138,137,134,131,127,122)),
    -1910:(-1445,(136,137,136,134,130,126,122)),
    -1909:(-1444,(135,136,134,132,129,124,120)),
    -1908:(-1444,(134,134,133,130,126,122)),
    -1907:(-1444,(132,133,131,128,124)),
    -1906:(-1444,(130,132,129,125)),
    -1905:(-1444,(130,129,126,122)),
    -1904:(-1443,(128,126,123)),
    -1903:(-1443,(126,124)),
}
# The split is exposed on the western impact face. A thin chalk slip
# separates clear ice from the dark drift; a fallen facet lies just
# off its south tail rather than repeating a man-made entrance frame.
FRACTURE=(
    (-1447,-1916,124,126),(-1447,-1915,124,127),(-1447,-1914,125,128),
    (-1447,-1913,125,129),(-1447,-1912,126,129),(-1447,-1911,126,129),
    (-1445,-1910,127,132),(-1444,-1909,129,132),(-1444,-1908,129,132),
    (-1444,-1907,128,131),(-1444,-1906,128,130),(-1443,-1904,125,127),
)
CUES=(
    ('inward_cut',OLD_FRONT,(-1447,126,-1912),'blue_ice'),
    ('old_road_shoulder',(-1449,125,-1922),(-1447,125,-1916),'blue_ice'),
)


def sculpture():
    mass={}
    for z,(first,heights) in CONTOURS.items():
        for i,top in enumerate(heights):
            x=first+i
            low=113-max(0,4-i)//2+max(0,z+1909)//2
            for y in range(low,top+1):
                # Deeper apron holds the talus, then a rising compressed
                # tuff/calcite seam dips into the inner face of the fracture.
                material='stone' if y<=118 else 'tuff'
                seam=123+(z+1917)//4 + i//3
                if y==seam:
                    material='calcite'
                if y>=top-3:
                    material='packed_ice' if i<=4 else 'tuff'
                if y==top and i>=2:
                    material='snow_block'
                mass[x,y,z]=material
    for x,z,bottom,top in FRACTURE:
        for y in range(bottom,top+1):
            if (x,y,z) not in mass:
                raise ValueError('Fracture extends beyond its real ground mass')
            mass[x,y,z]='packed_ice' if y==top else 'blue_ice'
    return mass


def eye_hit(world,feet,target):
    a=(feet[0]+.5,feet[1]+1.62,feet[2]+.5)
    b=tuple(q+.5 for q in target)
    for i in range(1,901):
        p=tuple(floor(x+(y-x)*i/900) for x,y in zip(a,b))
        if p in world:
            return p,world[p]
    return None


def verify(prior,doc):
    local={p:m for p,m in prior.items() if -1488<=p[0]<=-1408 and -1950<=p[2]<=-1854}
    new=sculpture()
    cols={(x,z) for x,_,z in new}
    if cols & {(x,z) for x,_,z in local}:
        raise ValueError('Calving shoulder would write a previously authored column')
    contacts=sum(any((x+u,y,z+v) in local for u,v in ((-1,0),(1,0),(0,-1),(0,1)))
                 for x,y,z in new)
    if contacts<35:
        raise ValueError('Iceglass calving mass does not meet surviving bedrock')
    composed=local|new
    roles=[tuple(v) for v in doc['role_stances'].values()]
    rooms=[tuple(v['feet']) for v in doc['chambers'].values()]
    anchors=[OLD_FRONT,FRONT,OUT,OLD_OUT,*roles,*rooms]
    # All surviving reachable player positions (not a bespoke line) remain
    # identical in both directions, and the candidate never provides a
    # shortcut to the station or a way to walk up the dangerous fracture.
    before=vox_walk(local,SPINE)
    after=vox_walk(composed,SPINE)
    if before!=after:
        raise ValueError('Calving shoulder changes walking positions or path lengths')
    for a,b in ((SPINE,GROUNDING),(FRONT,OUT),(OUT,FRONT)):
        r=[p for p in anchors if p!=a]
        if independent_walk(local,a,b,r)!=independent_walk(composed,a,b,r):
            raise ValueError('Iceglass body/step or optical station conservation failed')
    sightings=[]
    for name,feet,target,expected in CUES:
        if feet not in before or target not in new or eye_hit(composed,feet,target)!=(target,expected):
            raise ValueError(f'Iceglass calving cue not the first hit: {name} {eye_hit(composed,feet,target)}')
        a,b=target[0]-feet[0],target[2]-feet[2]
        yaw,pitch=degrees(atan2(abs(a),b)),degrees(atan2(target[1]-feet[1]-1.12,hypot(a,b)))
        sightings.append(dict(id=name,feet=feet,target=target,material=expected,
                              degrees_from_south=yaw,degrees_above_level=pitch))
    return new,dict(job=JOB,blocks=len(new),columns=len(cols),bedrock_contacts=contacts,
                    conserved_reachable_cells=len(before),first_eye_rays=sightings,
                    original_contact_feet=[OLD_FRONT,FRONT,OUT,OLD_OUT],
                    original_role_stances=roles,no_existing_voxel_or_column_changed=True,
                    mutates_runtime=False,client_visual_approval=False)


def compose(mask,source,proof,prior):
    exact_source,exact_proof=bounded_read(source),bounded_read(proof)
    if (sha256(exact_source).hexdigest(),sha256(exact_proof).hexdigest())!=(SOURCE,PROOF):
        raise ValueError('Require exact canonical Iceglass L6 geometry and its proof')
    new,report=verify(prior,strict(exact_proof))
    raw=bounded_read(mask)
    job=job_for('articuno',JOB,new,raw)
    parse_job(job,sha256(raw).hexdigest(),parse_masks(strict(raw)))
    return job,report
