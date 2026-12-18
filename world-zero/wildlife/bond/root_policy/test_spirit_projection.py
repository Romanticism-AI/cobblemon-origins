"""Compile/run only the dormant Spirit policy against the exact Stage II root manifest."""
from argparse import ArgumentParser
from hashlib import sha256
from pathlib import Path
from subprocess import run
from tempfile import TemporaryDirectory
import json

from audit_root_policy import PINS

HERE = Path(__file__).resolve().parent


def main():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("--catalog", type=Path, required=True)
    parser.add_argument("--jdk", type=Path, required=True, help="Java 21 bin directory")
    args = parser.parse_args()
    raw = args.catalog.read_bytes()
    if sha256(raw).hexdigest() != PINS["catalog"]:
        parser.error("expected the reviewed Stage II catalog")
    rows = json.loads(raw)["registry"]
    data = "".join(f"{r['id']}\tcobblemon:{r['species'].lower()}\t{r['class']}\n" for r in rows).encode("ascii")
    if sha256(data).hexdigest() != PINS["manifest"]:
        parser.error("expected the reviewed root manifest")
    with TemporaryDirectory(prefix="origins-spirit-policy-") as temp:
        root = Path(temp)
        manifest = root / "roots.tsv"
        manifest.write_bytes(data)
        run([str(args.jdk / "javac"), "-Werror", "-Xlint:all", "-proc:none", "--release", "21",
             "-d", temp, *[str(HERE / f"{stem}.java") for stem in
                          ("RootBondPolicy", "SpiritProjection", "SpiritProjectionTest")]], check=True, timeout=30)
        run([str(args.jdk / "java"), "-cp", temp, "origins.partybond.root.SpiritProjectionTest", str(manifest)],
            check=True, timeout=20)


if __name__ == "__main__":
    main()
