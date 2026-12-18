# F018 Concord Prism · unbound Relic art

Pinned Stage II v0.22 SHA 4c547803542a6755e661988d5627c7a778b4af85e32e0339c338b653432484b2
identifies Ralts / Priest / Relic, catalog interaction Transfer Attunement.
The family is **agent-reviewed**, not user-approved or implemented.

The metal cradle has a true mirror plane and a low joined base. Two
separately seated jade pieces are deliberately asymmetric, split by an open
cleft. The rose seam is a narrow non-emissive mineral accent with subdued
values, not a glowing cube. The 16 and 32 sprites have independently
authored colored planes and negative-space witnesses. Grouped Blockbench
cubes and Java faces share exact bounds, texture and UV mapping.

Build: python world-zero/art/concord_prism.py PINNED_CATALOG.json NEW_EDITABLE.zip
Tests: set ORIGINS_STAGE_II_CATALOG and run
python -m unittest discover -s world-zero/art -p test_concord_prism.py.
Render: blender --background --threads 2 --python
world-zero/art/render_concord_prism.py -- NEW_EDITABLE.zip NEW_VIEW_DIRECTORY.
Sheet: python world-zero/art/concord_prism_studio_sheet.py NEW_EDITABLE.zip
NEW_VIEW_DIRECTORY REVIEW.png.

No item carrier, pack metadata, slot policy, item predicates or issue hooks
are supplied. Render is offline from the exact exported Java asset, not
actual Minecraft footage or client pose validation.
