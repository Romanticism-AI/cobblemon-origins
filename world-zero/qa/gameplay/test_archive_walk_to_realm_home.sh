#!/usr/bin/env bash
# Exact reviewed private archive only, not an authenticated or public world.
set -euo pipefail
if [[ $# != 5 || "$5" != '--accept-eula-for-this-fixture' ]]; then
  echo "Usage: $0 ARTICUNO_OR_ZAPDOS_OR_MOLTRES REVIEWED_HOSTED_REHEARSAL_ZIP REPORT_JSON PINNED_OFFICIAL_SERVER_JAR --accept-eula-for-this-fixture" >&2
  exit 64
fi
case "$1" in
  articuno|zapdos|moltres) realm="$1" ;;
  *) echo "Unknown reviewed travel realm" >&2; exit 64 ;;
esac
suite="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)"
root="$(mktemp -d -t origins-archive-realm-hike.XXXXXXXX)"
trap 'rm -rf -- "$root"' EXIT
python3 "$suite/prepare.py" "$2" "$root/fresh" --server-jar "$4"
python3 "$suite/archive_hike_plan.py" "$2" "$root/fresh/archive-hike-plan.json"
node "$suite/run.mjs" "$root/fresh" "$3" "--archive-walk-to-$realm-home-only"
