#!/usr/bin/env bash
set -euo pipefail
if [[ $# != 4 || "$4" != --accept-eula-for-this-fixture ]]; then
  echo "Usage: $0 PREPARED_EXACT_SIX_DRY_FIXTURE EXACT_RIMEFOLD_ZIP REPORT_JSON --accept-eula-for-this-fixture" >&2
  exit 64
fi
suite="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)"
root="$(mktemp -d -t origins-rimefold.XXXXXXXX)"
trap 'rm -rf -- "$root"' EXIT
python3 -B - "$suite" "$1" "$2" "$root/fresh" <<'PY'
from pathlib import Path
from zipfile import ZipFile
import hashlib
import json
import shutil
import sys

suite,dry,candidate,out=map(Path,sys.argv[1:])
sys.path[:0]=[str(suite.parents[1]/'continental'),str(suite.parents[1]/'platform'),str(suite.parent)]
from rimefold_basin import HOST,SOURCE,REGION,WORLD,read
from verify_with_minecraft import SERVER_SHA256
def sha(raw):return hashlib.sha256(raw).hexdigest()
if (dry/'source.sha256').read_text().strip()!=HOST or sha((dry/'server.jar').read_bytes())!=SERVER_SHA256:
    raise SystemExit('Expected exact dry reviewed-six fixture and pinned server')
if any(p.exists() for p in (dry/'eula.txt',dry/'logs',dry/WORLD/'playerdata')):
    raise SystemExit('Use an unplayed dry prepared fixture only')
if any(p.is_symlink() for p in dry.rglob('*')):
    raise SystemExit('Unexpected symlink in dry fixture')
if sha(candidate.read_bytes())!='9c0edd0cc75534ac9d37682d8f50d740fb839939706a4e647f2f8fcf57800c8f':
    raise SystemExit('Unexpected exact Rimefold candidate')
shutil.copytree(dry,out)
target=out/WORLD/REGION
if sha(target.read_bytes())!=SOURCE:raise SystemExit('Original region differs')
with ZipFile(candidate) as z:
    raw=z.read(REGION)
    proof=z.read('Rimefold-Basin-Proof.json')
a,b,c,d=json.loads(proof)['paths']
_,blocks=read(raw,True)
def rows(q):return [[x,y,z,blocks[x,y-1,z]] for x,y,z in q]
plan={'out':rows(a[:-1]+c[:-1]+b[::-1]),'back':rows(b[:-1]+d[::-1][:-1]+a[::-1])}
target.write_bytes(raw)
(out/'Rimefold-Basin-Proof.json').write_bytes(proof)
(out/'Rimefold-Tread.json').write_text(json.dumps(plan))
PY
node "$suite/run.mjs" "$root/fresh" "$3" --rimefold-basin-only
