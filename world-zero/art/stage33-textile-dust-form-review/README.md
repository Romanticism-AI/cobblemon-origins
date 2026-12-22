# Seven held stage33 tuft/pulp/dust material forms (OFF)

Exact current all-153 art report holds for F048 Coiled Fleece 641192,
F049 Night Pollen 641196, F056 Conductive Tuft 641224, F057 Gill Pulp
641228, F073 Warm Fur 641292, F074 Softfelt Tuft 641296, F076 Scree
Meal 641304. These are all existing common-specific identities, not
new drops, and exact IDs, categories and one-above fallback are
unchanged. Exact previous literal source pixels are reconstructed and
raw RGBA hashes independently checked against the prior published
stage33 report. Previous assets remain intact.

Round compact fleece curl, pale individual pollen grains, sharply
bristled hair tuft, radial folded gill section, trailing fur strip,
low softfelt puff and low coarse-grain meal are separate physical
forms rather than generic rocky/cloth blobs with varied colors.
Stock 1.21.1 leather, string, gunpowder, glowstone dust, wool and
mushroom assets provide visual reference; no stock textures included
in candidate review archive.

All 21 pairwise maximum-shift shape overlaps decrease (mean .78 → .60)
but this measures only opaque masks, not perceived quality. Warm Fur's
new elongated strip reads more like a feather; **retain old ragged
pelt as editorial preference**. Coiled Fleece can read a roll, pollen
seeds, Conductive Tuft a crown/claw, Gill Pulp a shell, Scree Meal a
generic sand pile. No independent recognition/client approval and
no new selector. True 1x dark/pale and monochrome cards plus exact
previous/alternate board; the prior optional resource pack is never
rewritten.

```sh
python world-zero/art/stage33-textile-dust-form-review/build_review.py \
 EXACT_JAVA_1_21_1_CLIENT.jar NEW_REVIEW.zip NEW_COMPARISON.png
ORIGINS_STOCK_CLIENT=EXACT_JAVA_1_21_1_CLIENT.jar \
 python world-zero/art/stage33-textile-dust-form-review/test_review.py -v
```

Three targeted deterministic tests cover source/identity/RGBA pins,
connected native masks, lower pairwise overlap, clipped-negative refusal,
and original-only review archive. No native gameplay or client launched.
