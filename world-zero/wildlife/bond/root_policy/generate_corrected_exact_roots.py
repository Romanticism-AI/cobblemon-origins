"""Derive the exact canonical 90-root policy table from checked-in reviewed equipment coverage.

No network, mounted world, or activation. Verify the independent RootBondPolicy manifest pin before writing.
"""
from argparse import ArgumentParser
from hashlib import sha256
import json
from pathlib import Path
import re

HERE = Path(__file__).resolve().parent
COVERAGE = HERE.parents[2] / "equipment" / "corrected_signature_coverage.json"
PIN = "26e2753f32a31ae05ff8518213011003e3421b20d816711996bc3ed4769af6b8"
ROLES = {"Guardian", "Warrior", "Rogue", "Hunter", "Mage", "Priest"}


def exact_manifest(coverage=COVERAGE):
    root = json.loads(coverage.read_bytes())["roots"]
    assert set(root) == {f"F{i:03d}" for i in range(1, 91)}, "canonical root roster mismatch"
    lines = []
    for k, rows in sorted(root.items()):
        pairs = {(row["species"], row["role"]) for row in rows}
        assert len(pairs) == 1, f"inconsistent root {k}"
        species, role = pairs.pop()
        assert re.fullmatch(r"cobblemon:[a-z0-9]+", species) and role in ROLES
        lines.append(f"{k}\t{species}\t{role}\n")
    manifest = "".join(lines).encode("ascii")
    actual = sha256(manifest).hexdigest()
    assert actual == PIN, f"wrong canonical root digest {actual}"
    return manifest


if __name__ == "__main__":
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=Path)
    args = parser.parse_args()
    result = exact_manifest()
    if args.out:
        args.out.write_bytes(result)
    print(f"90 exact canonical roots: SHA256 {PIN}")
