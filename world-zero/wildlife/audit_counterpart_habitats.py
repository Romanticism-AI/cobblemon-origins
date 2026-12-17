"""Read-only Anvil audit: dry Zapdos/Moltres habitat, not native encounter authorization."""
from argparse import ArgumentParser
from functools import lru_cache
from hashlib import sha256
import json
from pathlib import Path
import sys
from zipfile import ZipFile
import zlib

from canonical_field_signs import PADS, materialize
from continental_hunt import compile_inputs, read
from wildlife_bridge import FLOOR

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "platform"))
from offline_anvil import parse_chunk  # noqa: E402

AIR = "minecraft:air"
COUNTERPARTS = ("zapdos", "moltres")
NO_RUNTIME = "habitat_bound_unverified_native_no_runtime"


def chunk_payload(region, cx, cz):
    slot = 4 * ((cx % 32) + 32 * (cz % 32))
    start = 4096 * int.from_bytes(region[slot:slot+3], "big")
    limit = start + 4096 * region[slot+3]
    if start < 8192 or start + 5 > limit or limit > len(region):
        raise ValueError(f"missing or invalid Anvil allocation at {cx},{cz}")
    length = int.from_bytes(region[start:start+4], "big")
    if length < 2 or start + 4 + length > limit or region[start+4] != 2:
        raise ValueError("invalid canonical zlib chunk framing")
    d = zlib.decompressobj()
    raw = d.decompress(region[start+5:start+4+length], 4 * 1024 * 1024)
    if not d.eof or d.unused_data or d.unconsumed_tail:
        raise ValueError("invalid or oversized canonical chunk stream")
    return raw


def matches_at(blocks, actual, point):
    x, y, z = point
    material = blocks.get((x, y-1, z))
    if material not in FLOOR or any(blocks.get((x, y+h, z), "air") != "air" for h in range(3)):
        return False
    return all(actual(x, y+h, z) == (f"minecraft:{material}" if h == -1 else AIR)
               for h in range(-1, 3))


def audit(catalog, routes, hunts, geometry, verification):
    receipt = json.loads(verification.read_text())
    digest = sha256(geometry.read_bytes()).hexdigest()
    if receipt.get("native_minecraft_decode") is not True or receipt.get("sha256") != digest:
        raise ValueError("requires the exact independent native-decoder archive receipt")
    source, _ = compile_inputs(catalog, routes, hunts)
    out = []
    with ZipFile(geometry) as z:
        if len(set(z.namelist())) != len(z.namelist()):
            raise ValueError("duplicate region entry")
        @lru_cache(maxsize=12)
        def region(rx, rz):
            return z.read(f"region/r.{rx}.{rz}.mca")
        @lru_cache(maxsize=128)
        def chunk(cx, cz):
            return parse_chunk(chunk_payload(region(cx//32, cz//32), cx, cz), cx, cz)
        def actual(x,y,z):
            return chunk(x//16,z//16).get((x%16,y,z%16),AIR)
        for i, (realm, row) in enumerate(zip(COUNTERPARTS, source["sites"][1:], strict=True), start=1):
            if row["realm"] != realm or row["status"] != NO_RUNTIME:
                raise ValueError("unexpected authorization scope")
            blocks = materialize(json.loads(read(hunts/(row["site"]+"-Sparse-Job.json"),
                                                row["sparse_job_sha256"])))
            points = row["candidate_feet"]
            stands = PADS[i]
            if not points or any(not matches_at(blocks, actual, p) for p in (*points,*stands)):
                raise ValueError(f"{realm}: authored candidate differs from native archive")
            clear = []
            for x,y,z0 in points:
                if all(matches_at(blocks,actual,(u,y,v))
                       for u in range(x-1,x+2) for v in range(z0-1,z0+2)):
                    clear.append((x,y,z0))
            out.append(dict(realm=realm, site=row["site"], reviewed_species=row["pokemon_id"],
                            authored_dry_candidates=len(points), exact_observation_stands=stands,
                            candidates_with_native_3x3_dry_floor=clear,
                            clear_candidates_over_four_blocks_from_all_stands=[
                                p for p in clear if all(sum((a-b)**2 for a,b in zip(p,q,strict=True))>16
                                                        for q in stands)],
                            encounter_authorized=False, runtime_tested=False))
    return dict(schema="origins.counterpart-habitat-audit.v1", native_archive_sha256=digest,
                map_only=True, emits_datapack=False, habitats=out)


def main():
    p = ArgumentParser(description=__doc__)
    for name in ("catalog","routes","hunts","geometry","verification"):
        p.add_argument("--"+name,required=True,type=Path)
    a = p.parse_args()
    print(json.dumps(audit(**vars(a)), indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
