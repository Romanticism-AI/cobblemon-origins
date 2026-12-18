# Archived frost and mountain fauna sprite review

Nine distinct historical `echo_shard` CMD paths were verified against the exact
legacy catalog, override table, linked models and PNGs. Both new sizes are
independently hand-authored. The matched board uses old native pixels
nearest-sampled at the labeled scale next to 1x redraws, on light and dark.

- 430312 Permafrost Ivory: old, inward-growing C-curve with warm ivory bands.
- 430313 Glacier Fang: cool opaque taper with a squared root.
- 430331 Ice Splinter: acute jagged shape with sparing bright fractures.
- 430332 Shelf Ice: broad, low slab with horizontal cloudy layers.
- 430341 Spheal Whiskers: short rounded pink downward V.
- 430342 Sealeo Whiskers: drooping darker paired crest.
- 430343 Walrein Fang: broad beige root tapering down to a hooked point.
- 430711 Green Shale: matte moss-green sediment broken on horizontal beds.
- 430712 Pupitar Armor Shard: lavender segmented carapace with an angular split.

Run `python archived_frost_mountain_drop_redraw.py MODELS.zip Legacy-Catalog.json OUT`
with Pillow 11.3.0. Export rejects input hash mismatches. Set
`ORIGINS_ARCHIVED_MODELS` and `ORIGINS_ARCHIVED_CATALOG` for exact-input tests.
Review only. No mounting, drop additions, item dispatch, or world changes.
