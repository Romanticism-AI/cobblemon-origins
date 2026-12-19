#!/usr/bin/env bash
# Deliberately private opt-in: the shared runner accepts EULA in this fresh fixture only.
set -euo pipefail
if [[ ( $# != 4 && $# != 5 ) || "$4" != '--accept-eula-for-this-fixture' ]]; then
  echo "Usage: $0 REHEARSAL_ZIP REPORT_JSON PINNED_OFFICIAL_SERVER_JAR_OR_DASH --accept-eula-for-this-fixture [EXACT_MAGE_TARGET_PACK]" >&2
  exit 64
fi
suite="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)"
root="$(mktemp -d -t origins-mage-burst.XXXXXXXX)"
trap 'rm -rf -- "$root"' EXIT
args=()
if [[ "$3" != - ]]; then args+=(--server-jar "$3"); fi
python3 "$suite/prepare.py" "$1" "$root/fresh" "${args[@]}"
unset ORIGINS_MAGE_TARGET_TRIAL
if [[ $# == 5 ]]; then
  test "$(sha256sum -- "$1" | cut -d' ' -f1)" = 865e134ae41bb38956b0c450110a9efe687b150a314ac51c755fcec0c727f2f6
  test "$(sha256sum -- "$5" | cut -d' ' -f1)" = 5c54095722c7fd6ed5f3c607924db3e0c207204ed7cadddbfeedd2489271b550
  cp -- "$5" "$root/fresh/ORIGINS-Private-Rehearsal/datapacks/ORIGINS-Canonical-Drills-OFF.zip"
  export ORIGINS_MAGE_TARGET_TRIAL=1
fi
node "$suite/run.mjs" "$root/fresh" "$2" --mage-burst-only
