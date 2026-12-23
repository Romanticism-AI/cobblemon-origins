# Second hand-keyed native item batch (OFF)

Eight additional candidate identities from the same immutable 153-texture archive. This batch is disjoint from the first eight and contains **no model, selector, carrier, loot rate or gameplay changes**. It uses the same native 16×16 review harness and compares actual prior textures, full candidate artwork at inventory scale with light and dark slots, binary silhouettes, and enlarged details.

The original sprites were inspected before drawing: Cloudglass Needle lacked a needle eye, Coiled Fleece lacked a distinctive coil, Night Pollen resembled a blue stone mound, Conductive Tuft resembled a plain yellow lump, Scentglass Lens resembled a pink disk, Counterglow Wick resembled a stick, Boreweight resembled a pendant, and Shear Serration resembled a leaf. The new artwork gives each an independently hand-keyed form. Shear Serration is now a rigid stepped chitin strip, although native-scale perception could still read it as foliage or an insect fragment; Night Pollen also remains hard to distinguish without a tooltip. These are deliberate **visual holds**, not automatically approved replacements.

The actual released Minecraft item textures were studied for color-plane grouping, clear silhouettes and material clues without copying or redistributing stock art. New pixel data is directly authored in the source JSON; no scaling or algorithmic texture generation.

```
python export_batch2.py /path/to/exact/historical153.zip /tmp/dec23-drop-batch2
ORIGINS_PRIOR_DROP_ART=/path/to/exact/historical153.zip python test_review.py
```

Output is a texture-only optional ZIP, a comparison image, and reproducible proof. Not independently approved or tested in a native authenticated client.
