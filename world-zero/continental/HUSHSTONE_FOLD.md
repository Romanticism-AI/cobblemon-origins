# Hushstone Fold — early Articuno

A side hollow between Frostpine Echo Ledge and Moraine Intake. Compression
has pushed up two pale calcite beds against darker glacial ribs. The low
stone aisle opens into a 3×3 dry, three-block-clear calcite pocket for a
proposed **level-3 base Abra F007**. Articuno and Mage are the pinned
catalogued classification; this does not approve a new encounter,
behavior or spawn. Existing Starly/Chingling and other hunts are untouched.
The old campaign road remains open, not redirected through the hollow.

| Exact dry route | Edges |
|---|---:|
| Chingling foothold → Moraine Intake (current reviewed map) | 1,977 |
| Chingling → Hushstone viewing stance | 1,015 |
| Hushstone viewing stance → Moraine Intake | 1,014 |
| Old road contact → viewing stance | 26 |
| Viewing stance → dry sheltered regroup | 16 |

A visit adds 52 edges to the current through-route. The older 1,756-edge
measurement used a different archive and endpoint; the figures here are
from the exact pinned late review. The separate regroup route is
reversible, all dry non-sliding stands, and loses sight of the bed behind
stone. The viewing stance sees the bed center from 8.269 blocks away.
A geometry mutation blocking the sole old-road join isolates the whole
extension; no hidden shortcut and no old block change.

The addition spans 3,716 previously empty columns, with 3,593 dry
reachable top stances and 57,407 native blocks. Every 83,885 earlier
reachable stance distance in the target Rimecross-containing region is
unchanged. There are no encounters, XP, items, gates, fluid mechanics,
resource nodes, or automatic mounting hooks in the candidate.

```sh
python3 -B world-zero/continental/hushstone_fold.py EXACT_LATE_REVIEW.zip \
  Continental-Masks.json.gz EXACT_STAGE_II.json EXACT_COBBLEMON.jar HUSHSTONE_REVIEW.zip \
  --codec HUSHSTONE_CODEC.zip --route-proof HUSHSTONE_ROUTE_PROOF.json
python3 -B world-zero/continental/test_hushstone_fold.py EXACT_LATE_REVIEW.zip HUSHSTONE_REVIEW.zip
python3 -B world-zero/qa/verify_anvil_with_minecraft.py HUSHSTONE_CODEC.zip \
  --server-jar PINNED_MOJANG_1_21_1_JAR
blender -b --python-exit-code 1 --python world-zero/art/render_hushstone_fold.py -- \
  EXACT_LATE_REVIEW.zip HUSHSTONE_REVIEW.zip STOCK_1_21_1_CLIENT_JAR REVIEW_DIR
```

Keep uninstalled. Compatible geometry and stock-texture standing-eye
studio renders are review evidence, not native movement or art approval.
