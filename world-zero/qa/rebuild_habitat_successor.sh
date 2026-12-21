#!/usr/bin/env bash
# Exact offline replay from retained four-accesses inputs; no server/EULA/installation.
set -euo pipefail
if [[ $# != 5 ]]; then
  echo 'usage: rebuild_habitat_successor.sh LANDSCAPE_DIR NEW_OUT_DIR CATALOG COBBLEMON_JAR MOJANG_JAR' >&2
  exit 2
fi
B=$(realpath "$1")
D=$(realpath -m "$2")
C=$(realpath "$3")
J=$(realpath "$4")
N=$(realpath "$5")
cd "$(dirname "$0")/../.."
mkdir "$D"
L="$B/release/ORIGINS-Late-Three-Realm-Review-DO-NOT-INSTALL.zip"
M="$B/continent/Continental-Masks.json.gz"
R=world-zero/qa/evidence/Late-Three-Realm-Routes.json
check(){ printf '%s  %s\n' "$1" "$2" | sha256sum -c -; }
run(){ python3 -B "$@"; }
check 6b1c4fc1ea08f957619ded766040073577c012febd0fca04af5c1bf21ea71658 "$M"
check 4c547803542a6755e661988d5627c7a778b4af85e32e0339c338b653432484b2 "$C"
check 77c4866b2e4c38afb488ed09b62ffd2729ce291dc793fca9c055c087f0b03978 "$J"
check e3bc55693e93cda0188f2e60aea28113fc647c5e85a15fa3d1b347349231b4bb "$N"
check 3fbdcd3894eeaaf4f5dcee9786e428b1aa25195d92bae12dd5a3edfc8d23ee92 "$L"
check bcb1ada8dee416c7c034ff7547e21036270772438be9a007cbe7bf3035f45d93 "$R"
run world-zero/continental/hushstone_fold.py "$L" "$M" "$C" "$J" "$D/hushstone.zip" --codec "$D/hushstone-codec.zip"
check b5ca11c65c5619e6453b5968c8acf8c470a1f77755c9d03e5c8c9b059563718f "$D/hushstone.zip"
run world-zero/continental/splitbasalt_run.py "$L" "$M" "$C" "$J" "$D/splitbasalt.zip" --codec "$D/splitbasalt-codec.zip"
check 3bbe1042f324a03ba797965518c93be573a24e420f9634d4dafd47fb010e5dcd "$D/splitbasalt.zip"
check bed78e7a9ccd2d4cafb18865d7a23aebcf5e8800fffd898477a6069b4099da8a "$B/four-accesses.zip"
check 0c5146dee99e1a9d86c56e4e3b9126a3c5c75b82fe5ebc924be456cee3487845 "$B/zapdos-substrate.zip"
check 5ee09b910ce76bd92a55dae98b03233ba44449297b399028980d82c8f8f611c6 "$B/articuno-two-ties.zip"
check 50c1570c8e064bcf18d9bd6272a3baa91e812661cba50d15ffcea7b6f21b1ac7 "$B/rhyolite-local.zip"
run world-zero/continental/zapdos_ecological_surface.py --old "$L" --source "$B/zapdos-substrate.zip" --parent "$B/four-accesses.zip" --out "$D/zapdos-ecology.zip"
check b798b3f9646525b9fdcb5d6c89b68c482f742c0d4fb5a80b1b22faf9d6067997 "$D/zapdos-ecology.zip"
run world-zero/continental/zapdos_windfold_grove.py --inherited "$L" --source "$B/zapdos-substrate.zip" --parent "$D/zapdos-ecology.zip" --out "$D/windfold-grove.zip"
check ffd32e79538ffe8f89fe2290d273163c55f7d4b7e583a5bf2fa9a7a834e1f467 "$D/windfold-grove.zip"
run world-zero/wildlife/rushwater_sedge_backswale.py --parent "$B/four-accesses.zip" --mask-path "$M" --catalog "$C" --out "$D/sedge.zip"
check 85a317f46d36be5f0c59758fdcd92b354bc0899adeb4f24b170bb878d3a173e2 "$D/sedge.zip"
run world-zero/continental/iceglass_frostiron_workface.py --parent "$B/articuno-two-ties.zip" --mask-path "$M" --out "$D/frostiron.zip"
check b24e016d37e6d3836f200a092e0f5d2453464c45a4ba98ed507d6542d9acdeb8 "$D/frostiron.zip"
run world-zero/continental/embercrust_lee.py "$B/rhyolite-local.zip" "$M" "$C" "$J" "$D/embercrust.zip" --codec "$D/embercrust-codec.zip"
check fd91a550b7f833b32dcdf0c3ca5c2ff6c8648e80ff1c1d2b815b597b06695c02 "$D/embercrust.zip"
run world-zero/continental/oxide_cut.py "$D/embercrust.zip" "$M" world-zero/profession_chains.json world-zero/realm_harvest.py "$D/oxide.zip" --codec "$D/oxide-codec.zip"
check c6716f2b7ea36afaab31f68c26310c596ee782d79e09f6f5fca6ce2485f17ecb "$D/oxide.zip"
run world-zero/continental/compose_authored_habitat_fronts.py "$L" "$D/windfold-grove.zip" "$D/hushstone.zip" "$D/sedge.zip" "$D/splitbasalt.zip" "$D/frostiron.zip" "$D/oxide.zip" "$R" "$D/habitat-fronts.zip" "$D/habitat-fronts-proof.json"
check a22a5e31abd3ba66beb77ebe8599490ccfb4de3c401cf4a65a57ecbb09891206 "$D/habitat-fronts.zip"
run world-zero/continental/windfold_tread_review.py "$D/windfold-grove.zip" "$D/zapdos-ecology.zip" "$D/windfold-tread.zip"
check 5e75f7f7d5228219ee7e3cad32619c37f7a9142c8aad9b350c81b995de608d06 "$D/windfold-tread.zip"
run world-zero/continental/windfold_stormfern_survey.py "$D/windfold-tread.zip" "$D/zapdos-ecology.zip" "$D/stormfern-survey.zip"
check 10d9509c52574a9783153b81a9800139f20789dce963ad84fbb316c4b464992a "$D/stormfern-survey.zip"
run world-zero/continental/windfold_stilltarn.py "$D/stormfern-survey.zip" "$D/stilltarn.zip"
check cccf5db6bcefa5e34e84c0666e4577affeae45abfba460aefcb11f632371e3a4 "$D/stilltarn.zip"
run world-zero/continental/cinderwake_scar.py "$L" "$D/habitat-fronts.zip" "$D/cinderwake.zip"
check 37c9f154cfb1b89068d0d8f95743dbb23b6fecdbe5aa62457be13eb6c8d9c171 "$D/cinderwake.zip"
run world-zero/continental/rimeglass_kettle.py "$L" "$D/habitat-fronts.zip" "$D/rimeglass.zip"
check dcc2ad04d20a5469435ea4e692f0c4dabe266127066f635f37e4afdc867676c4 "$D/rimeglass.zip"
run world-zero/qa/compose_authored_habitat_successor.py "$D/habitat-fronts.zip" "$D/windfold-grove.zip" "$D/stilltarn.zip" "$D/cinderwake.zip" "$D/rimeglass.zip" "$D/habitat-successor.zip" --original "$L" --signed "$R" > "$D/habitat-successor-proof.json"
check dc8ccb543626136507ac9403d214562c9cf941ead43c07bb33d749327827d818 "$D/habitat-successor.zip"
run world-zero/qa/verify_anvil_with_minecraft.py "$D/habitat-successor.zip" --server-jar "$N"
