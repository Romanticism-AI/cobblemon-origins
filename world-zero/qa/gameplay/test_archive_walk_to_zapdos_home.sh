#!/usr/bin/env bash
# Existing pinned private path only; not run in default CI.
set -euo pipefail
if [[ $# != 4 || "$4" != '--accept-eula-for-this-fixture' ]]; then
  echo "Usage: $0 REVIEWED_HOSTED_REHEARSAL_ZIP REPORT_JSON PINNED_OFFICIAL_SERVER_JAR --accept-eula-for-this-fixture" >&2
  exit 64
fi
suite="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)"
root="$(mktemp -d -t origins-archive-sanctuary-hike.XXXXXXXX)"
trap 'rm -rf -- "$root"' EXIT
python3 "$suite/prepare.py" "$1" "$root/fresh" --server-jar "$3"
python3 "$suite/archive_hike_plan.py" "$1" "$root/fresh/archive-hike-plan.json"
node "$suite/run.mjs" "$root/fresh" "$2" --archive-walk-to-zapdos-home-only
