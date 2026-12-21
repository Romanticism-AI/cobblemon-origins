#!/usr/bin/env bash
# Reproduce exact historical V2 through V8 + 27/29 regional composition.
# Prerequisites: exact canonical/scoped runtime, recovered Cook foundation,
# exact signed authored builds; never starts Minecraft or installs a pack.
set -euo pipefail
if [[ $# != 10 ]]; then
 echo 'usage: rebuild_regional_cook_v8.sh STANDARD SCOPED QUALIFIED BUILD WINDFOLD_TERRAIN HABITAT PROGRESSION FINAL LINKED OUT_DIR' >&2; exit 2
fi
standard=$(realpath "$1"); scoped=$(realpath "$2"); qualified=$(realpath "$3"); build=$(realpath "$4"); terrain=$(realpath "$5"); habitat=$(realpath "$6"); progression=$(realpath "$7"); final=$(realpath "$8"); linked=$(realpath "$9"); out=$(realpath -m "${10}")
repo=$(cd "$(dirname "$0")/../.." && pwd); cd "$repo"
mkdir -m 700 "$out"
export PYTHONPATH="$repo/world-zero:$repo/world-zero/economy:$repo/world-zero/continental:$repo/world-zero/qa:$repo/world-zero/platform:$repo/world-zero/zapdos"
check() { printf '%s  %s\n' "$1" "$2" | sha256sum --check --strict; }
run() { python3 "$@"; }
core="$build/articuno/ORIGINS-World-Zero-1.21.1.zip"
check 53d5c67a42b0f5bb7178b3a43f6c917e099f108d49a041cb49551e497260174f "$core"
run world-zero/build_integrated_alpha_candidate.py "$standard" "$scoped" "$qualified/shore-field.zip" "$out/v2.zip"
check 0724b29129138c3c18de7b5cbb8b8fd9a23e5ec91ca7f76fad0c8fcac44a9f69 "$out/v2.zip"
run world-zero/qa/build_integrated_windfold_review.py "$out/v2.zip" "$terrain" world-zero/qa/evidence/Windfold-Stormfern-Survey-Offline.json "$habitat" "$out/v3.zip"
check f54f07e0877c494c080a81ec7bfeb3b29c24dbb02de89f806ab3bc3a476895d5 "$out/v3.zip"
run world-zero/qa/build_integrated_paid_economy_review.py "$out/v3.zip" "$out/v4.zip"
check 39455c6224c05c6b2dc090a2e1a25d24c71b9bd3e99250ec113134af98f02833 "$out/v4.zip"
run world-zero/qa/build_integrated_lockbank_review.py --v4 "$out/v4.zip" --geometry "$habitat" --proof-folder "$build/continent" --graph world-zero/profession_chains.json --out "$out/v5.zip"
check 4aff1554904433d7bb12aed3d4745b75c8158ce0982617048a35f1eb470653e6 "$out/v5.zip"
# Existing current sources contain later fixes. Historical compilers must
# come from their immutable producer commits, not weakened hash checks.
mkdir "$out/paired-source" "$out/talent-source"
git archive 8b5cf825390f85b848f3c1427e831e0dd0ef36b2 world-zero | tar -x -C "$out/paired-source"
git archive 1a86bc6841740b5a7313cd7918b7fbc5b741bb6f world-zero | tar -x -C "$out/talent-source"
pair="$out/paired-source/world-zero"; talent="$out/talent-source/world-zero"
# Avoid the current source taking precedence over the historical import tree.
PYTHONPATH="$pair:$pair/qa:$pair/encounters/starter" run "$pair/qa/build_integrated_paired_stations_review.py" "$out/v5.zip" "$build/dungeons/Starter-Placement-Manifest.json" "$core" "$out/v6.zip"
check 5a992e0ca9cbf805c797601e5daf38027e6bb15888d369a7368d1f30bde58163 "$out/v6.zip"
arrival="$(dirname "$standard")/Canonical-Arrival-Proof.json"
run world-zero/combat/private_talent_triad.py --proof "$build/hunts/Frostpine-Hollow-Proof.json" --job "$build/hunts/Frostpine-Hollow-Sparse-Job.json" --out "$out/triad.zip"
PYTHONPATH="$talent:$talent/combat" run "$talent/combat/private_priest_aid_talent.py" --proof "$arrival" --output "$out/priest.zip"
run world-zero/combat/private_rogue_sidestep_talent.py --proof "$arrival" --output "$out/rogue.zip"
PYTHONPATH="$talent:$talent/combat" run "$talent/combat/private_priest_cleanse.py" "$arrival" "$out/cleanse.zip"
PYTHONPATH="$talent:$talent/qa:$talent/combat" run "$talent/qa/build_integrated_talent_practice_review.py" "$out/v6.zip" "$out/triad.zip" "$out/priest.zip" "$out/rogue.zip" "$core" "$out/v7.zip"
check 10fc64e558fa1c1e0f01ba9a5022f1e7f2354dd63ac573b5c76f13a368ea0df9 "$out/v7.zip"
PYTHONPATH="$talent:$talent/qa:$talent/combat" run "$talent/qa/build_integrated_cleanse_review.py" "$out/v7.zip" "$out/cleanse.zip" "$core" "$out/v8.zip"
check 5553c8bf1638d31d331c620171a40fc1ad7bd13f0cea5060e322da5f666c9693 "$out/v8.zip"
run world-zero/economy/compose_v8_economy.py "$out/v8.zip" "$out/economy.zip"
check fa8b618c854fe665104e791d729d7928245c5a6ab4e9ce61845eb93dfd29b74a "$out/economy.zip"
run world-zero/economy/moltres_residual_cistern.py "$out/economy.zip" "$out/residual.zip"
check effaa479e360fad4cfdf804c159a512661d1d9e3c2ee8b9ab6565f8099c28f51 "$out/residual.zip"
unzip -p "$out/v8.zip" REVIEW_ONLY/ORIGINS-Canonical-Frostpine-OFF.zip > "$out/frostpine.zip"
run world-zero/economy/meltwater_lantern_salve.py --workshop "$qualified/workshop-foundation.zip" --shore "$qualified/shore-foundation.zip" --frostpine "$out/frostpine.zip" --out "$out/salve-q1.zip"
run world-zero/economy/meltwater_lantern_salve_q2.py "$out/salve-q1.zip" "$out/economy.zip" "$out/salve-q2.zip"
run world-zero/economy/blackglass_survey_chalk.py "$qualified/original-3.zip" "$out/economy.zip" "$out/chalk.zip" "$out/sootcap.zip"
run world-zero/economy/rushwater_field_poultice.py "$out/economy.zip" "$habitat" "$build/hunts/Rushwater-Flats-Hunt-Proof.json" "$out/field.zip"
run world-zero/economy/compose_regional_alchemist.py "$out/economy.zip" "$out/residual.zip" "$out/salve-q2.zip" "$out/chalk.zip" "$out/sootcap.zip" "$out/field.zip" "$out/regional-27.zip"
check 40ef940ff9c0becfef0f3d19781554313cb164f3d85ef547e94becae3d20c459 "$out/regional-27.zip"
run world-zero/economy/compose_regional_cook_v8.py "$out/regional-27.zip" "$linked" "$progression" "$final" "$out/regional-29.zip"
check 91ee14bcd736d04a3934deafb4a5e44f4461772f1ebb3139c6eb9501d02a7e01 "$out/regional-29.zip"
