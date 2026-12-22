#!/usr/bin/env bash
# Recover exact previously published OFF native world; not an installation.
# First run recover_current_72_geometry.sh to produce stage33 and wet72.
set -euo pipefail
if [[ $# != 5 ]]; then echo 'usage: recover_dec22_macro_geometry.sh RECOVERED72_DIR MASK.json.gz COBBLEMON.jar NEW_OUTPUT_DIR [early|macro|ecotone]' >&2; exit 2; fi
L=$(realpath -e "$1"); M=$(realpath -e "$2"); J=$(realpath -e "$3"); D=$(realpath -m "$4"); scope=$5
cd "$(dirname "$0")/../.."; mkdir -p "$D"
W=world-zero; E=$W/qa/evidence
export PYTHONPATH="$PWD/$W:$PWD/$W/platform:$PWD/$W/continental:$PWD/$W/qa:$PWD/$W/economy:$PWD/$W/moltres:$PWD/$W/wildlife:$PWD/$W/articuno:$PWD/$W/zapdos:$PWD/$W/wildlife/renewable_population:$PWD/$W/art"
check(){ printf '%s  %s\n' "$1" "$2" | sha256sum -c -; }
need(){ check "$2" "$D/$1.zip"; }
run(){ local name=$1 hash=$2 source=$3; shift 3; if [ ! -f "$D/$name.zip" ]; then echo "NOW $name"; python3 -B "$W/$source" "$@" >"$D/$name.json"; fi; need "$name" "$hash"; }
check cb094dbb983a16ec2381f7ba904d0d0c5e4965dca66744402ec6c1d7f3d4ee4e "$L/wet-stage33.zip"
check 6dfe3fce93b0a29e39cdff04049b9223f3463d0dbb255a720923a0099f0609ba "$L/wet72.zip"
check 6b1c4fc1ea08f957619ded766040073577c012febd0fca04af5c1bf21ea71658 "$M"
check 77c4866b2e4c38afb488ed09b62ffd2729ce291dc793fca9c055c087f0b03978 "$J"
run rimewood e56e586c893360f3008653ddf42cd964f43aefd5d36e1dd6b3c5fc35c674388e continental/rimewood_coldwater_pool.py "$L/wet72.zip" "$D/rimewood.zip" "$D/rimewood-codec.zip"
run marsh 634e863b772e1933a68f5a5699ff2c46e35365c79398818dcf4c0e770924f601 zapdos/rushwater_marsh_backswale.py "$D/rimewood.zip" "$D/marsh.zip" "$D/marsh-codec.zip"
run mid-v2 76582ba2b946f2ea1f1703202e3daa57b1d1d71f556873cd2c3757f789c788ab continental/mid_corridor_landform_infill.py "$D/marsh.zip" "$M" "$D/mid-v2.zip"
run mid-v3 2dd379e9e8efa26bdab0bfa9ea1983d0e6e2df56b9a6fa55c7631cee8078b9eb continental/mid_corridor_graded_entrances.py "$D/marsh.zip" "$D/mid-v2.zip" "$D/mid-v3.zip"
run mid-v4 16b5ebc1c8595d6b26d3033f5e4f05e0c6e89483b237bf88ea016b8039f03889 continental/mid_corridor_entrance_materials.py "$D/marsh.zip" "$D/mid-v3.zip" "$D/mid-v4.zip"
run mid-v5 41850ef902fabff4d4a7724025c59e44319995e19a267d72e594305cb2cee55a continental/mid_corridor_silhouette_features.py "$D/marsh.zip" "$D/mid-v4.zip" "$D/mid-v5.zip"
run early-v2 723e9b1b9cd8981648bf96be22c3784fb0a1f083b83a43361fa53929ac586a3a continental/early_corridor_landform_infill.py "$D/mid-v5.zip" "$M" "$D/early-v2.zip"
run nursery a5194d0e425aa95e89dba207320c647ec14b8c45fe4407a5858473f0093b4c9b economy/author_capture_nursery_infrastructure.py "$J" "$L/wet-stage33.zip" "$D/nursery.zip" "$D/nursery-proof.json"
run nursery-rimewood 564377487920d0320d994324ef255a5154a72afce8f6817ee5972a9bd99d4d26 economy/compose_capture_nursery_rimewood_review.py "$L/wet-stage33.zip" "$D/rimewood.zip" "$D/nursery.zip" "$D/nursery-rimewood.zip" "$D/nursery-rimewood-proof.json"
run early-combined 26c2773e3a4fa7be5825e8bdd3032dbea3249d426052eaef13268988c0d14d1a continental/compose_early_nursery_world_review.py "$D/rimewood.zip" "$D/nursery-rimewood.zip" "$D/early-v2.zip" "$D/early-combined.zip"
run early-landmarks 3a2d1b8e4192121a1d121a8d27169aef06af604a35e7d5f43096cc4795ab7434 continental/early_gate_landmark_composition.py "$D/mid-v5.zip" "$D/early-combined.zip" "$D/early-landmarks.zip"
[[ "$scope" == early ]] && exit 0
GUARD=$E/Dec22-Macro-Protected-Horizontal-Columns-OFF.json
check d48c70b2ae1f1e77ba83bdb2457aa14fbd7552fee0ce7b37119da23d117fc460 "$GUARD"
if [ ! -f "$D/surface.npz" ]; then python3 -B "$W/continental/macro_native_surface_plan.py" "$D/early-landmarks.zip" "$M" "$GUARD" "$D/surface.npz" > "$D/surface.json"; fi
check d041de9f93d0a95de81b6557bc89574a857a9ffbc605eecf8937e4c1dae86722 "$D/surface.npz"
if [ ! -d "$D/relief-v1" ]; then python3 -B "$W/continental/macro_native_relief_plan.py" "$D/surface.npz" "$W/continental/macro_native_gate_frontages.json" "$GUARD" "$D/relief-v1" > "$D/relief-v1.json"; fi
if [ ! -d "$D/relief-v2" ]; then python3 -B "$W/continental/macro_seal_unsafe_diagonal_cells.py" "$D/relief-v1" "$D/relief-v2" > "$D/relief-v2.json"; fi
run macro-v2 44766ea14b1a948dbd8378a1b73028ccaa632ffc033fb3b8ce38fda576958d39 continental/macro_native_landmass_build.py "$D/early-landmarks.zip" "$D/relief-v2" "$D/macro-v2.zip"
if [ ! -f "$D/macro-top.npz" ]; then python3 -B "$W/qa/verify_macro_native_raw.py" "$D/early-landmarks.zip" "$D/macro-v2.zip" "$D/relief-v2" "$M" "$GUARD" "$D/macro-top.npz" > "$D/macro-raw.json"; fi
[[ "$scope" == macro ]] && exit 0
if [ ! -d "$D/neutral-relief" ]; then python3 -B "$W/continental/neutral_archive_relief_plan.py" "$D/surface.npz" "$D/macro-raw.json" "$D/macro-top.npz" "$GUARD" "$W/continental/neutral_archive_gate_frontages.json" "$D/neutral-relief" > "$D/neutral-relief.json"; fi
run neutral 7ee536b0ff8fe94d273e48ae435f5ea23c2a14d45275ec71f8116007dd840a2f continental/neutral_archive_native_build.py "$D/macro-v2.zip" "$D/neutral-relief" "$D/neutral.zip"
if [ ! -f "$D/neutral-top.npz" ]; then python3 -B "$W/qa/verify_neutral_archive_native_raw.py" "$D/macro-v2.zip" "$D/neutral.zip" "$D/neutral-relief" "$D/surface.npz" "$GUARD" "$D/neutral-top.npz" > "$D/neutral-raw.json"; fi
run pith cbf2eb14ec4f05930c284976fb0a326dc354905f5de7d5e8971f61cf2fdaafe1 economy/stage33_pith_physical_successor.py "$D/neutral.zip" "$D/pith.zip"
run ecotone ffd3e9faaafc5cabbcdbbc778c01ef3d0257aad78e0055f2718bb33364b1d259 continental/macro_ecotone_native_build.py "$D/pith.zip" "$D/macro-v2.zip" "$D/early-landmarks.zip" "$D/relief-v2" "$D/ecotone.zip"
if [ ! -f "$D/ecotone-top.npz" ]; then python3 -B "$W/qa/verify_macro_ecotone_native.py" "$D/pith.zip" "$D/ecotone.zip" "$D/early-landmarks.zip" "$D/macro-top.npz" "$D/ecotone-top.npz" > "$D/ecotone-raw.json"; fi
check 16e52906cb1ff6fb9d3d0e52f854d9a5fd65de59ac6eb06afec9e83ff7b0d82e "$D/ecotone-top.npz"
