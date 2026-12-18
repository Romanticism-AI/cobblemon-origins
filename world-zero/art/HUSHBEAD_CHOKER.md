# F015 Hushbead Choker · unbound Necklace art

Stage II v0.22 F015 is Misdreavus / Rogue / Necklace, Hushbead Choker,
Hushed Arming. The row is agent-reviewed, not user-approved or verified
in-game. Interaction is stored only as source evidence, not implemented.

An open graphite horseshoe is the dominant shape, followed by three
unequal dark facet beads in ash, wine and ink and an understated rear
catch. No skull or animation is represented. Grouped editable Blockbench
cubes and Java geometry use the same atlas and per-face UVs. A front,
reverse and fastening-focused studio view derive from the exact Java
model and atlas. Independent 16 and 32 pixel sprites preserve an actual
transparent loop and are not automatically used by the Java geometry.

Build: python world-zero/art/hushbead_choker.py PINNED_CATALOG.json NEW_EDITABLE.zip
Tests use ORIGINS_STAGE_II_CATALOG with
python -m unittest discover -s world-zero/art -p test_hushbead_choker.py.
Studio: blender --background --threads 2 --python
world-zero/art/render_hushbead_choker.py -- NEW_EDITABLE.zip NEW_VIEW_DIRECTORY.
Sheet: python world-zero/art/hushbead_choker_studio_sheet.py NEW_EDITABLE.zip
NEW_VIEW_DIRECTORY REVIEW.png.
No equip or cosmetic renderer, pack metadata, item predicate, client test,
issuer, or gameplay change is provided.
