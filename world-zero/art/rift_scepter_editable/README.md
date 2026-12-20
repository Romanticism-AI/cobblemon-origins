# Rift Scepter — F007 review only

Manually authored 32-pixel inventory and editable Java item/Blockbench
visual study. Unlike the previous fork, the interrupted bronze frame
encloses a genuinely separate lavender crystal rather than a solid head.
The stock mace/blaze rod and previous ORIGINS icon were used for visual
comparison, not imported as sprite content. At a nearest 16-pixel
inventory scale the center is still independent. The original 32-pixel
source is retained.

The 30 cuboids have independent calibrated apertures and legal Java
z-rotations. Both held views and the reverse were projected from the
authored tiles; this is an offline visual study, not a native screenshot.
No item override, pack metadata, model selector, Spatial Anchor authority
or game-issued item is created.

```sh
PYTHONPATH=world-zero/art/pursuit_horn python3 -B \
  world-zero/art/rift_scepter_editable/export_rift_scepter_review.py \
  world-zero/art/rift_scepter_editable/rift_scepter_source.json NEW_DIR
python3 -B world-zero/art/rift_scepter_editable/test_rift_scepter_review.py
```
