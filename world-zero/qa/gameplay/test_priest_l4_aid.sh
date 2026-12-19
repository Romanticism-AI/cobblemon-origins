#!/usr/bin/env bash
# Exact disposable Vanilla fixture; never use on native Cobblemon or an existing save.
set -euo pipefail
if [[ ( $# != 5 && $# != 6 ) || ( "$5" != --accept-eula-for-this-fixture && "$5" != --preflight-only ) ]]; then
  echo "Usage: $0 EXACT_REHEARSAL EXACT_PRIEST_L4_PACK REPORT_JSON PINNED_SERVER_JAR {--preflight-only|--accept-eula-for-this-fixture} [--recipient-rejoin|--recipient-cleared-v2|--frostpine-field]" >&2
  exit 64
fi
mode=--priest-l4-aid-talent-only
pack_sha=4f04c2833c6abde5fe1e2f54a11950e8e09a079c6487b5ba3615b8358da14d38
unset ORIGINS_PRIEST_FIELD_L4
if [[ $# = 6 ]]; then
  case "$6" in
    --frostpine-field) export ORIGINS_PRIEST_FIELD_L4=1; pack_sha=3507225648c78a2a4404c87c030310ba657993c2861bdef785847f2b73357008 ;;
    --recipient-rejoin) mode=--priest-l4-recipient-rejoin-only ;;
    --recipient-cleared-v2) mode=--priest-l4-recipient-cleared-v2-only ;;
    *) exit 64 ;;
  esac
fi
suite="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)"
test "$(sha256sum -- "$1" | cut -d' ' -f1)" = 865e134ae41bb38956b0c450110a9efe687b150a314ac51c755fcec0c727f2f6
test "$(sha256sum -- "$2" | cut -d' ' -f1)" = "$pack_sha"
root="$(mktemp -d -t origins-priest-l4-aid.XXXXXXXX)"
trap 'rm -rf -- "$root"' EXIT
python3 "$suite/prepare.py" "$1" "$root/fresh" --server-jar "$4"
[[ ! -e "$root/fresh/ORIGINS-Private-Rehearsal/datapacks/ORIGINS-Private-Priest-Aid-OFF.zip" ]]
cp -- "$2" "$root/fresh/ORIGINS-Private-Rehearsal/datapacks/ORIGINS-Private-Priest-Aid-Talent-OFF.zip"
if [[ "$5" = --preflight-only ]]; then
  ORIGINS_PRIEST_L4_PREFLIGHT=1 node "$suite/run.mjs" "$root/fresh" "$3" "$mode"
else
  node "$suite/run.mjs" "$root/fresh" "$3" "$mode"
fi
