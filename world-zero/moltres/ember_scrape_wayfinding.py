"""Two authored dry road markers, independent of Ember Scrape hunt authority."""
from hashlib import sha256
from math import floor
import json

import sparse_world
from moltres import ashford_ember_scrape as ember

JOB = "ember_wayfinders"
HUNT_SHA = "ee53d7f726ab8585664bbbf2daf9912f6958889a354bd6f93ebc2bf0f9d42a0d"
PROOF_SHA = "78ff62c793bc8b9a1e6a3ffd89d08deb7adc7cd4e6340f391b2e2b264fef6dcc"

# The western kiln chimney has an ochre belt and a broken shoulder; across
# the pocket the eastern survey pair has white bands and two separate lights.
# All plinths are outside previously claimed terrain columns.
WEST = (
    (-1037, 611, 74, 96, "yellow_terracotta"),
    (-1038, 611, 74, 91, "blackstone"),
    (-1038, 612, 74, 88, "blackstone"),
)
EAST = (
    (-985, 609, 77, 96, "calcite"),
    (-984, 609, 77, 92, "calcite"),
    (-983, 610, 77, 93, "calcite"),
    (-984, 610, 77, 89, "basalt"),
)
LIGHTS = {
    (-1037, 95, 611), (-985, 95, 609), (-983, 92, 610),
}


def sculpture():
    out = {}
    for x,z,bottom,top,band in (*WEST,*EAST):
        for y in range(bottom,top+1):
            point=x,y,z
            out[point] = ("sea_lantern" if point in LIGHTS else
                          band if y in (top-4,top-3) else
                          "blackstone" if y in (top,bottom,bottom+1) else "basalt")
    return out


def has_view(blocks, added, stance, lamp):
    a=(stance[0]+.5,stance[1]+1.62,stance[2]+.5)
    b=tuple(c+.5 for c in lamp)
    # This is a centre-of-block sight witness, not a rendered image.
    for step in range(1,256):
        at=tuple(floor(x+(y-x)*step/256) for x,y in zip(a,b))
        if at!=lamp and (at in blocks or at in added):return False
    return True


def compose(mask, hunt, proof, prior):
    job_raw=hunt.read_bytes()
    proof_raw=proof.read_bytes()
    if sha256(job_raw).hexdigest()!=HUNT_SHA or sha256(proof_raw).hexdigest()!=PROOF_SHA:
        raise ValueError("Ember Scrape landmarks require the exact reviewed hunt and route")
    paths=json.loads(proof_raw)
    added=sculpture()
    columns={(x,z) for x,_,z in added}
    top={(x,z):max(y for a,y,b in added if (a,b)==(x,z)) for x,z in columns}
    # Protect full columns, not merely individual occupied blocks. Normally
    # the exporter also enforces a single owner per horizontal column.
    for x,y,z in prior:
        if not (-1039<=x<=-982 and 608<=z<=613):continue
        if (x,z) in columns:raise ValueError(f"Ember landmark occupies claimed terrain: {(x,z)}")
        if any(top.get((x+dx,z+dz),-1000)==y+dy for dx,dz in ((1,0),(-1,0),(0,1),(0,-1))
               for dy in (-1,0,1)) and (x,y+1,z) not in prior and (x,y+2,z) not in prior:
            raise ValueError("Ember landmark would create an unintended walking connection")
    views={}
    for lane,lamps in (("west_outbound",[(-1037,95,611)]),
                       ("east_outbound",[(-985,95,609),(-983,92,610)])):
        for lamp in lamps:
            visible=[]
            for stand in map(tuple,paths[lane]):
                x,y,z=stand
                if (x,y-1,z) not in prior or (x,y,z) in prior or (x,y+1,z) in prior: continue
                if (x-lamp[0])**2+(z-lamp[2])**2<=24**2 and has_view(prior,added,stand,lamp):
                    visible.append(stand)
            if len(visible)<3:raise ValueError(f"Ember landmark not legible along {lane}: {lamp}")
            views[','.join(map(str,lamp))]=visible
    raw=sparse_world.bounded_read(mask)
    digest=sha256(raw).hexdigest()
    masks=sparse_world.parse_masks(sparse_world.strict(raw))
    job=ember.sparse_job(added,digest,masks)
    job['job_id']=JOB
    sparse_world.parse_job(job,digest,masks)
    return job,dict(job=JOB,blocks=len(added),unclaimed_columns=len(columns),lights=len(LIGHTS),
                    authored_route_views=views,original_hunt_sha256=HUNT_SHA,
                    original_route_sha256=PROOF_SHA,mutates_runtime=False)
