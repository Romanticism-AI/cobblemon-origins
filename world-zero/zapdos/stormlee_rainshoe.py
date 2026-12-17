"""One dry runoff buttress on the outside of the Stormlee gate taper."""
from hashlib import sha256
from math import floor

from freight_and_outwash import job_for
from moltres.ashford_channel import independent_walk
from sparse_world import bounded_read, parse_job, parse_masks, strict
from stormlee_first_hunt import HOME, TRAIL

JOB='stormlee_shoe'
COURT_SHA='caffff0435f9d98b56086b55adc88b2be0310413d7ed1bd14c8de2e652174c2d'
PROOF_SHA='b876a550a4c0de0d0eae5ff5537bd5f3c75c403d74a2ee2296e3674ce1eaca67'
# One tapered masonry cheek, not a rail enclosing the gate. Its lower
# outboard toe dissipates runoff; copper is an inset lining, not a light.
PROFILE=((675,316,79),(675,317,80),(675,318,80),(675,319,79),(675,320,78),
         (676,317,78),(676,318,78),(676,319,77))
LIP=(675,78,316)
TOE=(675,77,320)
ALTAR=((672,80,278),(671,84,278),(672,84,278),(674,82,278))
OBS=(((672,78,312),(LIP,)),((672,76,320),(TOE,)))


def sculpture():
    return {(x,y,z): ('copper_block' if (x,y,z) in (LIP,TOE,(675,79,317),(675,79,318),(675,78,319))
                     else 'polished_tuff' if y==top else 'smooth_basalt' if y>=76
                     else 'tuff' if y>=73 else 'blackstone')
            for x,z,top in PROFILE for y in range(71,top+1)}


def visible(world,feet,target):
    a=(feet[0]+.5,feet[1]+1.62,feet[2]+.5)
    b=tuple(t+.5 for t in target)
    return all(p==target or p not in world for p in
               (tuple(floor(u+(v-u)*i/256) for u,v in zip(a,b)) for i in range(1,256)))


def compose(mask,court,proof,prior):
    old_court=bounded_read(court)
    old_proof=bounded_read(proof)
    if (sha256(old_court).hexdigest(),sha256(old_proof).hexdigest())!=(COURT_SHA,PROOF_SHA):
        raise ValueError('Rainshoe needs the unchanged Stormlee court and reviewed altar')
    p=strict(old_proof)
    if tuple(p['arrival'])!=HOME or p['suggested_first_yaw']!=180:
        raise ValueError('Rainshoe does not override a reviewed arrival direction')
    local={p:m for p,m in prior.items() if 645<=p[0]<=700 and 266<=p[2]<=351}
    blocks=sculpture()
    cols={(x,z) for x,y,z in blocks}
    if cols&{(x,z) for x,y,z in local}:
        raise ValueError('Rainshoe crosses the existing court or road')
    sides=((-1,0),(1,0),(0,-1),(0,1))
    contacts={p for p in blocks if any((p[0]+u,p[1],p[2]+v) in local for u,v in sides)}
    if len(contacts)<16:
        raise ValueError('Rainshoe is not tied into the existing road bank')
    joined=local|blocks
    desk,gate,road=(a[1] for a in TRAIL[:3])
    services=[tuple(q) for q in p['services'].values()]
    before=independent_walk(local,HOME,road,[desk,gate,*services])
    after=independent_walk(joined,HOME,road,[desk,gate,*services])
    if before!=after:
        raise ValueError('Rainshoe changes access, dry ground or the safe taper')
    for feet,targets in OBS:
        x,y,z=feet
        if (x,y-1,z) not in local or (x,y,z) in local or (x,y+1,z) in local:
            raise ValueError(('Not a real Stormlee observer',feet))
        if not all(t in blocks and visible(joined,feet,t) for t in targets):
            raise ValueError(('Rainshoe does not read from the approach and gate',feet))
    if not all(t in local and visible(local,HOME,t) and visible(joined,HOME,t) for t in ALTAR):
        raise ValueError('Original Stormlee weather altar no longer reads at arrival')
    raw=bounded_read(mask)
    digest=sha256(raw).hexdigest()
    job=job_for('zapdos',JOB,blocks,raw)
    parse_job(job,digest,parse_masks(strict(raw)))
    return job,dict(job=JOB,blocks=len(blocks),columns=len(cols),bank_contacts=len(contacts),
                    arrival=HOME,untouched_altar=ALTAR,gate_eye_witnesses=OBS,
                    unchanged_reachable_cells=after['reachable_foot_cells'],mutates_runtime=False)
