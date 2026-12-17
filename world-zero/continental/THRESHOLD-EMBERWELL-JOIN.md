# Threshold Archive → Emberwell

The neutral hall now has one physically complete private authoring connection across the original south boundary to the canonical Emberwell approach. It is an offline geometry result, not open in a server.

- Archive `(-90,76,-101)`, south apron `(-132,74,301)`, Emberwell `(-896,102,605)`.
- Exactly one ownership seam: Confluence `(-147,79,301)` to Moltres `(-148,79,301)`. No edits to either ownership mask.
- 1,512 dry foot moves in both directions (about 5:50 at the reference pace), with an optional outlook above a dry wash.
- 742 new neutral and 114,149 new Moltres voxels, separate outputs. Zero overwrites of prior archive or Ashford columns. Six Moltres jobs are exact mask-validated and mutually chunk-disjoint.

```sh
python3 world-zero/continental/threshold_emberwell.py \
  --mask build/continent/Continental-Masks.json.gz \
  --neutral-mask build/continent/Threshold-Archive-Neutral-Mask.json \
  --neutral-job build/continent/Threshold-Archive-Neutral-Job.json \
  --ashford-dir build/ashford --out build/continent [--band redwater_03]
python3 world-zero/continental/test_threshold_emberwell.py \
  build/continent/Continental-Masks.json.gz \
  build/continent/Threshold-Archive-Neutral-Mask.json \
  build/continent/Threshold-Archive-Neutral-Job.json build/ashford
```

Use the pinned Ashford `99151b98bbe7f5568ab4a72a10858322fd7d8eff` outputs. The tool checks every prior Ashford job's aggregate digest, the proof and gate digests, the old archive job and mask, and the realm mask. The new neutral output is `Redwater-Join-Neutral-{Mask,Job}.json`, with an exact, independently replayed scope. Use `--band` for just one realm job; omitting it never emits one. No server, installation, factions, or dungeon activation.
