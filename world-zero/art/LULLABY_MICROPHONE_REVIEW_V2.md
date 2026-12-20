# Lullaby Microphone V2 — editable art review, no selector

F002's previous icon was a bulky, angled ruby object with a weapon-like
silhouette. This design uses a manually authored 32×32 pixel grid,
an ivory acoustic capsule with visible charcoal grille, asymmetric rose
suspension ear, slim plum grip and short bent cable. The 290 opaque
pixels are connected inside a transparent canvas (bounds 9,2 to 30,31).
The new 31-cube Blockbench source has a real gap in the suspension,
brass pins, front and rear physical grille bars, and an original
64×64 per-face pixel atlas. Every cube is connected and within 0–16.

The stock 1.21.1 reference comparison against the mace and blaze rod
uses the vanilla icons locally only, not imported into the exported
art. The new inventory icon is visibly distinct from those decoys at
32px; at 16px on a dark slot the grille weakens and the head could
still be interpreted as an old hand mirror. The real Blender studio
renders from the exact native cubes and authored UVs read as a period
microphone. No Minecraft GUI or held pose was actually captured.
Three exact tests passed. No item ID, preview selector, fallback,
production pack or item issuance changed. Separate review archive
without a pack.mcmeta; not installable as a resource pack.

    python3 world-zero/art/lullaby_microphone_review_v2.py EXACT_STAGE_II.json NEW_REVIEW.zip
    ORIGINS_ART_CATALOG=EXACT_STAGE_II.json python3 -B world-zero/art/test_lullaby_microphone_review_v2.py
