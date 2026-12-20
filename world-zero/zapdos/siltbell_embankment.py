"""Dry optional Zapdos floodbank circuit, separate from the signed freight road."""
from collections import deque
from hashlib import sha256
from math import floor, hypot, sin

from freight_and_outwash import job_for, vox_walk
from moraine_seam import cross, ease
from sparse_world import bounded_read, parse_job, parse_masks, strict

JOB = 'siltbell_bank'
NAME = 'Siltbell Embankment'
WEST = (990, 74, 662)
EAST = (1050, 72, 687)
BENCH = (1017, 69, 714)
KNOTS = (
    WEST, (990, 73, 666), (986, 71, 677), (986, 68, 693),
    (998, 68, 710), BENCH, (1031, 67, 713), (1044, 68, 705),
    (1050, 72, 689), EAST,
)
CHECKPOINTS = (
    (958, 71, 625), (1004, 70, 658), (1040, 69, 674),
    (1075, 69, 672), (1093, 69, 639), WEST, EAST,
)
STEP_OFFSETS = ((1, 0), (-1, 0), (0, 1), (0, -1))
CROWN_WEST = (1018, 75, 718)
CROWN_NORTH = (1019, 74, 718)


def need(ok, message):
    if not ok:
        raise ValueError(message)


def top_map(cells):
    top = {}
    for x, y, z in cells:
        top[x, z] = max(y, top.get((x, z), y))
    return top


def in_view(blocks, feet, target):
    origin = (feet[0]+.5, feet[1]+1.62, feet[2]+.5)
    endpoint = tuple(v+.5 for v in target)
    for i in range(1, 512):
        p = tuple(floor(a+(b-a)*i/512) for a, b in zip(origin, endpoint))
        if p in blocks:
            return p == target
    return False


def build(prior):
    # This window intentionally excludes the hunt north of the road. A local
    # proof compares the same actual block model before/after; the parent
    # preview separately proves connection to the canonical sanctuary.
    local = {p: m for p, m in prior.items() if 940 <= p[0] <= 1110 and 610 <= p[2] <= 750}
    old_top = top_map(local)
    route = cross(KNOTS)
    feet = [(x,y,z) for (x,z),y in route.items()]
    need(feet[0] == WEST and feet[-1] == EAST and BENCH in feet, 'Loop knot was lost')
    need(all(abs(a-x)+abs(c-z)==1 and abs(b-y)<=1
             for (x,y,z),(a,b,c) in zip(feet,feet[1:])), 'Crest trace cannot be walked both ways')
    need(all((x, y-1, z) in local and (x,y,z) not in local and (x,y+1,z) not in local
             for x,y,z in CHECKPOINTS), 'Expected dry freight and embankment contacts')
    need(not (route.keys()-{WEST[::2],EAST[::2]}) & old_top.keys(), 'Old footprint obstructs Siltbell trace')

    # Borrow the levee outline at the joins and let the south bank peel away.
    # The central rain-gouge becomes bare clay; low tapered basalt ribs lie
    # obliquely across that draw. Support is continuous under the walking
    # surface. No block of liquid, unanchored column, or bridge deck.
    nearest = {}
    for x,y,z in feet:
        for u in range(x-17,x+18):
            for v in range(z-17,z+18):
                if (u,v) in old_top: continue
                distance = hypot(x-u,z-v)
                limit = 11.9 + 3.2*sin((z-677)*.139) + 1.45*sin((x+z)*.207)
                if distance <= min(17, limit):
                    nearest[u,v] = min((distance,y,x,z),nearest.get((u,v),(100.,0,0,0)))
    tops = {}
    add = {}
    for (x,z),(d,y,_,_) in sorted(nearest.items()):
        draw = abs(x-1012-.49*(z-697)-3*sin((z-694)*.11))
        lee = 1.85*sin((x+z)*.138) + .8*sin((x-2*z)*.31)
        drop = 3.4*ease((10-draw)/10)
        outside = 1.7*ease((d-4)/9)
        grade = route[x,z]-1 if (x,z) in route else round(y-1+ease(d/5)*(lee-drop-outside))
        # Do not give the previously traversed road an artificial third
        # entrance. Untended outer banks are lower than their adjacent seam.
        near_old = [old_top[u,v] for a,b in STEP_OFFSETS if (u:=x+a,v:=z+b) in old_top]
        near_gate = min(hypot(x-q[0],z-q[2]) for q in (WEST,EAST))
        if near_old and (x,z) not in route and near_gate > 4:
            grade = min(grade,min(near_old)-2)
        tops[x,z] = grade
        exposed_rib = draw > 5 and sin(.28*x-.41*z) > .62
        material = ('polished_tuff' if d<1.1 and z>694 else 'andesite' if d<1.4
                    else 'clay' if draw<7.8 and z>685 else 'basalt' if exposed_rib else 'tuff')
        for h in range(grade-7,grade+1):
            add[x,h,z] = material if h==grade else 'tuff' if h>=grade-3 else 'stone'

    # Remnant drop-board stop: stone cheeks once held timber planks to slow
    # flood pulses. The broken lintel is inset, not another sign or crystal.
    masonry = {}
    for x,z,n in ((1017,718,4),(1018,718,6),(1019,718,7),(1020,718,5),
                  (1019,719,5),(1020,719,4),(1021,719,3),(1017,719,3),
                  (1019,720,4),(1020,720,5),(1021,720,4),(1022,720,2)):
        h=tops[x,z]
        need((x,z) not in route, 'Siltbell cheek blocks its signed path')
        for y in range(h+1,h+n+1):
            masonry[x,y,z]='polished_tuff' if y==h+n else 'deepslate_bricks'
    masonry[CROWN_WEST] = 'copper_block'
    masonry[CROWN_NORTH] = 'copper_block'
    masonry[1018,73,718] = 'dark_oak_planks'
    # Verify all authored material is physically rooted to the old bank.
    blocks = add|masonry
    roots = {p for p in blocks if any((p[0]+a,p[1],p[2]+b) in local for a,b in STEP_OFFSETS)}
    seen=set(roots)
    q=deque(roots)
    while q:
        x,y,z=q.popleft()
        for p in ((x+a,y,z+b) for a,b in STEP_OFFSETS):
            if p in blocks and p not in seen:
                seen.add(p);q.append(p)
        for p in ((x,y-1,z),(x,y+1,z)):
            if p in blocks and p not in seen:
                seen.add(p);q.append(p)
    need(seen == blocks.keys() and len(roots)>70, 'Disconnected bank or floating drop-board')
    need(not old_top.keys() & tops.keys(), 'Siltbell would change an old world column')

    merged=local|blocks
    for x,y,z in feet:
        need((x,y-1,z) in merged and all((x,y+i,z) not in merged for i in range(3)),
             f'Old obstruction or unsupported tread at {(x,y,z)}')
    need(all((u,min(y,b)+2,v) not in merged
             for (x,y,z),(a,b,c) in zip(feet,feet[1:]) if y!=b for u,v in ((x,z),(a,c))),
         'Head collides with grade transition')
    dist = {}
    for origin in CHECKPOINTS:
        before,after = vox_walk(local,origin),vox_walk(merged,origin)
        need(all(p in before and before[p]==after[p] for p in CHECKPOINTS),
             f'Siltbell changes expected freight route distances from {origin}')
        dist[origin]=after
    local_from_west = dist[WEST]
    need(BENCH in local_from_west and BENCH in dist[EAST], 'Only one approach can reach the landmark')
    need(all(p in local_from_west for p in feet), 'Signed trace not reachable')
    views = ((feet[feet.index(BENCH)-8],CROWN_WEST),(BENCH,CROWN_NORTH))
    need(all(in_view(merged,p,witness) for p,witness in views),
         'Drop-board top not visible at the close approach stances')
    columns_reached = len({p[::2] for p in local_from_west if p[::2] in tops})
    return blocks, {
        'name': NAME, 'west_contact': WEST, 'east_contact': EAST,
        'landmark_feet': BENCH,
        'new_columns': len(tops), 'reachable_new_columns': columns_reached,
        'new_blocks': len(blocks), 'old_columns_modified': 0,
        'trace_steps': len(feet)-1, 'west_to_landmark_dry_steps': local_from_west[BENCH],
        'east_to_landmark_dry_steps': dist[EAST][BENCH],
        'unchanged_freight_comparisons': len(CHECKPOINTS)**2,
        'visible_landmark_witnesses': views,
        'native_visual_verified': False, 'activated': False,
    }


def compose(mask, prior):
    cells, proof = build(prior)
    raw = bounded_read(mask)
    job = job_for('zapdos', JOB, cells, raw)
    _, chunks = parse_job(job, sha256(raw).hexdigest(), parse_masks(strict(raw)))
    need(sum(len(c.cells) for c in chunks)==len(cells),'Sparse compiler lost blocks')
    return job, proof
