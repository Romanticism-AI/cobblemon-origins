#!/usr/bin/env bash
# Reuse only the already reviewed disposable 865e loopback rehearsal.
set -euo pipefail
if [[ $# != 4 || "$4" != --accept-eula-for-this-fixture ]]; then
  echo "Usage: $0 EXACT_865e.zip REPORT.json OFFICIAL_VANILLA_1.21.1.jar --accept-eula-for-this-fixture" >&2
  exit 64
fi
[[ $(sha256sum -- "$1" | cut -d' ' -f1) == 865e134ae41bb38956b0c450110a9efe687b150a314ac51c755fcec0c727f2f6 ]]
q="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)"
root="$(mktemp -d -t origins-ranged-coexistence.XXXXXXXX)"
trap 'rm -rf -- "$root"' EXIT
python3 "$q/prepare.py" "$1" "$root/fresh" --server-jar "$3"
target="$root/fresh/ORIGINS-Private-Rehearsal/datapacks/ORIGINS-Canonical-Drills-OFF.zip"
python3 "$q/../../combat/ranged_drills.py" --base "$target" --out "$root/Ranged-Coexistence-OFF.zip"
mv -- "$root/Ranged-Coexistence-OFF.zip" "$target"
unset ORIGINS_MAGE_TARGET_TRIAL ORIGINS_HUNTER_MIDPOINT_TRIAL
ORIGINS_RANGED_DRILLS=1 node "$q/run.mjs" "$root/fresh" "$2" --hunter-aim-only
