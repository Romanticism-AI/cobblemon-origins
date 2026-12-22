# Four held Stage33 quill/barb inventory identities

The all-153 stage33 sprite report carried specific visual holds on
four almost identical diagonal spines from two adjacent families: F059
Scree Quill (641236 common), Serrate Barb (641238 rare), F060 Fork Quill
(641240 common), Crimson Barb (641242 rare). This study preserves the
exact identities, rarity, model reservations and one-above fallback.
The results are original alternate pixel studies only; all previous
sprites, the prior pack, selectors, native issuance and loot table
remain unchanged.

The old source/manual and current all-153 art report are exactly pinned.
Every previous sprite is reconstructed directly from its literal rows
and checked against the report's raw RGBA SHA-256; the comparison board
shows the actual prior art. The official Java 1.21.1 feather, bone, and
flint 16px asset source hashes ground the visual technique/reference.
No stock raster, color samples, or selectors enter the output archive.

The alternatives deliberately change form rather than recolor:
a broad feather with exposed quill shaft, an upright rigid serrated
spur with three teeth, a genuine two-lobed V-gapped fork feather, and a
thicker reverse-curved red hooked barb. The measured maximum-shift
pairwise silhouette Jaccard overlap decreases on all 6 pair comparisons,
from mean approximately .72 to .52. This measures only occupied-pixel
intersection-over-union, with each axis shifted -4..4; it does not
constitute visual approval or a human recognition study. The serrated
spur can read as a tiny comb/saw; the V feather as a fork; crimson as a
claw. Retain visual HOLD until independent/native review. The old
images remain available and no automatic promotion is proposed.

```sh
python world-zero/art/stage33-quill-barb-form-review/export.py \
  EXACT_JAVA_1_21_1_CLIENT.jar NEW_REVIEW.zip NEW_COMPARISON.png
ORIGINS_STOCK_CLIENT=EXACT_JAVA_1_21_1_CLIENT.jar \
  python world-zero/art/stage33-quill-barb-form-review/test_review.py -v
```

3 focused tests: exact prior RGBA identities, connected/binary-alpha native
art, six reduced silhouette overlap pairs, overflow refusal, exact original-
only deterministic archive. No server, client or mounted resource pack.
