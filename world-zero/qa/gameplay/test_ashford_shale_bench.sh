#!/usr/bin/env bash
set -euo pipefail
if [[ $# != 6 || "$6" != --accept-eula-for-this-fixture ]]; then
  echo "Usage: $0 EXACT_HOSTED_REHEARSAL EXACT_BENCH_ZIP EXACT_BENCH_PROOF REPORT_JSON PINNED_SERVER_JAR --accept-eula-for-this-fixture" >&2
  exit 64
fi
[[ ! -e "$4" && ! -L "$4" ]]
suite="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)"
root="$(mktemp -d -t origins-ashford-shale-native.XXXXXXXX)"
trap 'rm -rf -- "$root"' EXIT
test "$(sha256sum -- "$1" | cut -d' ' -f1)" = 865e134ae41bb38956b0c450110a9efe687b150a314ac51c755fcec0c727f2f6
test "$(sha256sum -- "$2" | cut -d' ' -f1)" = e16e4a1a1b996d14d0df23c491336af9704f4350b81d8803249c382c284f6a2b
test "$(sha256sum -- "$3" | cut -d' ' -f1)" = 8169c3a0bef0568cf6c60ba391dc2f13fcb8fb93ff8fa6b43585b5bf8f64874e
python3 "$suite/prepare.py" "$1" "$root/fresh" --server-jar "$5"
python3 - "$2" "$3" "$root/fresh" <<'PY'
from hashlib import sha256
from pathlib import Path
from zipfile import ZipFile
import sys

package,proof,root=map(Path,sys.argv[1:])
region='region/r.-2.1.mca'
target=root/'ORIGINS-Private-Rehearsal'/region
raw=proof.read_bytes()
def sha(b):return sha256(b).hexdigest()
if (root/'source.sha256').read_text().strip()!='865e134ae41bb38956b0c450110a9efe687b150a314ac51c755fcec0c727f2f6':
    raise SystemExit('Unexpected copy of hosted fixture')
if sha(target.read_bytes())!='6c407b80d2cf9254e23396fda3e9cd3fcd5bbe1cef010a155a3de27d0b878d20':
    raise SystemExit('Unexpected source Ashford region')
if sha(raw)!='8169c3a0bef0568cf6c60ba391dc2f13fcb8fb93ff8fa6b43585b5bf8f64874e':
    raise SystemExit('Unexpected Ashford proof')
with ZipFile(package) as z:
    new=z.read(region)
if sha(new)!='2f2f31ef1864fe90c290a56e0a03af61a9947613b5f1d43d12372566e99f0126':
    raise SystemExit('Unexpected candidate Ashford region')
tmp=target.with_suffix('.mca.stage')
with tmp.open('xb') as f:f.write(new)
tmp.replace(target)
with (root/'Ashford-Shale-Bench-Proof.json').open('xb') as f:f.write(raw)
PY
node "$suite/run.mjs" "$root/fresh" "$4" --ashford-shale-bench-only
