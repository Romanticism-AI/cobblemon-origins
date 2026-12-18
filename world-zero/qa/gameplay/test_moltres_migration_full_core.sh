#!/usr/bin/env bash
set -euo pipefail
[[ $# == 4 && ( "$4" == --dry-stage || "$4" == --accept-eula-for-this-fixture ) ]] || exit 64
code="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)"
seal="$(sha256sum -- "$1")"
[[ "${seal%% *}" == 75dda6e51aa39ac2c11e1ffd4192c57339dd698de96df58fb3bf000ad86a1995 ]]
tmp="$(mktemp -d -t origins-moltres-migration.XXXXXXXX)"
trap 'rm -rf -- "$tmp"' EXIT
python3 "$code/prepare.py" "$1" "$tmp/fresh" --server-jar "$3"
node --input-type=module -e '
  import {pathToFileURL} from "node:url";
  const pins=await import(pathToFileURL(process.argv[1]));
  console.log(JSON.stringify(pins.inspectStagedMigration(process.argv[2])));
' "$code/moltres_migration_pin.mjs" "$tmp/fresh"
if [[ "$4" == --dry-stage ]]; then
  ORIGINS_MOLTRES_RESERVE_ONLY=0 ORIGINS_MOLTRES_MIGRATION_QUALIFICATION=1 ORIGINS_MOLTRES_MIGRATION_PREFLIGHT=1 \
    node "$code/run.mjs" "$tmp/fresh" "$2"
  test ! -e "$tmp/fresh/eula.txt"
  exit 0
fi
ORIGINS_MOLTRES_RESERVE_ONLY=0 ORIGINS_MOLTRES_MIGRATION_QUALIFICATION=1 ORIGINS_MOLTRES_MIGRATION_PREFLIGHT=0 node "$code/run.mjs" "$tmp/fresh" "$2"
