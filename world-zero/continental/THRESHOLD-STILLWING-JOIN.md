# Threshold Archive → Stillwing Court

A private dry terrain connector from the neutral archive to the actual Stillwing Court feet `(-1176,116,-502)`, crossing the existing territorial boundary from `(-222,80,-227)` to `(-223,80,-227)`. It follows a cold moraine bench with a short off-route lookout. The path directly meets the existing court's east aisle and does not replace either the court or the original Moraine approach.

- 1,497 dry steps each direction (about 5:47). The prior Moraine start remains exactly 67 steps beyond the court pad.
- Six bounded Articuno jobs, 162,384 new stable voxels and no new neutral writes.
- Original territory bytes, both prior neutral jobs, and the earlier Moraine and Stillwing Court geometries are unchanged. The road does not represent server activation.

```sh
python3 world-zero/continental/threshold_stillwing.py \
  --mask build/continent/Continental-Masks.json.gz \
  --neutral-mask build/continent/Threshold-Archive-Neutral-Mask.json \
  --neutral-job build/continent/Threshold-Archive-Neutral-Job.json \
  --redwater-mask build/continent/Redwater-Join-Neutral-Mask.json \
  --redwater-job build/continent/Redwater-Join-Neutral-Job.json \
  --court build/court/Stillwing-Court-Sparse-Job.json --out build/continent [--band crown_03]
```

The default only reports the proof. `--band` may emit exactly one `crown_01`–`crown_06` job. The historical court job digest is pinned and validated; do not substitute a legacy realm spawn or another lab.
