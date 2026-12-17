#!/usr/bin/env bash
# The reviewed layer replaces the copied drill pack in this one fixture,
# never the source rehearsal and never another install. No coinstallation.
set -euo pipefail
if [[ $# != 5 || "$5" != --accept-eula-for-this-fixture ]]; then
  echo "Usage: $0 REHEARSAL_ZIP EXACT_HUNTER_CANDIDATE_ZIP REPORT_JSON PINNED_OFFICIAL_SERVER_JAR --accept-eula-for-this-fixture" >&2
  exit 64
fi
suite="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)"
candidate=a2d97b556cd3d2bedc66c698271013af58478ce81e5c8e7e04d97e8c723ed28d
base_drills=4338897d5f2ec4f6f3a62ad1dd09e492812f7c28ba9943d193a990b26be33291
python3 "$suite/reviewed_rehearsal.py" "$1" > /dev/null
test "$(sha256sum -- "$2" | cut -d' ' -f1)" = "$candidate"
root="$(mktemp -d -t origins-hunter-aim-talents.XXXXXXXX)"
trap 'rm -rf -- "$root"' EXIT
python3 "$suite/prepare.py" "$1" "$root/fresh" --server-jar "$4"
target="$root/fresh/ORIGINS-Private-Rehearsal/datapacks/ORIGINS-Canonical-Drills-OFF.zip"
test "$(sha256sum -- "$target" | cut -d' ' -f1)" = "$base_drills"
cp -- "$2" "$target"
node "$suite/run.mjs" "$root/fresh" "$3" --hunter-aim-talents-only
