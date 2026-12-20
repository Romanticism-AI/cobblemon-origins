# Three-realm access atlas

Build after producing the exact late three-realm reference and the exact
three-realm access archive. The generator checks the terrain and mask hashes
and each region member; it refuses a different build. The comparison depicts
native dry top columns only. Cropped at Anvil-region edges, hillshade uses
a local derivative. Colors are averages from the pinned stock 1.21.1 client,
not live rendered lighting. The low-resolution reserve overlay denotes
planning ownership, not land generated or in play.

The HTML is self-contained and does not fetch scripts, assets or map data.
The more recent map includes all 21 signed locations and three actual
graded links. Access counts use separate offline top-surface graph evidence
and do not mean native traversal, runtime placement or visual approval.

```sh
python3 -B world-zero/atlas/realm_access_atlas.py \
  --old EXACT_LATE_REVIEW.zip --new EXACT_ACCESS_REVIEW.zip \
  --client STOCK_1_21_1.jar --routes EXACT_LATE_ROUTES.json \
  --mask EXACT_CONTINENTAL_MASKS.json.gz --out ORIGINS-Atlas-Tres-Reinos.html
node world-zero/atlas/test_realm_access_atlas_canvas.cjs ORIGINS-Atlas-Tres-Reinos.html
ORIGINS_CHROMIUM=/path/to/chromium \
  node world-zero/atlas/test_realm_access_atlas_browser.cjs ORIGINS-Atlas-Tres-Reinos.html
```

The first test requires `@napi-rs/canvas`; it exercises real tile image decoding
and the JavaScript in a simulated DOM at both desktop and mobile viewport
sizes. The second test requires `playwright` and Chromium and uses the original
offline page as a local file in a real browser.
