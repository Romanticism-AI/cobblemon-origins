"""Optional Dove Gully face study: replace only surfacing in the exact windbreak job."""
from argparse import ArgumentParser
from collections import Counter
from hashlib import sha256
from math import atan2
from pathlib import Path
import json

from dove_gully_native_join import stance_graph
from dove_gully_windbreak import need, sparse, unpack, job_for, tops, trace

BASE_SHA = '6b67fdb1bd60f7363a2172b128903c8ce95a99771e8d914fd4f8660f9b6bc7f9'
# Three finite seam faces, not world noise: angular fragmented northern
# buttress, warm erosional notch, and a flatter gray southern scree fan.
# Coordinates are block centers in the survey-side portion of the windbreak.
# (x, z, x-radius, z-radius, lateral drift, material).
FACIES = (
    (-1708, 870, 8, 5, .36, 'basalt'),
    (-1699, 874, 4, 3, -.44, 'blackstone'),
    (-1715, 876, 4, 7, .40, 'blackstone'),
    (-1710, 883, 8, 4, -.46, 'tuff'),
    (-1701, 885, 6, 4, -.33, 'tuff'),
    (-1708, 888, 5, 3, .31, 'cobblestone'),
    (-1717, 881, 4, 4, .30, 'tuff'),
)
VIEWS = {
    'north-shoulder': ((-1710, 104, 877), (-1705, 105, 868)),
    'south-scree': ((-1710, 104, 877), (-1710, 105, 883)),
    'ash-pocket': ((-1710, 104, 877), (-1704, 105, 877)),
    'survey-end-wall': ((-1710, 104, 877), (-1715, 105, 877)),
}


def dress(original):
    """Preserve every voxel position; subdivide exposed faces into connected deposits."""
    top = tops(original)
    result = dict(original)
    for (x, y, z), material in original.items():
        if not -1728 <= x <= -1692 or not 863 <= z <= 893:
            continue
        depth = top[x,z] - y
        exposed = depth <= 1 or any((x+dx,y,z+dz) not in original and (x+dx,z+dz) in top
                                    for dx,dz in ((0,1),(0,-1),(1,0),(-1,0)))
        if not exposed or depth > 5 or material == 'calcite':
            continue
        for u,v,rx,rz,drift,rock in FACIES:
            long = (z-v)/rz
            cross = (x-u-drift*(z-v))/rx
            # The lower part of each lobe tapers; the exposed ash is
            # deliberately retained between lobes and through the bend.
            if cross*cross + long*long + (depth/7)**2 <= 1:
                result[x,y,z] = rock
                break
    return result


def build(mask, source, out):
    raw = sparse.bounded_read(mask)
    mask_sha = sha256(raw).hexdigest()
    masks = sparse.parse_masks(sparse.strict(raw))
    original_raw = sparse.bounded_read(source)
    need(sha256(original_raw).hexdigest() == BASE_SHA, 'expected exact Windbreak v1')
    original = unpack(sparse.strict(original_raw), mask_sha, masks)
    dressed = dress(original)
    need(dressed.keys() == original.keys(), 'surface study changed collision')
    need(stance_graph(dressed) == stance_graph(original), 'surface study changed dry stance set')
    changes = Counter(dressed[q] for q in original if dressed[q] != original[q])
    need(0 < sum(changes.values()) <= len(original)//12, 'candidate rewrote more than the local exposures')
    surface = tops(original)
    readings = {}
    for name,(stand,expected) in VIEWS.items():
        x,y,z = stand
        origin = x+.5,y+1.62,z+.5
        az = atan2(expected[2]-z,expected[0]-x)
        radial = [trace(original,surface,origin,az+a,0,20) for a in (-.12,-.06,0,.06,.12)]
        need(all(q in original and not gaps for q,d,gaps in radial), 'sample escaped authored windbreak')
        reading = dict(hits=[q for q,_,_ in radial], distances=[d for _,d,_ in radial],
                       before=[original[q] for q,_,_ in radial], after=[dressed[q] for q,_,_ in radial])
        readings[name] = reading
    need(readings['north-shoulder']['after'].count('basalt') >= 3, 'north cue not in approach cone')
    need(readings['south-scree']['after'].count('tuff') >= 3, 'south cue not in approach cone')
    need(readings['survey-end-wall']['after'].count('blackstone') >= 3, 'dark rib not in the survey cone')
    need(readings['ash-pocket']['before'] == readings['ash-pocket']['after'], 'ash recess lost')
    job = job_for('moltres','dove_windbreak',dressed,raw)
    need(unpack(job,mask_sha,masks) == dressed, 'serialized material study drifted')
    out.mkdir(exist_ok=False)
    payload = json.dumps(job,separators=(',',':'))+'\n'
    (out/'Dove-Gully-Windbreak-Surface-Study-REPLACE-ONLY.json').write_text(payload)
    result = dict(schema='origins/dove-gully-windbreak-surface-study/1', baselineSha256=BASE_SHA,
                  candidateSha256=sha256(payload.encode()).hexdigest(), changedByMaterial=dict(changes),
                  collisionPreserved=True, dryStancesPreserved=True, occupiedVoxels=len(original), authoredColumns=len(surface),
                  eyeSamples=readings, additive=False, install=False, clientVerified=False,
                  spawnAuthority=False)
    (out/'Dove-Gully-Windbreak-Surface-Study-Review.json').write_text(json.dumps(result,indent=2,sort_keys=True)+'\n')
    return result


if __name__=='__main__':
    p=ArgumentParser(description=__doc__)
    for name in ('mask','source','out'):
        p.add_argument('--'+name,required=True,type=Path)
    a = p.parse_args()
    print(json.dumps(build(a.mask,a.source,a.out),indent=2))
