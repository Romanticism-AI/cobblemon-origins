#!/usr/bin/env bash
# Exact serial native terrain lineage after final Iceglass; never install.
set -euo pipefail
B="$1"; F="$2"; OUT="$3"; JAR="$4"
mkdir -p "$OUT"
M="$B/continent/Continental-Masks.json.gz"
C="$B/catalog.json"
S="$B/release/Late-Three-Realm-Routes.json"
SHA() { echo "$1  $2" | sha256sum -c -; }
SHA bdadaf55ef4df4ccda0394f892fd7f2b82d9dbc2249dd99318164fbd741c1a6c "$F/final-iceglass.zip"
python3 -B world-zero/continental/reedlock_fen_final_bank.py "$F/final-iceglass.zip" "$M" "$C" "$OUT/reedlock.zip" "$OUT/reedlock-codec.zip" > "$OUT/reedlock-local.json"
SHA 24c9561a652ecb610b38a2ce44e987c012339c8c3be87c5d65126dc2c80b41f9 "$OUT/reedlock.zip"
python3 -B world-zero/qa/verify_anvil_with_minecraft.py "$OUT/reedlock-codec.zip" --server-jar "$JAR"
python3 -B world-zero/continental/moraine_shelf_final_lee.py "$OUT/reedlock.zip" "$M" "$C" "$OUT/moraine.zip" "$OUT/moraine-codec.zip" > "$OUT/moraine-local.json"
SHA e993a7348ad6efa087432d34cc76c6fa9ea31a81c3a65ffb6c7af13aaf74e2b0 "$OUT/moraine.zip"
python3 -B world-zero/qa/verify_anvil_with_minecraft.py "$OUT/moraine-codec.zip" --server-jar "$JAR"
python3 -B world-zero/moltres/ashford_channel_final_ash_cave.py "$OUT/moraine.zip" "$M" "$C" "$OUT/ashford.zip" "$OUT/ashford-codec.zip" > "$OUT/ashford-local.json"
SHA 860dad885aa3fc86202c126d61e4428b0e809362099a6ca259ee3e3daa539a06 "$OUT/ashford.zip"
python3 -B world-zero/qa/verify_anvil_with_minecraft.py "$OUT/ashford-codec.zip" --server-jar "$JAR"
python3 -B world-zero/qa/verify_ashford_channel_final_ash_cave.py "$OUT/moraine.zip" "$OUT/ashford.zip" "$S" > "$OUT/three-realm-routes.json"
# V3 independently guarded skylight candidate; V2 remains visually/safety held.
python3 -B world-zero/moltres/ashford_channel_final_ash_cave_v3.py "$OUT/moraine.zip" "$M" "$C" "$OUT/ashford-v3.zip" "$OUT/ashford-v3-codec.zip" > "$OUT/ashford-v3-local.json"
SHA f410ab4f2ab4b726e3e6a689b60481e3784541ac33e6ff3b9f28fdd5dbad6d8a "$OUT/ashford-v3.zip"
python3 -B world-zero/qa/verify_anvil_with_minecraft.py "$OUT/ashford-v3-codec.zip" --server-jar "$JAR"
python3 -B world-zero/qa/verify_ashford_channel_final_ash_cave_v3.py "$OUT/moraine.zip" "$OUT/ashford-v3.zip" "$S" > "$OUT/three-realm-v3-routes.json"
