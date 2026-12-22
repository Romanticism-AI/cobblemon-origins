# Seven held rare material identities — native 16 and selected 32 (OFF)

F028 Scentstone Nodule 641114, F030 Cloudglass Needle 641122, F033
Magnetite Scale 641134, F073 Scentglass Lens 641294, F075 Hollow
Hornstone 641302, F089 Fault Eyelet 641358, F090 Boreweight 641362.
Exact stage33 rare signatures and fallback thresholds preserved.
Scentstone, Magnetite and Hollow Hornstone use the exact stage33
alternate-material native raster as baseline, verified against the
prior all-153 report; their old pre-stage33 32px preferences are
separate and not superseded. Other comparators use exact signed prior
16px source. All input source/report and prior RGBA hashes verified.

Seven separate native 16px alternatives render filled mineral recess,
thin cold needle, pointed metallic scale, rose optical lens, hollow
curved stone horn, square chipped through-aperture and dense socketed
plumb weight. The glass lens and square eyelet also have **independently
hand-authored 32px studies**, not enlarged 16px drawings. The second
board explicitly labels native 32px and its 16px nearest projection.
Stock flint, iron nugget/ingot, amethyst shard, goat horn and spyglass
are exact 1.21.1 asset references only; no stock pixels copied.

The 16px comparative masks give a real mixed result: 12/21 pairwise
maximum shifted Jaccard overlaps decrease, mean .62 → .57. This is
not a reason to replace all seven. Retain previous thin diagonal
Cloudglass Needle; Scentstone and Hollow Hornstone prior source and
older decisions remain preserved. New 32px lens/eyelet make curvature,
rim thickness and aperture detail clearer enlarged but can still read
as generic pink gem or ring at slot size. The other rare artifacts
remain exact-object visual HOLD. No active resource-pack rewrite,
selector, native issuance, loot change, or approval.

```sh
python world-zero/art/stage33-lapidarist-form-review/build_review.py \
 EXACT_JAVA_1_21_1_CLIENT.jar NEW_REVIEW.zip NEW_COMPARISON.png NEW_32_COMPARISON.png
ORIGINS_STOCK_CLIENT=EXACT_JAVA_1_21_1_CLIENT.jar \
 python world-zero/art/stage33-lapidarist-form-review/test_review.py -v
```

Three focused deterministic tests: exact two prior source paths and
published identities/RGBA, connected binary-alpha hand-drawn native
16/32, independent 32 art, explicit mixed metrics, clipping refusal,
and candidate-only archive layout. No graphical client/server launch.
