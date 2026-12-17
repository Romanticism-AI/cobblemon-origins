#!/usr/bin/env bash
# Real release bytes with an inert Java sentinel. No native boot in this test.
set -euo pipefail
if [[ $# != 3 ]]; then
  echo "Usage: $0 EXACT_TRIPLE_REHEARSAL_ZIP EXACT_PAIR_REHEARSAL_ZIP PINNED_OFFICIAL_SERVER_JAR" >&2
  exit 64
fi
suite="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)"
work="$(mktemp -d -t origins-triple-preflight.XXXXXXXX)"
trap 'rm -rf -- "$work"' EXIT
mkdir "$work/bin"
printf '#!/usr/bin/env bash\ntouch -- "$TRIPLE_JAVA_SENTINEL"\nexit 99\n' >"$work/bin/java"
chmod +x "$work/bin/java"
export TRIPLE_JAVA_SENTINEL="$work/attempted-java"
export PATH="$work/bin:$PATH"
python3 "$suite/prepare.py" "$1" "$work/triple" --server-jar "$3"
python3 "$suite/prepare.py" "$2" "$work/pair" --server-jar "$3"
node --input-type=module - "$suite" "$work/triple" <<'JS'
import { readFileSync } from 'node:fs'
import { join } from 'node:path'
import { pathToFileURL } from 'node:url'
const [, , suite, root]=process.argv
const {verifyTerrainTriple}=await import(pathToFileURL(join(suite,'reviewed_terrain_triple.mjs')))
const read=member=>readFileSync(join(root,member))
verifyTerrainTriple({focused:true,source:read('source.sha256').toString().trim(),
  proof:JSON.parse(read('Region-Preview-Verification.json')),read,world:'ORIGINS-Private-Rehearsal'})
JS
reject() {
  local wait_for="$1"; shift
  if "$@" >"$work/reject.log" 2>&1; then
    echo 'Ineligible fixture unexpectedly accepted' >&2; exit 1
  fi
  grep -F -- "$wait_for" "$work/reject.log"
  test ! -e "$TRIPLE_JAVA_SENTINEL"
  test ! -e "$work/triple/eula.txt"
  test ! -e "$work/pair/eula.txt"
  test ! -e "$work/report.json"
}
runner="$suite/run.mjs"
mode=--reviewed-terrain-triple-only
reject 'exact reviewed private triple rehearsal may run' bash "$suite/test_reviewed_terrain_triple.sh" "$2" "$work/report.json" "$3" --accept-eula-for-this-fixture
reject 'eligible only in reviewed-terrain-triple-only mode' node "$runner" "$work/pair" "$work/report.json" "$mode"
for other in --reviewed-terrain-pair-only --iceglass-shoulder-only --ashen-crown-collapse-only; do
  reject 'eligible only in reviewed-terrain-triple-only mode' node "$runner" "$work/triple" "$work/report.json" "$other"
done
reject 'only an explicitly reviewed private archive' node "$runner" "$work/triple" "$work/report.json" --galespine-lee-spall-only
reject 'eligible only in reviewed-terrain-triple-only mode' node "$runner" "$work/triple" "$work/report.json"
meta="$work/triple/Region-Preview-Verification.json"
cp -- "$meta" "$work/original"
printf ' ' >>"$meta"
reject 'triple fixture metadata digest' node "$runner" "$work/triple" "$work/report.json" "$mode"
mv -- "$work/original" "$meta"
native="$work/triple/ORIGINS-Private-Rehearsal/region/r.4.-2.mca"
printf x >>"$native"
reject 'triple actual region digest' node "$runner" "$work/triple" "$work/report.json" "$mode"
printf '%s\n' 'Exact positive preflight and 9 mismatch controls passed without EULA, gameplay receipt or Java start.'
