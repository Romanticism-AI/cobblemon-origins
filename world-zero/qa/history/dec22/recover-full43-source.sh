#!/usr/bin/env bash
# Pure byte-for-byte recovery of already reviewed OFF archives; no world launch/EULA/activation.
set -euo pipefail
W="$(cd "$(dirname "$0")/../../.." && pwd)"
if [[ $# != 9 ]]; then
  echo "Usage: $0 atomic29.zip historical-build-dir geometry-lineage-dir woodland.zip pith.zip core.zip mojang.jar historical-art-dir fresh-output-dir" >&2; exit 2
fi
atomic="$1"; history="$2"; lineage="$3"; woodland="$4"; pith="$5"; core="$6"; mojang="$7"; art="$8"; out="$9"
E="$W/qa/evidence"
export PYTHONPATH="$W:$W/economy:$W/continental:$W/qa:$W/platform:$W/wildlife:$W/zapdos:$W/combat:$W/encounters:$W/encounters/starter"
need(){ printf '%s  %s\n' "$1" "$2" | sha256sum -c --quiet -; }
need f3337de19f6841df17c07d0374fac279e5f13123aa2f74cc9aaadbbc56daa197 "$atomic"
need 53d5c67a42b0f5bb7178b3a43f6c917e099f108d49a041cb49551e497260174f "$core"
mkdir "$out"; mkdir "$out/atomic-members" "$out/final33-members"
python - "$atomic" "$out/atomic-members" <<'PY'
from zipfile import ZipFile
from pathlib import Path
from sys import argv
with ZipFile(argv[1]) as z:
    for n in z.namelist():
        if n.startswith('REVIEW_ONLY/') and n.endswith('.zip'):
            (Path(argv[2])/Path(n).name).write_bytes(z.read(n))
PY
P="$out/atomic-members"
python "$W/economy/blackglass_physical_provider.py" "$lineage/blackglass.zip" "$P/ORIGINS-Canonical-Blackglass-Copper-OFF.zip" "$out/physical-blackglass.zip"
python "$W/economy/stormfern_physical_provider.py" "$lineage/gather.zip" "$P/ORIGINS-Canonical-Stormfern-OFF.zip" "$out/physical-stormfern.zip"
python "$W/economy/native_gather_marker_provider.py" "$lineage/blackglass.zip" "$P/ORIGINS-Canonical-Frostpine-OFF.zip" "$P/ORIGINS-Canonical-Blackglass-Copper-OFF.zip" "$out/native-marker.zip"
python "$W/economy/native_workshop_input_bridge.py" "$lineage/commercial.zip" "$W/profession_chains.json" "$P/ORIGINS-Canonical-Workshops-OFF.zip" "$out/native-workshop.zip"
python "$W/continental/forge_shelf_trial.py" "$history/fields" "$out/forge-qualification.zip"
python "$W/economy/iceglass_physical_shelf_stage.py" "$lineage/commercial.zip" "$out/forge-qualification.zip" "$out/physical-qualification.zip" "$out/physical-commercial.zip" "$out/physical-qualification-proof.json"
python "$W/economy/compose_final_physical_providers.py" "$lineage/wet-stage33.zip" "$atomic" "$out/physical-blackglass.zip" "$out/physical-stormfern.zip" "$out/native-marker.zip" "$out/native-workshop.zip" "$out/physical-qualification.zip" "$out/physical-commercial.zip" "$E/Dec21-Wet-Late-Hunts-Global-Routes-Offline.json" "$E/Dec21-Wet-Late-Hunts-Native-Codec-Offline.json" "$E/Dec21-Wet-Late-Hunts-Fixed-Guards-Offline.json" "$E/Dec21-Wet-Late-Hunts-Relative-Guards-Offline.json" "$out/final-33.zip" "$out/final-33-proof.json"
need 27f7a1e54471d5f8c13b428e946c6a40fc538e920029bba175592ddf6af1f4bc "$out/final-33.zip"
python - "$out/final-33.zip" "$out/final33-members" <<'PY'
from zipfile import ZipFile
from pathlib import Path
from sys import argv
with ZipFile(argv[1]) as z:
    for n in z.namelist():
        if n.startswith('REVIEW_ONLY/') and n.endswith('.zip'):
            (Path(argv[2])/Path(n).name).write_bytes(z.read(n))
PY
python "$W/encounters/native_pair/build_stage33_nine_puzzle_overlay.py" "$history/dungeons" "$core" "$mojang" "$out/nine-puzzle-full43-OFF.zip" --current-providers "$out/final33-members" > "$out/overlay43.json"
need 1ecbd85df6eebb68fad7d66ef0bf783fad698c829838e1740fddda50a34ed7f1 "$out/nine-puzzle-full43-OFF.zip"
python "$W/qa/compose_dec22_off_alpha_review.py" "$out/final-33.zip" "$out/nine-puzzle-full43-OFF.zip" "$pith" "$E/Dec22-Pith-Global-Successor-OFF.json" "$E/Dec22-Pith-Native-Successor-OFF.json" "$out/pith-composed-OFF.zip" > "$out/pith-composed-proof.json"
need ae93d1fccff83d407777f8272d785b8e9946d60c802f14de98c5bffb0d1ad8a8 "$out/pith-composed-OFF.zip"
python "$W/qa/compose_dec22_full_source_review.py" "$out/final-33.zip" "$out/nine-puzzle-full43-OFF.zip" "$core" "$woodland" "$E/Dec22-Woodland-Provider-Guard-Recheck-OFF.json" "$E/Dec22-Woodland-Dungeon-Retention-OFF.json" "$E/Macro-Woodland-Dec22-topology-OFF.json" "$art/ORIGINS-Complete376-Resource-OFF.zip" "$art/ORIGINS-Complete11-Trim-Data-OFF.zip" "$E/Dec22-376-Complete-Visual-Native-Codec-OFF.json" "$out/full-source-review-OFF.zip" > "$out/full-source-review-proof.json"
need 6e35b63d2ee6d1446ea92e14656b177c52ad8575a5baac118d3b067053a543a8 "$out/full-source-review-OFF.zip"
echo 'PASS exact historical33, original full43 overlay, Pith composed and full Woodland source review.'
