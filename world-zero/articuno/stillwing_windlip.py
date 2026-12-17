"""A local snow-catching rock rib along the existing Stillwing departure."""
from hashlib import sha256
from math import floor

from freight_and_outwash import job_for
from moltres.ashford_channel import independent_walk
from sparse_world import bounded_read, parse_job, parse_masks, strict
from stillwing_court import CROWN, LIP, LOOK, OLD, PAD, PORTAL

JOB='stillwing_lip'
COURT_SHA='d931835e4ca2bc01ce484fb05da32c40f60c8a37c87d8d91c82b7616d4766f3a'
PROOF_SHA='a2be527301d665c53faa909d4a19a89ec5750a9d3545c4177585eef39ebb866b'
# Broken north bank on the leeward side of the pass. Snow runs along the
# outflow direction, tapering west toward the lower original tread. No stanchion.
PROFILE=((-1211,-509,118),(-1212,-509,119),(-1213,-509,118),(-1214,-509,117),
         (-1215,-509,117),(-1212,-510,118),(-1213,-510,117),(-1214,-510,116))
ICE=(-1212,118,-509)
TAIL=(-1215,117,-509)
OBS=(((-1206,115,-502),(ICE,)),((-1208,114,-502),(ICE,TAIL)))
BIRD=((-1162,127,-502),(-1162,123,-509),(-1162,123,-495))


def sculpture():
    return {(x,y,z): ('snow_block' if y==top and x!=-1211 else
                     'blue_ice' if y==top-1 and z==-509 else
                     'calcite' if y==top-2 else 'tuff' if y>=111 else 'stone')
            for x,z,top in PROFILE for y in range(108,top+1)}


def visible(world,feet,target):
    a=(feet[0]+.5,feet[1]+1.62,feet[2]+.5)
    b=tuple(t+.5 for t in target)
    return all(p==target or p not in world for p in
               (tuple(floor(u+(v-u)*i/256) for u,v in zip(a,b)) for i in range(1,256)))


def compose(mask,court,proof,prior):
    if (sha256(bounded_read(court)).hexdigest(),sha256(bounded_read(proof)).hexdigest())!=(COURT_SHA,PROOF_SHA):
        raise ValueError('Windlip requires original Articuno arrival and departure proofs')
    local={p:m for p,m in prior.items() if -1246<=p[0]<=-1156 and -522<=p[2]<=-482}
    blocks=sculpture()
    cols={(x,z) for x,y,z in blocks}
    if cols&{(x,z) for x,y,z in local}:
        raise ValueError('Windlip crosses an existing shoulder, gate or original track')
    sides=((-1,0),(1,0),(0,-1),(0,1))
    rooted={(x,y,z) for x,y,z in blocks if any((x+dx,y,z+dz) in local for dx,dz in sides)}
    if len(rooted)<12:
        raise ValueError('Windlip lacks physical contacts to the exposed stone shoulder')
    joined=local|blocks
    before=independent_walk(local,PAD,OLD,[PORTAL,LOOK,CROWN,LIP])
    after=independent_walk(joined,PAD,OLD,[PORTAL,LOOK,CROWN,LIP])
    if before!=after:
        raise ValueError('Windlip changes the sanctuary walk or creates a climbable shortcut')
    for feet,targets in OBS:
        x,y,z=feet
        if (x,y-1,z) not in local or any((x,y+t,z) in local for t in (0,1)):
            raise ValueError(('Invalid Windlip observer',feet))
        for target in targets:
            if not visible(joined,feet,target):
                raise ValueError(('Windlip is obscured along the real departure',feet,target))
    if not all(p in local and visible(local,PAD,p) and visible(joined,PAD,p) for p in BIRD):
        raise ValueError('Original Articuno snow relief is no longer clear from the pad')
    raw=bounded_read(mask)
    digest=sha256(raw).hexdigest()
    job=job_for('articuno',JOB,blocks,raw)
    parse_job(job,digest,parse_masks(strict(raw)))
    return job,dict(job=JOB,blocks=len(blocks),columns=len(cols),bank_contacts=len(rooted),
                    west_eye_witnesses=OBS,ice_face=ICE,tail=TAIL,untouched_relief=BIRD,
                    unchanged_reachable_cells=after['reachable_foot_cells'],mutates_runtime=False)
