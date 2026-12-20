# Reedglass Sluice — Diversion Gallery counterhead

The existing low copper sill read as a stand-alone rail. This candidate
connects it to the vaulted roof using a deepslate-and-copper headstock,
paired vertical shafts and matching inspection lamps. The basin stays
visibly lower: the head is a dormant hydraulic mechanism, not a door,
climb, pressure plate, water source, or gameplay trigger. The north and
south walks go around it, as before.

Under the exact native Job and Proof, this strictly additive overlay
changes only 18 formerly empty voxels in one region. It preserves all
47,409 old reachable stances, each of their next steps, all 796 protected
controls and path/fixture cells, the five signed interior sight rays and
175 signed walk stances. With the encounter plane filled in the proof
only, the separate road return still takes 98 dry steps. Mutations
blocking the inspection, staging or return marks fail closed.

The eastern entrance and Flood Datum region is byte-identical. In the
exact composed archive, the old upper-road eye ray already hits the datum's
foreground block at (1552, 71, 670), rather than the lamp at (1551, 72,
670); the close sluice-contact ray does see the lamp. This discrepancy
from the initial authored datum proof predates the counterhead and is
measured unchanged, not claimed fixed. A future exterior visibility edit
must be separate from these protected chamber changes.

```sh
python3 -B world-zero/continental/reedglass_counterhead.py EXACT_LATE_REVIEW.zip \
  Reedglass-Sluice-L3-Sparse-Job.json Reedglass-Sluice-L3-Proof.json \
  Continental-Masks.json.gz REEDGLASS_COUNTERHEAD_REVIEW.zip --codec REEDGLASS_COUNTERHEAD_CODEC.zip
python3 -B world-zero/continental/test_reedglass_counterhead.py EXACT_LATE_REVIEW.zip \
  Reedglass-Sluice-L3-Proof.json REEDGLASS_COUNTERHEAD_REVIEW.zip
python3 -B world-zero/qa/verify_anvil_with_minecraft.py REEDGLASS_COUNTERHEAD_CODEC.zip \
  --server-jar PINNED_MOJANG_1_21_1_JAR
blender -b --python-exit-code 1 --python world-zero/art/render_reedglass_counterhead.py -- \
  EXACT_LATE_REVIEW.zip REEDGLASS_COUNTERHEAD_REVIEW.zip STOCK_1_21_1_CLIENT_JAR REVIEW_DIR
```

Stock-textured Blender reviews sample the exact first animated stock lamp
frame and use matched cameras with deliberately labeled point-lamp proxies.
No native-client lighting, activated sluice, battle, species designation,
inventory reward, server startup or installation is implied.
