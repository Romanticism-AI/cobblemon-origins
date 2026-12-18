#!/usr/bin/env bash
set -euo pipefail
if [[ ( $# != 5 && $# != 6 ) || ( "$5" != --preflight-only && "$5" != --accept-eula-for-this-fixture ) ]]; then
  echo 'Usage: test_warrior_impact.sh EXACT_865E EXACT_TRIAD REPORT PINNED_SERVER_JAR {--preflight-only|--accept-eula-for-this-fixture} [--v2]' >&2
  exit 64
fi
mode=--warrior-native-impact-only
if [[ $# = 6 ]]; then
  [[ "$6" = --v2 ]] || exit 64
  mode=--warrior-native-impact-v2-only
fi
suite="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)"
test "$(sha256sum -- "$2" | cut -d' ' -f1)" = 4f5d7bf86260366d0a5cf799e5478bbba193fb65c46c68a13fc3c782d417674d
python3 -B "$suite/verify_warrior_impact_shaft.py" "$1" "$4"
root="$(mktemp -d -t origins-warrior-impact.XXXXXXXX)"
trap 'rm -rf -- "$root"' EXIT
python3 "$suite/prepare.py" "$1" "$root/fresh" --server-jar "$4"
target="$root/fresh/ORIGINS-Private-Rehearsal/datapacks/ORIGINS-Canonical-Drills-OFF.zip"
test "$(sha256sum -- "$target" | cut -d' ' -f1)" = 4338897d5f2ec4f6f3a62ad1dd09e492812f7c28ba9943d193a990b26be33291
cp -- "$2" "$target"
if [[ "$5" = --preflight-only ]]; then
  ORIGINS_WARRIOR_IMPACT_PREFLIGHT=1 node "$suite/run.mjs" "$root/fresh" "$3" "$mode"
else
  node "$suite/run.mjs" "$root/fresh" "$3" "$mode"
fi
