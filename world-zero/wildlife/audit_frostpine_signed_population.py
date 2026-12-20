"""Decode the exact OFF-only Frostpine signed population archive and source bed."""
from argparse import ArgumentParser
from collections import Counter
from functools import lru_cache
from hashlib import sha256
import json
from pathlib import Path
from zipfile import ZipFile

from audit_counterpart_habitats import AIR, chunk_payload, parse_chunk
from canonical_hunt_pilot import STAND, TRIAL
from canonical_field_signs import materialize

ARCHIVE = "7d97418dc9b03260279063aeb79fc2275567670792404ec4151fa73f9cfeca95"
REGION = "38e6fa59c53dbeb7f860bb6b46997c17cf72fc5de69c6b4880d5725f33972b40"
SPARSE = "823274f6aa44502162a47d7daa4042bad57d4af3309884aa998cbb36fd9c1155"
CATALOG = "4c547803542a6755e661988d5627c7a778b4af85e32e0339c338b653432484b2"
MEMBER = "region/r.-3.-1.mca"


def exact(raw, digest, label):
    if sha256(raw).hexdigest() != digest:
        raise ValueError(f"Wrong Frostpine {label} pin")
    return raw


def audit(archive, sparse, catalog):
    exact(catalog.read_bytes(), CATALOG, "catalog")
    authored = materialize(json.loads(exact(sparse.read_bytes(), SPARSE, "sparse job")))
    with ZipFile(archive) as z:
        exact(archive.read_bytes(), ARCHIVE, "archive")
        if Counter(z.namelist())[MEMBER] != 1:
            raise ValueError("Missing or duplicate signed Frostpine member")
        raw = exact(z.read(MEMBER), REGION, "region")
    x, y, z = TRIAL

    @lru_cache(maxsize=4)
    def chunk(cx, cz):
        if (cx // 32, cz // 32) != (-3, -1):
            raise ValueError("Frostpine probe escaped signed region")
        return parse_chunk(chunk_payload(raw, cx, cz), cx, cz)

    for xx, yy, zz in [STAND, *((i, y, j) for i in range(x-1, x+2) for j in range(z-1, z+2))]:
        c = chunk(xx//16, zz//16)
        for dy in range(-1, 3):
            want = "andesite" if dy == -1 else "air"
            if authored.get((xx, yy+dy, zz), "air") != want or c.get(
                    (xx%16, yy+dy, zz%16), AIR) != f"minecraft:{want}":
                raise ValueError("Authored and native signed Frostpine footing differ")
    return {"archiveSha256": ARCHIVE, "regionMember": MEMBER, "regionSha256": REGION,
            "sparseSha256": SPARSE, "catalogSha256": CATALOG, "bed": TRIAL, "stand": STAND,
            "andesiteBedSupports": 9, "clearBedCells": 27, "andesiteStandSupports": 1,
            "clearStandCells": 3, "exactDecodedChunkCount": chunk.cache_info().currsize,
            "nativeServerOrPlayerObserved": False}


if __name__ == "__main__":
    args = ArgumentParser(description=__doc__)
    for name in ("archive", "sparse", "catalog"):
        args.add_argument(f"--{name}", type=Path, required=True)
    print(json.dumps(audit(**vars(args.parse_args())), indent=2))
