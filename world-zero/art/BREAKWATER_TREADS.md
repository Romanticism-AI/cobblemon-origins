# F017 Breakwater Treads · unbound preview art

Pinned Stage II v0.22: Piplup, Hunter, Feet, Shore Brake (agent-reviewed).
This intentionally has no relation to the archived Blastoise shield.
The paired short waxed-blue boots have broad chamfered toe rafts,
open cuffs, ochre exterior heel brakes and seven short staggered sole
lugs per boot. Physical spacing between the lugs is visible on the
bottom studio view. No sharp studs, armor costume, or player skin edits.

The editable Blockbench stores grouped per-foot upper and tread shapes
and its exact embedded PNG. Java model export uses the same per-face
UVs and voxel bounds. Display geometry is a loose pair for review;
nothing replaces, equips or draws over vanilla Feet armor. The independent
16 and 32 PNGs are not automatically bound to the model or to an item.
No gameplay/issuance, recipes, aliases, pack metadata or predicates.

Build: python world-zero/art/breakwater_treads.py PINNED_CATALOG.json NEW_EDITABLE.zip
Test: set ORIGINS_STAGE_II_CATALOG and run
python -m unittest discover -s world-zero/art -p test_breakwater_treads.py.
Render: blender --background --threads 2 --python
world-zero/art/render_breakwater_treads.py -- NEW_EDITABLE.zip NEW_VIEWS_DIRECTORY.
Sheet: python world-zero/art/breakwater_treads_studio_sheet.py NEW_EDITABLE.zip
NEW_VIEWS_DIRECTORY REVIEW.png.
The isolated offline renderer is not a Minecraft screenshot or in-client visual test.
