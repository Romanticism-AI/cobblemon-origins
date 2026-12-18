# Workshop sprites, second review batch

Native 16px and separately drawn editable 32px for Frostiron Ore 423213,
Frostiron Brace 423240, Cistern Fitting 423244, Meltwater Trail Cake 423245.
The ore shows thin cold veins on split host rock, not an ingot. The brace
has offset flanges and dark drilled holes, unlike a textile wrap. The
copper fitting has two differently oriented pipe sockets and local
patina. The cake has browned crust and a distinct layered cut crumb.

The before sheet uses four exact archived flat PNGs: Frostpine Field Art
ore, the Moraine Field Art flat brace and cake, and the Cistern Fitting
optional flat icon (not the matching held geometry). Before is sampled
nearest-neighbor only to the stated dimensions, and both new sizes are
shown at true 1x on dark and pale backgrounds. This is not live client
visual proof. The compiler pins those exact four prior files and rejects
a replacement comparison. Supply them as the four key-named PNGs and run
python3 world-zero/art/workshop_sprite_redraw.py BEFORE_DIR NEW_OUTPUT.

The candidate uses only a new isolated namespace and has no pack.mcmeta,
carrier override, automatic mounting, underlay modification, or new item
or recipe. Existing CMDs, optional stock predicates, item models and
geometry stay unchanged. The manifest preserves existing route references
for later review, not permission to change them.
