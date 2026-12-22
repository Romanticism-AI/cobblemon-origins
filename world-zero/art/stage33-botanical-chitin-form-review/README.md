# Four remaining canonical held botanical/chitin/wick art forms (OFF)

F053 Canopy Barb 641212, F054 common Chitin Shaving 641216,
F054 rare Shear Serration 641218, F086 rare Counterglow Wick 641346.
Exact previous source literal rows and stage33 all-153 report pinned,
prior native RGBA verified. No changes to item identity, categories,
reserved codes, one-above fallback, loot or active resource pack.

Curved woody thorn, open peeled chitin ribbon, wide rigid saw-edged
chitin and warm-capped upright split wick are manually authored
native 16px candidates. Stock stick/string/flint/blaze rod/charcoal
and fern asset PNG sources are exact official 1.21.1 references
only; no stock art copied into the review ZIP. At true 1x there
are visible form differences, but Canopy Barb can read a twig,
Chitin Shaving as curled hardware, Shear Serration as a blade fragment,
and Counterglow Wick a candle. Retain prior brighter Wick for native
warmth against the dark backdrop: the new lower split braid does
not automatically justify replacing it. Five of six shifted-mask
pairwise overlaps improve, mean approximately .60→.50; the
Canopy Barb/Counterglow Wick shape overlap worsens, explicit HOLD.
A structural comparison is not independent/block-client visual
approval.

```sh
python world-zero/art/stage33-botanical-chitin-form-review/export.py \
 EXACT_JAVA_1_21_1_CLIENT.jar NEW_REVIEW.zip NEW_COMPARISON.png
ORIGINS_STOCK_CLIENT=EXACT_JAVA_1_21_1_CLIENT.jar \
 python world-zero/art/stage33-botanical-chitin-form-review/test_review.py -v
```

Three targeted tests cover exact prior source, native margin, binary
alpha and connectivity, six pair comparison with explicit held
pair, clipping refusal and deterministic original-only archive.
No new selector, mounted resource pack, graphical client or server.
