# Realm Waycraft pictograms (non-item)

Nine exact active-source semantic aliases from build_waycraft_art.py, in
private art review only: articuno, zapdos, moltres × route, dungeon,
station. Before images are recreated by the original **icon(key)** function,
then every resulting RGBA digest is checked against the exact sprite audit.
The old atlas and original resource-pack generator remain untouched. This
is not the companion common marks, quality badges or six dungeon sigils.

A real arrow silhouette is travel, an open arch is an activity threshold,
and a two-leg work surface with a central brace is a crafting station.
At literal 16px, read these roles before trying to identify the realm.
Articuno uses blue-grey split slate with a frosted stepped rim, Zapdos uses
green weathered framing and a brass crest/offset join, and Moltres uses
dark reddish clay with a broken terracotta lip and stepped oxide accent.
Contours and details differ by realm; the core silhouettes stay grammatical.
There are eighteen images for nine existing non-inventory semantic states.

Generate: python world-zero/art/redraw_realm_wayfinding.py EXACT_AUDIT_JSON NEW_DIR.
Tests: set ORIGINS_INVENTORY_SPRITE_AUDIT and run
python -m unittest discover -s world-zero/art -p test_redraw_realm_wayfinding.py.
No new aliases, mounts, recipes, access logic, position changes or live art.
