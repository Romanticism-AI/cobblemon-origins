"""A small physical hunt-wayfinder, deliberately outside the pinned Rushwater job."""
from hashlib import sha256
import json
from math import floor

from freight_and_outwash import job_for
from moltres.ashford_channel import independent_walk
from sparse_world import bounded_read, parse_job, parse_masks, strict

JOB='rushwater_snag'
HUNT_SHA='cd0c4888871e18a009aab1ff5d69dfe1c29071313486411ff9bdefb98f52a1f8'
PROOF_SHA='2ac6a61a4056792a9dcde105408b1af57e83090aeb716f6dbc3d3830e6b2d81a'
TIE=(923,72,615)

# Floodscar Snag: dark exposed roots set in clay against the near bank,
# the pale broken fork points toward the hunt's turn, one aged cloth tie
# declares it a marker. No lantern, building, loot, signage or second gate.
def sculpture():
    blocks={}
    def column(x,z,base,materials):
        for y,material in enumerate(materials,base):
            blocks[x,y,z]=material
    column(923,615,62,['clay']*4+['tuff','tuff','dark_oak_planks','dark_oak_planks',
           'stripped_spruce_log','stripped_spruce_log','white_terracotta',
           'stripped_spruce_log','dark_oak_planks'])
    column(924,615,62,['clay']*4+['tuff','dark_oak_planks','dark_oak_planks',
           'stripped_spruce_log','stripped_spruce_log','stripped_spruce_log',
           'dark_oak_planks','dark_oak_planks'])
    column(924,616,63,['clay']*3+['tuff','dark_oak_planks','dark_oak_planks','stripped_spruce_log'])
    column(922,615,74,['stripped_spruce_log'])
    return blocks


def visible(blocks,feet,target):
    a=(feet[0]+.5,feet[1]+1.62,feet[2]+.5)
    b=tuple(t+.5 for t in target)
    return all(p not in blocks or p==target
               for p in (tuple(floor(u+(v-u)*i/256) for u,v in zip(a,b)) for i in range(1,256)))


def compose(mask,hunt,proof,prior):
    raw_hunt=bounded_read(hunt)
    raw_proof=bounded_read(proof)
    if (sha256(raw_hunt).hexdigest(),sha256(raw_proof).hexdigest())!=(HUNT_SHA,PROOF_SHA):
        raise ValueError('Floodscar must preserve the exact Rushwater hunt and species ground source')
    h=strict(raw_proof)
    entry=tuple(h['entry'])
    outer=tuple(h['entry_outer'])
    habitat=tuple(h['habitat_center'])
    retreat=tuple(h['retreat_outer'])
    blocks=sculpture()
    columns={(x,z) for x,y,z in blocks}
    local={p:m for p,m in prior.items() if 895<=p[0]<=977 and 555<=p[2]<=650}
    if columns & {(x,z) for x,y,z in local}:
        raise ValueError('Floodscar marker overlaps an older claimed column')
    # No newly occupied height is close enough to a ground edge to give
    # players a new route, reachable stand or artificial safe ledge.
    merged=local|blocks
    for x,z in columns:
        y=max(h for u,h,v in blocks if (u,v)==(x,z))
        for a,b in ((x-1,z),(x+1,z),(x,z-1),(x,z+1)):
            if (a,b) in columns:continue
            if any((a,y+i,b) in local and (a,y+i+1,b) not in local and (a,y+i+2,b) not in local
                   for i in (-1,0,1)):
                raise ValueError('Floodscar would add reachable foot space')
    targets=[entry,retreat,*(tuple(p) for p in h['candidate_ground_cells'])]
    before=independent_walk(local,outer,habitat,targets)
    after=independent_walk(merged,outer,habitat,targets)
    if after!=before:
        raise ValueError('Floodscar changes the actual local hunt graph')
    observers=(outer,(916,68,616),(914,68,615))
    for x,y,z in observers:
        if (x,y-1,z) not in local or any((x,y+i,z) in local for i in (0,1)) or not visible(merged,(x,y,z),TIE):
            raise ValueError(('Floodscar tie is not visible from the existing road',(x,y,z)))
    raw=bounded_read(mask)
    job=job_for('zapdos',JOB,blocks,raw)
    parse_job(job,sha256(raw).hexdigest(),parse_masks(strict(raw)))
    return job,dict(job=JOB,blocks=len(blocks),unclaimed_columns=len(columns),
                    hunter_tie=TIE,road_eye_witnesses=observers,unchanged_reachable_cells=after['reachable_foot_cells'],
                    unchanged_habitat_distance=after['shortest_four_neighbour_steps'],
                    unchanged_candidate_ground_cells=len(h['candidate_ground_cells']),
                    original_hunt_sha256=HUNT_SHA,original_route_sha256=PROOF_SHA,mutates_runtime=False)
