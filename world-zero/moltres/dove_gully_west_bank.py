"""Private dry western bank for Dove Gully; never replaces or installs terrain."""
from __future__ import annotations

from argparse import ArgumentParser
from collections import Counter, defaultdict, deque
from hashlib import sha256
from itertools import product
import json
import math
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'continental'))
from freight_and_outwash import job_for
from ashford_channel import approved_redwash, chain, construct, sparse

ROUTE_SHA = 'accb8a11330ad05c3afcb207263fa34109f144886d063d9bc0e1048c103fd606'
CENTER = (-1555, 98, 839)
STOPS = (-22, -10, 0, 10, 22)
RAY_LABELS = tuple(product((-15, 0, 15), (-6, 0, 6)))


def require(ok, message):
    if not ok:
        raise ValueError(message)


def smooth(t):
    t = min(1, max(0, t))
    return t * t * (3 - 2 * t)


def tops(blocks):
    surface = {}
    for x, y, z in blocks:
        surface[x, z] = max(y, surface.get((x, z), -65))
    return surface


def make_bank(surface):
    """Incised toe, sloping talus and a distant opposing scarp with a saddle.

    Irregular banks are shaped by explicit control profiles in cross-section.
    The toe tracks the exact existing west rim without editing its blocks.
    """
    rows = defaultdict(dict)
    for (x, z), height in surface.items():
        rows[z][x] = height
    new = {}
    for z in range(744, 957):
        require(bool(rows[z]), f'west rim absent at z={z}')
        west = min(rows[z])
        # Rounded footprint: turn into the older ribbon in a pair of broad
        # upstream/downstream tapered noses, not a constant-width wall.
        width = round(88 * math.sqrt(max(0, 1 - ((z - 849) / 108)**2))
                      + 4 * math.sin((z - 815) / 14))
        # Existing contour has isolated high basalt teeth. A median of the
        # closest 5 bank edges avoids extruding those teeth across the valley.
        edge_heights = [rows[v][min(rows[v])] for v in range(z - 2, z + 3) if rows[v]]
        edge = sorted(edge_heights)[len(edge_heights) // 2]
        saddle = 13 * math.exp(-((z - 821) / 12)**2)
        crest = 119 + 8 * math.sin((z - 789) / 31) - saddle
        for d in range(1, width + 1):
            x = west - d
            require((x, z) not in surface, 'would overwrite an old column')
            # Dry trough near the existing seam, spreading scree, then a
            # distant joined crest and gently falling outer shoulder.
            floor = edge - 3.4 * math.sin(math.pi * min(1, d / 20))
            profile = floor + (crest - floor) * smooth((d - 11) / 48)
            profile -= 4.5 * smooth((d - 62) / 28)
            warp = (1.15 * math.sin((x + 2 * z) / 10) + .66 * math.sin((z - x) / 7))
            top = round(profile + warp * smooth(d / 11))
            for y in range(top - 8, top + 1):
                # Shared inclination and intermittent ledge ribbons; no
                # random speckle, wet blocks, furniture or ore.
                layer = y + (x + 1600) * .082 + (z - 845) * .13 + 1.25 * math.sin((z - 845) / 22)
                if 89.4 <= layer <= 90.45 + .7 * math.sin(x / 19):
                    material = 'calcite'
                elif 104.5 <= layer <= 109.5:
                    material = 'tuff' if layer < 107.6 else 'basalt'
                elif layer >= 122 or layer <= 85:
                    material = 'basalt'
                else:
                    material = 'terracotta'
                if y == top and d <= 11:
                    material = 'terracotta'
                new[x, y, z] = material
    require(bool(new), 'terrain proposal is empty')
    return new


def trace(blocks, surface, origin, heading, pitch, limit=140):
    v = (math.cos(heading)*math.cos(pitch), math.sin(pitch), math.sin(heading)*math.cos(pitch))
    q = [math.floor(x) for x in origin]
    step = [1 if x > 0 else -1 for x in v]
    dt = [abs(1/x) if x else math.inf for x in v]
    t = [((a + (c > 0)) - b)/c if c else math.inf for a, b, c in zip(q, origin, v)]
    distance = 0.
    unauthored = 0
    while distance <= limit:
        if (q[0], q[2]) not in surface:
            unauthored += 1
        if tuple(q) in blocks:
            return (tuple(q), round(distance, 3), unauthored)
        i = min(range(3), key=t.__getitem__)
        distance = t[i]
        q[i] += step[i]
        t[i] += dt[i]
    return (None, float(limit), unauthored)


def eye_review(blocks, surface, stands):
    checked = {}
    for off, (x, y, z) in zip(STOPS, stands):
        eye = (x + .5, y + 1.62, z + .5)
        heading = math.atan2(839.5 - eye[2], -1548.5 - eye[0])
        checked[off] = {}
        for name, az in (('inward', heading), ('reverse', heading + math.pi)):
            checked[off][name] = [
                trace(blocks, surface, eye, az + math.radians(yaw), math.radians(pitch))
                for yaw, pitch in RAY_LABELS]
    return checked


def distance_field(surface, stand, minimum_x, maximum_x):
    """Independent four-neighbour dry grade at corridor-top terrain."""
    x, y, z = stand
    require(surface.get((x,z)) == y-1, 'invalid road start for distance field')
    distances = {(x,z):0}
    todo = deque([(x,z)])
    while todo:
        x,z = todo.popleft()
        for u,v in ((x-1,z),(x+1,z),(x,z-1),(x,z+1)):
            if minimum_x <= u <= maximum_x and (u,v) in surface and (u,v) not in distances:
                if abs(surface[u,v] - surface[x,z]) <= 1:
                    distances[u,v] = distances[x,z] + 1
                    todo.append((u,v))
    return distances


def connected_columns(columns):
    pending = set(columns)
    todo = [pending.pop()]
    while todo:
        x, z = todo.pop()
        for key in ((x-1,z),(x+1,z),(x,z-1),(x,z+1)):
            if key in pending:
                pending.remove(key)
                todo.append(key)
    return not pending


def build(mask, redwash, redwash_proof, route_receipt, out):
    raw = sparse.bounded_read(mask)
    mask_sha = sha256(raw).hexdigest()
    masks = sparse.parse_masks(sparse.strict(raw))
    red_raw, red_proof = (sparse.bounded_read(p) for p in (redwash, redwash_proof))
    require(sha256(red_proof).hexdigest() ==
            '64d9a3adef97cc48cd37ec83c345bfac8e7051369135a7c8599078ccfd82f708',
            'wrong exact Redwash proof')
    old_red, old_tops, red_path = approved_redwash(
        sparse.strict(red_raw), mask_sha, masks, sparse.strict(red_proof), sha256(red_raw).hexdigest())
    corridor, path, side, lookout, _, _ = construct(old_red, old_tops, red_path)
    route_raw = sparse.bounded_read(route_receipt)
    require(sha256(route_raw).hexdigest() == ROUTE_SHA, 'wrong exact Ashford proof')
    evidence = sparse.strict(route_raw)
    for route, key in ((path, 'main_route'), (side,'optional_route'), (lookout, 'lookout_route')):
        require(route == list(map(tuple,evidence[key])), f'authored {key} drifted')

    baseline = old_red | corridor
    base_top = tops(baseline)
    patch = make_bank(base_top)
    patch_top = tops(patch)
    require(not (set(patch_top) & set(base_top)), 'existing terrain would change')
    require(connected_columns(patch_top), 'new bank is disconnected')
    final = baseline | patch
    final_top = base_top | patch_top
    for route, name in ((path, 'road'), (side, 'branch'), (lookout, 'lookout')):
        chain(final, route, name)
    index = path.index(CENTER)
    stands = [path[index + off] for off in STOPS]
    checks = [path[index + off] for off in (-78, -48, -22, 0, 22, 64, 96)]
    differences = []
    for a in checks:
        before = distance_field(base_top, a, -2000, -1380)
        after = distance_field(final_top, a, -2000, -1380)
        for x, y, z in checks:
            if before[x,z] != after[x,z]:
                differences.append((a, (x,y,z), before[x,z], after[x,z]))
    require(not differences, f'cross-section introduced road shortcuts: {differences[:4]}')
    before, after = eye_review(baseline, base_top, stands), eye_review(final, final_top, stands)
    old_categories = Counter()
    for off in STOPS:
        require(before[off]['inward'] == after[off]['inward'], f'inward view changed at stop {off}')
        for (old, _, gone), (q, _, gaps) in zip(before[off]['reverse'], after[off]['reverse']):
            old_categories['reverseMissWithUnauthored'] += old is None and bool(gone)
            old_categories['reverseHitWithoutUnauthored'] += q is not None and not gaps
            old_categories['reverseHitNewBank'] += q in patch
        q, distance, missing = after[off]['reverse'][4]
        require(q is not None and 20 <= distance <= 95 and not missing,
                f'center reverse ray failed at {off}: {(q,distance,missing)}')
    require(old_categories['reverseMissWithUnauthored'] == 38, 'reviewed baseline eye-ray result drifted')
    require(old_categories['reverseHitWithoutUnauthored'] >= 36, f'wide views too open: {old_categories}')
    require(old_categories['reverseHitNewBank'] >= 28, f'new bank barely seen: {old_categories}')
    # Preserve sky above both banks; this is an open cut, not an artificial tunnel.
    for x,y,z in stands:
        require(not any((x,h,z) in final for h in range(y, min(y+40,319))), 'road acquired a roof')
    job = job_for('moltres', 'dove_gully_bank', patch, raw)
    _, chunks = sparse.parse_job(job, mask_sha, masks)
    out.mkdir(parents=True, exist_ok=False)
    (out / 'dove-gully-bank-job.json').write_text(json.dumps(job,separators=(',',':'))+'\n')
    digest = sha256((out / 'dove-gully-bank-job.json').read_bytes()).hexdigest()
    proof = dict(schema='origins/dove-gully-west-bank/1', baselineRouteSHA256=ROUTE_SHA,
                 candidateJobSHA256=digest, oldColumnsPreserved=len(base_top),
                 addedColumns=len(patch_top), addedBlocks=len(patch), selectedChunks=len(chunks),
                 checkedRoadDistancesUnchanged=len(checks)**2, inwardRaysUnchanged=45,
                 reverseRaySummary=dict(old_categories), activation=False,
                 serverVerified=False, clientVerified=False, nativeAnvilHostChecked=False,
                 scope='Offline exact Ashford corridor recipe and exact mask; merged save and client not tested',
                 stops=[dict(off=off, stand=p, reverseEyesBefore=before[off]['reverse'],
                             reverseEyesAfter=after[off]['reverse']) for off,p in zip(STOPS,stands)])
    (out/'dove-gully-bank-proof.json').write_text(json.dumps(proof,indent=2)+'\n')
    return proof


if __name__ == '__main__':
    parser = ArgumentParser(description=__doc__)
    for name in ('mask','redwash','redwash-proof','route-receipt','out'):
        parser.add_argument('--'+name,type=Path,required=True)
    args = parser.parse_args()
    print(json.dumps(build(args.mask,args.redwash,args.redwash_proof,args.route_receipt,args.out)))
