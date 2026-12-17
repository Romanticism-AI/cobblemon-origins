"""Map-only review of alternate Ember Scrape stances; not catalogue or runtime fixtures."""
from argparse import ArgumentParser
from functools import lru_cache
from hashlib import sha256
import json
from pathlib import Path
import sys
from zipfile import ZipFile

from audit_counterpart_habitats import AIR, chunk_payload, matches_at, parse_chunk
from canonical_field_signs import PADS, materialize, retreat_route
from continental_hunt import SEEDS, read

WORLD_ZERO = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(WORLD_ZERO), str(WORLD_ZERO / "moltres")]
from blackglass_copper_hosts import NODES  # noqa: E402
from quarry_drifts import source_ashford  # noqa: E402
import sparse_world as sparse  # noqa: E402

CANDIDATES = ((-1020, 85, 609), (-1009, 87, 630), (-999, 91, 628))
MINIMUM = {"observation": 5, "pocket_path": 2, "old_road": 6, "copper": 12}


def separation(a, points):
    return min(max(abs(a[0]-b[0]), abs(a[2]-b[2])) for b in points)


def inspect(blocks, actual, proof, road):
    reserved = {
        "observation": PADS[2],
        "pocket_path": proof["east_outbound"] + proof["west_outbound"] + proof["shelter_spur"] + [proof["quiet_ledge"]],
        "old_road": [(x, y, z) for (x, z), y in road.items()],
        "copper": [p for _, host, stance, _ in NODES for p in (host, stance)],
    }
    result = []
    for x,y,z in CANDIDATES:
        feet = (x,y,z)
        footprint = [(u,y,v) for u in range(x-1,x+2) for v in range(z-1,z+2)]
        margins = {k:min(separation(p, group) for p in footprint) for k,group in reserved.items()}
        if any(margins[k]<low for k,low in MINIMUM.items()) or not all(
                matches_at(blocks,actual,p) for p in footprint):
            raise ValueError(f"alternate dry stance review failed at {feet}")
        path = retreat_route(blocks, feet, tuple(proof["field"]))
        if any(actual(a,b,c)!="minecraft:"+material for a,b,c,material in path["witnesses"]):
            raise ValueError(f"native egress differs at {feet}")
        result.append(dict(feet=feet, footprint_columns=len(footprint),
                           clearance_blocks=3, footprint_horizontal_margins=margins,
                           dry_steps_to_existing_field_junction=path["steps"]))
    return result


def audit(evidence, geometry, verification):
    job, proof, *_ = SEEDS[2]
    proof_sha, job_sha = SEEDS[2][-3:-1]
    hunts = evidence/"hunts"
    report = json.loads(read(hunts/proof,proof_sha))
    blocks = materialize(json.loads(read(hunts/(job+"-Sparse-Job.json"),job_sha)))
    mask = sparse.bounded_read(evidence/"continent/Continental-Masks.json.gz")
    _, road = source_ashford(evidence/"macro/emberwell-cinderline",sha256(mask).hexdigest(),
                             sparse.parse_masks(sparse.strict(mask)))
    digest = sha256(geometry.read_bytes()).hexdigest()
    receipt = json.loads(verification.read_text())
    if receipt.get("native_minecraft_decode") is not True or receipt.get("sha256") != digest:
        raise ValueError("must use the independently decoded matching region archive")
    with ZipFile(geometry) as archive:
        if len(archive.namelist())!=len(set(archive.namelist())):
            raise ValueError("duplicate archive entry")

        @lru_cache(maxsize=8)
        def region(rx,rz):
            return archive.read(f"region/r.{rx}.{rz}.mca")

        @lru_cache(maxsize=48)
        def chunk(cx,cz):
            return parse_chunk(chunk_payload(region(cx//32,cz//32),cx,cz),cx,cz)

        def actual(x,y,z):
            return chunk(x//16,z//16).get((x%16,y,z%16),AIR)

        measured = inspect(blocks,actual,report,road)
    return dict(schema="origins.ember-alternate-stance-review.v1", candidates_only=True,
                catalogue_unchanged=True, encounter_authorized=False, runtime_tested=False,
                source_job_sha256=job_sha, native_archive_sha256=digest, candidates=measured)


if __name__ == "__main__":
    p = ArgumentParser(description=__doc__)
    for key in ("evidence", "geometry", "verification"):
        p.add_argument("--"+key, required=True, type=Path)
    print(json.dumps(audit(**vars(p.parse_args())),sort_keys=True,indent=2))
