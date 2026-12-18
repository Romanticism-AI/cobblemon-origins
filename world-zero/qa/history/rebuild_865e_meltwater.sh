#!/usr/bin/env bash
# Offline companion to the exact 865e rebuild, not an installer or game test.
set -euo pipefail
[[ $# == 5 ]] || {
  echo "Usage: $0 GIT_CHECKOUT EXACT_865e_ZIP HISTORICAL_HUNTS_DIR CONTINENTAL_MASKS_JSON_GZ NEW_OUTPUT_DIRECTORY" >&2
  exit 64
}
repo=$(realpath -e -- "$1")
dry=$(realpath -e -- "$2")
hunts=$(realpath -e -- "$3")
mask=$(realpath -e -- "$4")
out=$(realpath -m -- "$5")
commit=013322729f84561e0c8d88d2d443dc4a4c872925
check(){ printf '%s  %s\n' "$1" "$2" | sha256sum -c -; }
[[ $(GIT_NO_REPLACE_OBJECTS=1 git -C "$repo" rev-parse "$commit^{tree}") == daa669bcb02785ae9d2d0b967254c7c0ab065786 ]]
[[ ! -e "$out" && ! -L "$out" ]]
check 865e134ae41bb38956b0c450110a9efe687b150a314ac51c755fcec0c727f2f6 "$dry"
check 823274f6aa44502162a47d7daa4042bad57d4af3309884aa998cbb36fd9c1155 "$hunts/Frostpine-Hollow-Sparse-Job.json"
check aac2c18bd2fbbe0c2ae55d17512739e1d9ac3ccf732f6f555fa1c56673f4e4f2 "$hunts/Frostpine-Hollow-Proof.json"
[[ $(gzip -dc -- "$mask" | sha256sum | cut -d' ' -f1) == 7c98557263b003b069171d5923f07ac39300d8725d710da63dd6f4cd78b2ea2c ]]
python3 -c 'import sys; assert sys.version_info[:2]==(3,12)'
mkdir -- "$out"
tmp=$(mktemp -d -- "$out/meltwater-build.XXXXXXXX")
trap 'rm -rf -- "$tmp"' EXIT
mkdir -p "$tmp/source" "$tmp/proofs/continent"
ln -s -- "$hunts" "$tmp/proofs/hunts"
ln -s -- "$mask" "$tmp/proofs/continent/Continental-Masks.json.gz"
export TZ=UTC LC_ALL=C.UTF-8 TMPDIR="$tmp"
GIT_NO_REPLACE_OBJECTS=1 git -C "$repo" archive "$commit" world-zero | tar xf - -C "$tmp/source"
cd "$tmp/source"
python3 world-zero/qa/gameplay/reviewed_rehearsal.py "$dry" > "$tmp/reviewed-fixture.json"
check 87b3aede68e1293166d386321fd8e4b1a42a49b6e7f3cb70e2f1c3670b96add9 "$tmp/reviewed-fixture.json"
ORIGINS_EVIDENCE_ROOT="$tmp/proofs" ORIGINS_FROSTPINE_MELTWATER_REHEARSAL="$dry" \
  python3 world-zero/continental/test_frostpine_meltwater_fixture.py 2>&1 | tee "$out/hydrology-test.log"
wet="$tmp/ORIGINS-Lower-Meltwater-Pocket-Private-OFF.zip"
marker="$tmp/Lower-Meltwater-Marker-Hosted-OFF.zip"
python3 world-zero/continental/frostpine_meltwater_fixture.py "$wet" --hunts "$hunts" --rehearsal "$dry" --mask "$mask"
check a73dbeac51acbd04810eda49860e1a80cc31a76b2fec14563864d053630721aa "$wet"
export PYTHONPATH=world-zero:world-zero/platform:world-zero/moltres
ORIGINS_WET_FIXTURE="$wet" \
  python3 -m unittest discover -s world-zero/continental -p test_meltwater_surface_marker.py 2>&1 | tee "$out/marker-test.log"
python3 world-zero/continental/meltwater_surface_marker.py "$marker" --wet-fixture "$wet"
check 7884ee21d048b3799b3512507abeb765de74beca15feac876d1ad79ef3cee040 "$marker"
mv -- "$tmp/reviewed-fixture.json" "$wet" "$marker" "$out/"
