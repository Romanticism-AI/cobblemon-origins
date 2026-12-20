# Windfold Stormfern Survey — proposed, OFF

A dry Herbalist workface circuit branching north from Windfold Tread.
**Runnel Shelf** is a low weathered pocket next to the entry bend;
**Split Rib Seam** is a narrow moss band between two irregular uprights
of exposed basalt rising out of the same slope; **Stonebraid Seep** is a
smaller upper face tucked into an existing boulder toe. No boards,
scripted signposts, or workbench copies are used to label the land.
The plant shown is native fern and proposes the existing **Stormfern
Fiber** economy item. Nothing about this sketch issues a fiber, creates
a resource provider, supplies item model data, grants XP, or sets a
resource grade, cooldown, or extraction permission.

Two natural access breaks connect the loop to the original route.
The dry loop uses 16, 40, 39, and 31 edges to and between the three
workfaces, then rejoins the original 114-edge marked trail:
**240 steps** in this support/clearance model, including eight repeated
short spur edges (232 unique). The viewed fern beds
are respectively 4.159, 5.128 and 4.002 blocks from their standing
eye witness. All 37 proposed ferns stand in existing or new moss soil;
no visible gatherable was activated. This is not a native player walk,
harvesting test, or field-of-view approval.

The isolated optional variant adds 185 voxels (including thin ferns)
and changes 15 existing soil caps in five exclusively new-substrate
packets across two Zapdos regions. The remaining 53 region members
are byte-identical to the exact Windfold Tread parent. No authored
terrain was removed. The exact output rebuilds byte-for-byte, and a
full native-packet dry route replay preserved all 42 distances to
the 21 signed original destinations. The rock fabric is tuff, basalt, and andesite.
The official codec receipt exercises only the two modified regions;
the existing full world read applies to the separate parent lineage.

```sh
python3 -B world-zero/continental/windfold_stormfern_survey.py \
  WINDFOLD_TREAD_OFF.zip EXACT_ZAPDOS_ECOLOGICAL.zip SURVEY_OFF.zip
python3 -B world-zero/qa/verify_windfold_stormfern.py EXACT_LATE_REVIEW.zip \
  WINDFOLD_TREAD_OFF.zip SURVEY_OFF.zip EXACT_LATE_ROUTES.json
blender -b --python-exit-code 1 --python world-zero/art/render_windfold_stormfern_eyes.py -- \
  WINDFOLD_TREAD_OFF.zip SURVEY_OFF.zip EXACT_STOCK_1_21_1.jar EYES_FOLDER
```

The exact 55-region survey review candidate is
`10d9509c52574a9783153b81a9800139f20789dce963ad84fbb316c4b464992a`.
