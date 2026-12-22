#!/usr/bin/env bash
# Resume exact prior native OFF map at verified ecotone; uses actual independent
# raw-state/route verifiers to reproduce each raster required by the next builder.
set -euo pipefail
[[ $# == 1 ]] || { echo 'usage: recover_dec22_macro_ecology.sh RECOVERED_MACRO_DIR' >&2; exit 2; }
D=$(realpath -e "$1")
cd "$(dirname "$0")/../.."
W=world-zero; E=$W/qa/evidence; O=$D/early-landmarks.zip; R=$D/relief-v2
T=$E/Dec22-Macro-Landmass-V2-Topology-OFF.json; NT=$E/Neutral-Archive-Dec22-topology-OFF.json
G=$E/Dec22-Macro-Protected-Horizontal-Columns-OFF.json
export PYTHONPATH="$PWD/$W:$PWD/$W/platform:$PWD/$W/continental:$PWD/$W/qa:$PWD/$W/economy:$PWD/$W/moltres:$PWD/$W/wildlife:$PWD/$W/articuno:$PWD/$W/zapdos:$PWD/$W/art:$PWD/$W/wildlife/renewable_population"
check(){ printf '%s  %s\n' "$1" "$2" | sha256sum -c -; }
run(){ local name=$1 hash=$2 source=$3; shift 3; if [ ! -f "$D/$name.zip" ]; then echo "NOW $name"; python3 -B "$W/$source" "$@" >"$D/$name.json"; fi; check "$hash" "$D/$name.zip"; }
raster(){ local name=$1 hash=$2 source=$3; shift 3; if [ ! -f "$D/$name.npz" ]; then echo "NOW $name"; python3 -B "$W/$source" "$@" "$D/$name.npz" > "$D/$name.json"; fi; check "$hash" "$D/$name.npz"; }
check ffd3e9faaafc5cabbcdbbc778c01ef3d0257aad78e0055f2718bb33364b1d259 "$D/ecotone.zip"
check 16e52906cb1ff6fb9d3d0e52f854d9a5fd65de59ac6eb06afec9e83ff7b0d82e "$D/ecotone-top.npz"
run habitat-pools 654101c2306abc00f32a5e28db9e0a7a43e2f22692ce84063c2eeaa02dd2f907 continental/macro_habitat_pools.py "$D/ecotone.zip" "$O" "$D/ecotone-top.npz" "$D/habitat-pools.zip"
run scoria-cave 630553dfb098f82cb521b12ec4ab51d2207fff45b27f96869a2f6cee7cc18f79 continental/macro_cinder_cave.py "$D/habitat-pools.zip" "$O" "$D/ecotone-top.npz" "$R/moltres.npz" "$D/scoria-cave.zip"
if [ ! -f "$D/scoria-top.npz" ]; then python3 -B - "$D" <<'PY'
from pathlib import Path
from render_macro_habitat_top import delta
import sys
d=Path(sys.argv[1]); delta(d/'ecotone.zip',d/'scoria-cave.zip',d/'ecotone-top.npz',d/'scoria-top.npz')
PY
fi
check c727574edb8e6ec236c0e13433c34bda8d209ff0904dcda7dbccd61ed2d15611 "$D/scoria-top.npz"
run molten-pools 146bde2498a3437c426bf59ad0c3c8bb5b3093f51b2d959a4813e88e089e2306 continental/moltres_cool_pools.py "$D/scoria-cave.zip" "$O" "$D/scoria-top.npz" "$D/molten-pools.zip"
if [ ! -f "$D/molten-top.npz" ]; then python3 -B - "$D" <<'PY'
from pathlib import Path
from render_moltres_cool_top import delta
import sys
d=Path(sys.argv[1]); delta(d/'ecotone.zip',d/'molten-pools.zip',d/'ecotone-top.npz',d/'molten-top.npz')
PY
fi
check 10027a807c0e60f23b4d602d8f8d22339f4804fcd1eefe46bc6f770958669ad3 "$D/molten-top.npz"
run redwash ce79585055bbf9a38bdbc86e5892c24d544e080ae9f08ca893b88418e583b6f5 continental/redwash_flint_grotto.py "$D/molten-pools.zip" "$O" "$D/molten-top.npz" "$R/moltres.npz" "$D/redwash.zip"
run woodland 60f6fb65d47625e172bd1fa30ecf02b56b9fe2e152927be467a9bc515f01eeba continental/macro_woodland.py "$D/redwash.zip" "$O" "$R" "$D/woodland.zip"
raster woodland-top e5f600f4bc52f5efca833e762f041060911fec1b9d533532a9f1ba1dff1c33fc qa/verify_macro_woodland.py "$D/redwash.zip" "$D/woodland.zip" "$O" "$D/molten-top.npz" "$R" "$T"
run landmarks 04fc79178b43d8bd1c9594a9ff4e90af369bcfef5d1e5eb71b1f771ba345f56b continental/macro_late_landmarks.py "$D/woodland.zip" "$O" "$D/woodland-top.npz" "$R" "$D/landmarks.zip"
raster landmarks-top bda1f9cf2eea194005b05370c8f5055751dca7cac42b2cf0ca03a1d2234aaef8 qa/verify_macro_late_landmarks.py "$D/woodland.zip" "$D/landmarks.zip" "$O" "$D/woodland-top.npz" "$R" "$T"
run late-resources 2aca6eb40abc98bb9ddaed5fa79a6748c18ec92f43ea9b4eb9db1eab437cd876 continental/macro_late_resource_workfaces.py "$D/landmarks.zip" "$O" "$D/late-resources.zip"
run archive-v1 dcc5d17d8b53bb4549a5f59899e5e07e9d8833e19f477cb1f9fcf095494d5de0 continental/neutral_archive_ruins.py "$D/late-resources.zip" "$D/macro-v2.zip" "$D/neutral-top.npz" "$D/neutral-relief/neutral.npz" "$D/archive-v1.zip"
run cold-storm-caves 0a24048be52707d2acf3729dc48e8da0f09281dd3b4dcc14f5f0b52f2ab6683e continental/macro_cold_storm_caves.py "$D/archive-v1.zip" "$O" "$D/landmarks-top.npz" "$R" "$D/cold-storm-caves.zip"
raster cold-storm-top 3b378642465eadddc5a31021f2d4f133a5e54632bc3b4a31986a527d8b238f6b qa/verify_macro_cold_storm_caves.py "$D/archive-v1.zip" "$D/cold-storm-caves.zip" "$O" "$D/landmarks-top.npz" "$R" "$T"
run archive-v2 652c834ebd0e8c80368631089c6e2dc2bad5501d9e941ece5b7f95784fa49aee continental/neutral_archive_ruins_v2.py "$D/cold-storm-caves.zip" "$D/macro-v2.zip" "$D/neutral-top.npz" "$D/neutral-relief/neutral.npz" "$D/archive-v2.zip"
raster archive-v2-top 4a2658287372744d7cb565c183d9ee4044c92d8679e47f6706aba3b0f99517b7 qa/verify_neutral_archive_ruins_v2.py "$D/cold-storm-caves.zip" "$D/archive-v2.zip" "$D/macro-v2.zip" "$D/late-resources.zip" "$D/neutral-top.npz" "$D/neutral-relief/neutral.npz" "$NT"
raster ashen-survey 1d199cbc64afb6b265f806319bd057795dd1070a62e4a596bc9cc001ef665dda qa/survey_ashen_old_plateau.py "$O" "$G"
run ashen-deep 8fff88301c74eedfb6d8386ec92e5dd63e080c39b172af67d9fd5d861245d316 continental/ashen_crown_deep_ecology.py "$D/archive-v2.zip" "$O" "$D/ashen-survey.npz" "$G" "$D/ashen-deep.zip" "$D/ashen-old-proof.zip"
check 36bf1562b2f63f800727c6976f231e20be04c594b0ec1eec89f56c11dd5a6acf "$D/ashen-old-proof.zip"
run storm-shelters 59715a1d1fe638bf2af42593f31c0b81db568ec163ab7ca78976abd94ca42add continental/zapdos_storm_shelter_landmarks.py "$D/ashen-deep.zip" "$O" "$D/cold-storm-top.npz" "$R/zapdos.npz" "$D/storm-shelters.zip"
raster storm-shelters-top 9e3dd9581fdc7d1cddb0af100c724145264cc811f8d443c09fef0dbb9fbabf66 qa/verify_zapdos_storm_shelters.py "$D/ashen-deep.zip" "$D/storm-shelters.zip" "$O" "$D/cold-storm-top.npz" "$R" "$T"
run ground-gardens 3b428215d34a536361104fa59670115265d1e26c3139850e605e005e490d1afe continental/macro_ground_ecology_gardens.py "$D/storm-shelters.zip" "$O" "$D/storm-shelters-top.npz" "$R" "$D/ground-gardens.zip"
raster ground-gardens-top df4a20625a4185ba7e5b8f544833a66e0e20186bbf80db1fb5219283f6e76e8f qa/verify_macro_ground_gardens.py "$D/storm-shelters.zip" "$D/ground-gardens.zip" "$O" "$D/storm-shelters-top.npz" "$R" "$T"
run forest-belts a9ec28ad36d98a1839e73c754c6046ab36180d7b0de70f6714b9332912a8ec31 continental/macro_forest_belts.py "$D/ground-gardens.zip" "$O" "$R" "$D/ground-gardens-top.npz" "$D/forest-belts.zip"
raster forest-belts-top 682e337ad44b367508d42a771d9fd5b4e20f6b8fe9fe14886c2e0097e73c55eb qa/verify_macro_forest_belts.py "$D/ground-gardens.zip" "$D/forest-belts.zip" "$O" "$D/ground-gardens-top.npz" "$R" "$T"
run forest-understory dcbc70a97b932f199d314ff53f271d9d7ee8af426766f369f10c4595eea72b6e continental/macro_forest_understory.py "$D/forest-belts.zip" "$O" "$D/forest-belts-top.npz" "$R" "$D/forest-understory.zip"
raster forest-understory-top 907c63d2a2eac73632c306da14d27223ff0ac56730c913ab17dcd3e3b8b1421b qa/verify_macro_forest_understory.py "$D/forest-belts.zip" "$D/forest-understory.zip" "$O" "$D/forest-belts-top.npz"
run hunt-vistas dc362161f4349ecb40dc9cfe74297b3cd998180cdab5464d0f523b04cf4d2a49 continental/macro_hunt_vistas.py "$D/forest-understory.zip" "$O" "$D/forest-understory-top.npz" "$R" "$D/hunt-vistas.zip"
raster hunt-vistas-top cad58d1c2fdf7e07dea7d47c489e86bf2ec297fc147a09c94a1d16fa3d6effba qa/verify_macro_hunt_vistas.py "$D/forest-understory.zip" "$D/hunt-vistas.zip" "$O" "$D/forest-understory-top.npz" "$R" "$T"
