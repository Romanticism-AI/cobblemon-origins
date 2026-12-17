"""Opt-in additive Anchor Gallery retrofit; no changes to its traversable volume."""
from hashlib import sha256
import json
from math import floor

from freight_and_outwash import job_for
from moltres.ashford_channel import independent_walk
from sparse_world import bounded_read, parse_job, parse_masks, strict

JOB = 'hoist_bearing'
SOURCE_SHA = 'f4d457d061970182bdc846b06f7aeb2e22eb7c6814b00c01e4e24ab7b4c2b620'
PROOF_SHA = '7b070bfac69f031ba27451c3e00e6a31722465d952e7607261e43c4e3b866319'
ENTRY = (-1204, 102, 2075)
ANCHOR = (-1208, 101, 2053)
RETURN = (-1175, 101, 2071)
SHAFT = ((-1210, 2050), (-1210, 2051))
# Hand-placed underside courses. x rises east; y=105, four blocks above
# the gallery floor, one below the existing basalt soffit. The open slot
# is deliberately off-center with one intact bearing seat, not a paired arch.
# Orange is limited to clamp/fastener faces; obsidian is the worn rope seat.
X0 = -1214
COURSES = {
    2049: '  bbtbb ',
    2050: ' bbt ctbt',
    2051: ' bOb Obbb',
    2052: '  bsObccsbbs',
    2053: '   bbb     sc',
}
MATERIALS = dict(b='deepslate_bricks', t='tuff_bricks',
                 c='copper_block', O='obsidian', s='smooth_basalt')
# Two non-identical cues on the same mechanical assembly, visible both ways.
APPROACH = ((-1208, 101, 2065), (-1208, 105, 2052), 'copper_block')
RETURN_APPROACH = ((-1197, 101, 2053), (-1202, 105, 2053), 'copper_block')
CUE_POINTS = (APPROACH, RETURN_APPROACH)


def sculpture():
    return {(X0 + dx, 105, z): MATERIALS[code]
            for z, course in COURSES.items() for dx, code in enumerate(course) if code != ' '}


def first_eye_hit(world, feet, target):
    """First occupied voxel along the centered standing-eye ray."""
    start = (feet[0]+.5, feet[1]+1.62, feet[2]+.5)
    end = tuple(t+.5 for t in target)
    for i in range(1, 801):
        q = tuple(floor(a+(b-a)*i/800) for a,b in zip(start,end))
        if q in world:
            return q, world[q]
    return None


def standable(world):
    return {(x, y+1, z) for x,y,z in world
            if (x,y+1,z) not in world and (x,y+2,z) not in world}


def verify_geometry(prior, proof):
    local = {p:m for p,m in prior.items() if -1240<=p[0]<=-1157 and 1976<=p[2]<=2110}
    proposed = sculpture()
    if set(local)&set(proposed):
        raise ValueError('Blackglass bearing writes an existing block')
    for x,y,z in proposed:
        if local.get((x,y+1,z)) != 'basalt':
            raise ValueError(f'Bearing piece is not bonded to actual basalt roof: {(x,y,z)}')
    joined = local|proposed
    if any((x,y,z) in joined for x,z in SHAFT for y in range(102,113)):
        raise ValueError('An original daylight slit became occupied')
    if joined.get((-1208,106,2053))!='basalt' or (-1208,105,2053) in joined:
        raise ValueError('Original central basalt witness must stay unchanged')
    if joined.get((-1208,100,2050))!='calcite':
        raise ValueError('Original pale vein beneath the shaft must stay unchanged')

    paths = (proof['main_route'], proof['return_route'], *proof['room_return_spurs'])
    protected = {(x+dx,y+h,z+dz) for path in paths for x,y,z in path
                 for dx,dz in ((0,0),(-1,0),(1,0),(0,-1),(0,1)) for h in range(4)}
    if protected & proposed.keys():
        raise ValueError('Bearing intrudes into ordinary body and jump clearance on the exact canonical paths')
    before, after = standable(local), standable(joined)
    if before!=after:
        raise ValueError('Bearing changes available standing positions')
    for a,b in ((ENTRY,RETURN),(RETURN,ENTRY)):
        p = independent_walk(local,a,b,[ANCHOR])
        q = independent_walk(joined,a,b,[ANCHOR])
        if p!=q:
            raise ValueError('Canonical approach/escape reachability changed')
    rays = []
    for feet,target,material in CUE_POINTS:
        if feet not in before or first_eye_hit(joined,feet,target)!=(target,material):
            raise ValueError(f'Bearing cue not visible from real stance: {(feet,target,material)}')
        rays.append(dict(feet=feet,target=target,first_hit=material))
    return proposed,dict(job=JOB,blocks=len(proposed),unchanged_standable_cells=len(before),
                         daylight_columns=SHAFT,first_eye_rays=rays,
                         exact_canonical_jump_envelope_unchanged=True,writes_existing_blocks=False,
                         mutates_runtime=False,client_visual_approval=False)


def json_bytes(value):
    return (json.dumps(value,separators=(',',':'))+'\n').encode()


def compose(mask, source, proof, prior):
    raw_source = bounded_read(source)
    raw_proof = bounded_read(proof)
    if (sha256(raw_source).hexdigest(),sha256(raw_proof).hexdigest())!=(SOURCE_SHA,PROOF_SHA):
        raise ValueError('Blackglass bearing requires the exact canonical L6 geometry and approach/escape proof')
    proposed, report = verify_geometry(prior,strict(raw_proof))
    raw = bounded_read(mask)
    job = job_for('moltres',JOB,proposed,raw)
    mask_hash = sha256(raw).hexdigest()
    masks = parse_masks(strict(raw))
    parse_job(job,mask_hash,masks)
    # The standard exporter reserves whole X/Z columns per sparse job.
    # Fold the additive candidate back into a temporary copy of its *original*
    # owner. Do not loosen the overlap rule or permit a second owner.
    _,source_chunks = parse_job(strict(raw_source),mask_hash,masks)
    source_cells = {(c.cx*16+x,y,c.cz*16+z):m.removeprefix('minecraft:')
                    for c in source_chunks for (x,y,z),m in c.cells.items()}
    if set(proposed)&set(source_cells) or not {(x,z) for x,_,z in proposed} <= {(x,z) for x,_,z in source_cells}:
        raise ValueError('Bearing must stay inside the original owner columns without replacing a voxel')
    merged = job_for('moltres','blackglass_l6',source_cells|proposed,raw)
    parse_job(merged,mask_hash,masks)
    report['overlay_sha256'] = sha256(json_bytes(job)).hexdigest()
    report['preserves_original_column_owner'] = True
    return job, report, merged
