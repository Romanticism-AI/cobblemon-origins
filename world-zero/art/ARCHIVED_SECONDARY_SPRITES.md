# Six archived secondary material redraws

Exact historical slots 434020/21/22/25/26/27 are unchanged. The 16px
and 32px compositions are authored independently, checked at true
size against the original pixels on dark and parchment. The scale is
a smooth blue layered oval; shell nacre is scalloped with broken
iridescent striations. The medallion's cloth loop distinguishes the
Watchkeeper Seal from stones and materials.

Run the authoring script with the pinned archive and catalog documented
in [the archive scope](ARCHIVED_MATERIAL_SPRITE_REDRAW.md):

```sh
python3 world-zero/art/archived_secondary_sprites.py \
  ORIGINAL_MODELS_ZIP EXACT_LEGACY_CATALOG NEW_ZIP NEW_SHEET_PNG
```

Output is limited to PNGs and provenance. No runtime assets, models,
bindings, crafting, item issuance, or public release behavior change.
