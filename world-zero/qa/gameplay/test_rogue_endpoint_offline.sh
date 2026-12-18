#!/usr/bin/env bash
# Prove the exact emitted runtime endpoint witness, with no server launch.
set -euo pipefail
[[ $# == 2 ]] || { echo 'Usage: test_rogue_endpoint_offline.sh EXACT_PLATFORM_PACK OFFICIAL_1.21.1_JAR' >&2; exit 64; }
s="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)"
k="$(mktemp -d -t rogue-witness.offline.XXXXXXXX)"
trap 'rm -rf -- "$k"' EXIT
node --input-type=module - "$s/rogue_l4_native.mjs" "$k/commands" <<'JS'
import {pathToFileURL} from 'node:url'
import {writeFileSync} from 'node:fs'
const [script, output]=process.argv.slice(2)
const {endpointWitness}=await import(pathToFileURL(script).href)
writeFileSync(output,[endpointWitness('QAArticuno',.625,'QA_ROGUE_L4_1'),endpointWitness('QAWhiteout2',1,'QA_ROGUE_L4_2')].join('\n')+'\n')
JS
python3 - "$1" "$k" <<'PY'
from hashlib import sha256
from pathlib import Path
import sys
from zipfile import ZipFile
p,k=map(Path,sys.argv[1:])
key='data/origins_zero/worldgen/world_preset/void.json'
with ZipFile(p) as z:
    preset=z.read(key)
if sha256(preset).hexdigest()!='09ba84a0597789a4ae0ae6ffead3bf0e232c00193ecc6934c59d98883e3e830d':
    raise SystemExit('wrong pinned offline audit preset')
for label in ('valid','negative'):
    text=(k/'commands').read_text()
    if label=='negative':
        text=text.replace('execute if entity','execute entity',1)
    with ZipFile(k/(label+'.zip'),'x') as z:
        z.writestr(key,preset)
        z.writestr("pack.mcmeta",'{"pack":{"pack_format":48,"description":"offline endpoint parser only"}}')
        z.writestr('data/origins_qa/function/rogue/endpoint.mcfunction',text)
PY
python3 "$s/../verify_with_minecraft.py" "$k/valid.zip" --server-jar "$2"
if python3 "$s/../verify_with_minecraft.py" "$k/negative.zip" --server-jar "$2" >"$k/negative.log" 2>&1; then
  echo 'The original invalid execute form unexpectedly parsed.' >&2; exit 1
fi
grep -Eq 'rejected 1' "$k/negative.log"
echo 'Official parser: both full endpoint witnesses accepted; original missing-if command rejected.'
