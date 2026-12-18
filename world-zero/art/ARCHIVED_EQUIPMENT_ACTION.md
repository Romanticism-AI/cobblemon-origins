# ORIGINS historic action sprite redraw

Private studies for two exact archived identities. Four independently hand-plotted
Loom positions keep one continuous 4-connected pale silk line at actual 16px.
With tension the span narrows vertically while the silk midpoint moves progressively
left; the small purple head shifts through the old action sequence (no head while
idle, distinct y position in all three draw states). Walnut cedar and purple wraps
are different from the olive/ivory-feather surface of Windfeather. The marine
Breakwater has green-blue shell scutes, a worn ivory rim, shallow chips and a
broad taper, not the angular slate shape/material of Cistern Buckler.

| Identity | Historical carrier/CMD | Exact state | Source output |
|---|---|---|---|
| Galvantula / Loom Bow (Arco de urdimbre) | bow / 421807 | idle | 421807.png |
| same | same | pulling | loom_pull0.png |
| same | same | pulling + pull ≥ 0.65 | loom_pull1.png |
| same | same | pulling + pull ≥ 0.9 | loom_pull2.png |
| Blastoise / Breakwater (Rompeolas) | shield / 421803 | idle | 421803.png |
| same | same | blocking | 421803.png |

The two documented historical archives have pixel-identical references despite
different PNG encodings. The archived blocking model already carries a separate
held transform while both shield dispatch models share a single flat texture.
Consequently the shield needs one authored base depiction, not a fabricated
“block” sprite. Retiring the old pixels is limited to this candidate; retain
all historical archives, exact selectors, model faces and dispatches unchanged.
Neither source species is authorized as a playable evolved-form bond; nothing
here creates a gameplay alias, equip ability or a usable pack.

Compare on the fixed board or nameless contact sheet at nearest-neighbor 32/16;
a literal 16×16 inset per cell is provided. No actual game view, usability or
installation is asserted. Exact source indices and partial states come from
the original model predicates, not the row with the most recent art.

```sh
python world-zero/art/archived_equipment_action.py ORIGINS-3D.zip ORIGINS-Models.zip NEW_REVIEW_DIR
ORIGINS_HISTORICAL_SPRITE_ZIP=/path/to/ORIGINS-3D.zip \
ORIGINS_HISTORICAL_MODELS_ZIP=/path/to/ORIGINS-Models.zip \
python -m unittest discover -s world-zero/art -p test_archived_equipment_action.py -v
```

This adds six reviewed archive state slots via five hand-authored image files.
Across the two archive studies: eleven of sixteen states redrawn, five deferred
(Beacon, Briar, Molt, Spur, Thermal); none were counted as modern aliases.
