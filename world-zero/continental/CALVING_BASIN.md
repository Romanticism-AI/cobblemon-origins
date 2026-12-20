# Calving Basin — Hangingwater to Iceglass

A broad glacial amphitheater west of the signed Hangingwater campaign ridge.
An oblique moraine backs into a split, ice-filled central wash; limestone
courses sit in the higher scarps, and moss occurs only in sheltered low
pockets. There is deliberately no grove above the existing treeline, no fake
town, and no mandatory quest detour. The ice is static dry blocks.

The shared entrance is 259 old dry steps from the existing Hangingwater
Shelf. A 50-edge approach leads to a fork, where a lower wash and an upper
drift terrace form a **360-edge circuit** with independent legs. Existing
native blocks and all 32,671 old connected stance distances in the target
region are unchanged. Exactly one dry edge joins the old ridge and the
candidate. Other Anvil-region boundaries are outside the new footprint.

| Part | Native standing feet |
|---|---|
| Hangingwater Shelf | -1746, 123, -1608 |
| Old ridge contact | -1755, 138, -1830 |
| Candidate contact | -1756, 138, -1830 |
| Lower / upper fork | -1795, 125, -1829 |
| Loop reunion | -1896, 124, -1888 |

The compiler accepts only the exact combined Scoria Material V2 review
archive and reserved continental ownership mask. It exports one optional
native region enclosed in a review ZIP. Its original target region is
also byte-identical to the canonical 42-region archive, but a different
outer archive is not silently substituted. No save metadata, installed
travel, runtime behavior, signs, drops, gathering grants, or new spawn
definitions.

```sh
python3 -B world-zero/continental/calving_basin.py EXACT_COMBINED_REVIEW.zip \
    Continental-Masks.json.gz REVIEW.zip --codec-zip CODEC_ONLY.zip
python3 -B world-zero/qa/verify_anvil_with_minecraft.py CODEC_ONLY.zip \
    --server-jar PINNED_MOJANG_1_21_1
blender -b --python-exit-code 1 --python world-zero/art/render_calving_basin.py -- \
    EXACT_COMBINED_REVIEW.zip REVIEW.zip PINNED_STOCK_CLIENT_JAR OUTPUT_DIR
```

Minecraft's Java code reads the region offline. The standing-eye comparisons
use native geometry and exact 1.21.1 textures in Blender, not game lighting,
native client controls, or a live server. Keep unmounted pending visual and
campaign review.
