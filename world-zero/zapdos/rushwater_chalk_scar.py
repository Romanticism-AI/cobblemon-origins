"""The first Stormfern departure cue, in a dry unclaimed pocket, not a node."""
from hashlib import sha256

from canonical_stormfern import ANCHORS
from freight_and_outwash import job_for
from moltres.ashford_channel import independent_walk
from sparse_world import bounded_read, parse_job, parse_masks, strict
from zapdos.rushwater_floodscar import HUNT_SHA, PROOF_SHA, visible

JOB='rushwater_scar'
WATER_SHA='1700f95df1713cfdafbbb21ca46fef4c21887567b06d4dae983622a3fa3afc5d'
# A low natural dry cut. Tuff footing abuts the existing bank; inset clay
# grades upward to a chalk nose on the north side pointing to the clay shelf.
STAMPS=(
    (928,587,65,('tuff','tuff','clay','clay','clay','tuff','calcite','tuff')),
    (929,586,64,('tuff','tuff','tuff','clay','clay','clay','calcite','calcite','tuff')),
    (928,586,64,('tuff','tuff','tuff','clay','clay','clay','clay','calcite','calcite','tuff')),
)
TARGET=(928,71,586)


def sculpture():
    return {(x,y,z):mat for x,z,start,materials in STAMPS
            for y,mat in enumerate(materials,start)}


def compose(mask,hunt,proof,wetproof,prior):
    source=[bounded_read(p) for p in (hunt,proof,wetproof)]
    if tuple(sha256(raw).hexdigest() for raw in source)!=(HUNT_SHA,PROOF_SHA,WATER_SHA):
        raise ValueError('Chalk Scar requires unchanged Rushwater, Stormfern and retained water proofs')
    h=strict(source[1])
    water={tuple(p) for p in strict(source[2])['source_cells']}
    local={p:m for p,m in prior.items() if 899<=p[0]<=977 and 555<=p[2]<=650}
    blocks=sculpture()
    cols={(x,z) for x,y,z in blocks}
    if cols&{(x,z) for x,y,z in local.keys()|water}:
        raise ValueError('Chalk Scar crosses bound earth or retained preview water')
    # A contiguous body with contacts to the existing side of the bank, never
    # a cap hanging over a reviewed path, nor a new stance above the water.
    sides=((-1,0),(1,0),(0,-1),(0,1))
    if sum((x+dx,y,z+dz) in local for x,y,z in blocks for dx,dz in sides)<8:
        raise ValueError('Chalk Scar is not anchored to the existing bank')
    merged=local|blocks
    entry=tuple(h['entry_outer'])
    nodes=[a[2] for a in ANCHORS]
    clay=next(a[2] for a in ANCHORS if a[0]=='clay')
    targets=[*nodes,tuple(h['retreat_outer']),*(tuple(p) for p in h['candidate_ground_cells'])]
    habitat=tuple(h['habitat_center'])
    before=independent_walk(local,entry,habitat,targets)
    after=independent_walk(merged,entry,habitat,targets)
    if before!=after:
        raise ValueError('Chalk Scar affects the reachable ground, route or Stormfern stance')
    approaches=[s['approach_steps'] for s in after['checked_decision_sites'][:len(nodes)]]
    distance=approaches[nodes.index(clay)]
    if distance!=min(approaches):
        raise ValueError('Clay Shelf is no longer the first reachable Stormfern node')
    # The viewer still stands on original hunt tread. Visibility is not a graphics claim.
    observers=((917,69,593),(919,70,586))
    for x,y,z in observers:
        if (x,y-1,z) not in local or any((x,y+i,z) in local for i in (0,1)) or not visible(merged,(x,y,z),TARGET):
            raise ValueError(('Chalk Scar is hidden before the Clay Shelf decision',(x,y,z)))
    raw=bounded_read(mask)
    job=job_for('zapdos',JOB,blocks,raw)
    parse_job(job,sha256(raw).hexdigest(),parse_masks(strict(raw)))
    return job,dict(job=JOB,blocks=len(blocks),columns=len(cols),first_stormfern_feet=clay,
                    first_stormfern_dry_steps=distance,observed_from=observers,first_look_chalk=TARGET,
                    unchanged_reachable_cells=after['reachable_foot_cells'],mutates_runtime=False)
