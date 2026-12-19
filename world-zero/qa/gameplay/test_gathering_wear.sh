#!/usr/bin/env bash
# Deliberately private opt-in: the shared runner accepts EULA in this fresh fixture only.
set -euo pipefail
if [[ ( $# != 4 && $# != 5 ) || "$4" != '--accept-eula-for-this-fixture' ]]; then
  echo "Usage: $0 REHEARSAL_ZIP REPORT_JSON PINNED_OFFICIAL_SERVER_JAR_OR_DASH --accept-eula-for-this-fixture [--with-practice]" >&2
  exit 64
fi
suite="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)"
root="$(mktemp -d -t origins-gathering-wear.XXXXXXXX)"
trap 'rm -rf -- "$root"' EXIT
args=()
if [[ "$3" != - ]]; then args+=(--server-jar "$3"); fi
python3 "$suite/prepare.py" "$1" "$root/fresh" "${args[@]}"
unset ORIGINS_GATHERING_WEAR_WITH_PRACTICE
if [[ $# == 5 ]]; then
  [[ "$5" == --with-practice ]] || exit 64
  python3 "$suite/../../gathering_conservation_practice.py" "$1" "$root/candidate"
  export ORIGINS_GATHERING_WEAR_WITH_PRACTICE=1
else
  python3 "$suite/../../gathering_wear_candidate.py" "$1" "$root/candidate"
fi
for pack in "$root/candidate"/*.zip; do
  target="$root/fresh/ORIGINS-Private-Rehearsal/datapacks/${pack##*/}"
  test -f "$target" # validated unmodified baseline first; replace, never co-install.
  mv -- "$pack" "$target"
done
node "$suite/run.mjs" "$root/fresh" "$2" --gathering-wear-only
