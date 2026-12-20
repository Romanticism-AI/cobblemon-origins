#!/usr/bin/env bash
set -euo pipefail
src=$1; catalog=$2; jar=$3; java=$4
[[ $(sha256sum "$catalog"|cut -d' ' -f1) == 4c547803542a6755e661988d5627c7a778b4af85e32e0339c338b653432484b2 ]]
[[ $(sha256sum "$jar"|cut -d' ' -f1) == e3bc55693e93cda0188f2e60aea28113fc647c5e85a15fa3d1b347349231b4bb ]]
cd "$src"
test ! -e world-zero/build
p(){ echo "=== $(date -u +%FT%TZ) $1"; python3 "world-zero/$@"; }
a=world-zero/build/articuno; c=world-zero/build/continent; m=world-zero/build/macro; n=world-zero/build/neutral; l=world-zero/build/landmarks; h=world-zero/build/hunts; d=world-zero/build/dungeons; f=world-zero/build/fields; r=world-zero/build/regions; v=world-zero/build/canonical-runtime
p build_world_lab.py --output-dir "$a" --training-catalog "$catalog" --java "$java" --server-jar "$jar" --frostwake --full-zapdos --full-moltres
p build_profession_trial.py --lab "$a" --output-dir world-zero/build/profession-proof --catalog "$catalog"
p build_continent_stage.py --output-dir "$c" --lab "$a" --java "$java" --server-jar "$jar"
p build_macro_corridors.py --continent "$c" --output-dir "$m" --lab "$a" --java "$java" --server-jar "$jar"
p continental/threshold_archive.py --mask "$c/Continental-Masks.json.gz" --out "$n"
p build_canonical_landmarks.py --continent "$c" --macro "$m" --neutral "$n" --out "$l"
p build_hunt_terrain.py --continent "$c" --macro "$m" --landmarks "$l" --out "$h"
# This script executes the immutable 271c5ad source selected by rebuild_865e.sh.
# Its original CLI has no --historical-replay flag; that flag belongs only to
# current-source producers asked to emit an older presentation.
p wildlife/continental_hunt.py --catalog "$catalog" --routes "$c/Continental-Routes.json" --hunts "$h" --report "$h/Continental-Habitats.json" --private-warning-trial "$h/ORIGINS-Frostpine-Warning-OFF.zip"
p build_dungeon_terrain.py --continent "$c" --macro "$m" --landmarks "$l" --out "$d"
p build_wilderness_fields.py --continent "$c" --macro "$m" --landmarks "$l" --hunts "$h" --dungeons "$d" --neutral "$n" --out "$f"
mkdir -p "$r" world-zero/build/private-rehearsal
p build_region_preview.py --continent "$c" --macro "$m" --neutral "$n" --landmarks "$l" --hunts "$h" --dungeons "$d" --fields "$f" --output "$r/ORIGINS-Continental-Geometry.zip" --java "$java" --server-jar "$jar"
p build_private_runtime_trial.py --landmarks "$l" --neutral "$n" --dungeons "$d" --catalog "$catalog" --out "$v" --core "$a/ORIGINS-World-Zero-1.21.1.zip" --java "$java" --server-jar "$jar" --evidence-root world-zero/build --region-proof "$r/Region-Preview-Verification.json"
p build_private_rehearsal_save.py --java "$java" --server-jar "$jar" --regions "$r/ORIGINS-Continental-Geometry.zip" --proof "$r/Region-Preview-Verification.json" --runtime "$v/ORIGINS-Private-Canonical-Runtime.zip" --out world-zero/build/private-rehearsal/ORIGINS-Private-Rehearsal.zip
sha256sum world-zero/build/private-rehearsal/ORIGINS-Private-Rehearsal.zip
