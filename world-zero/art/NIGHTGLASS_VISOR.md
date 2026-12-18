# Nightglass Visor — F013 wearable visual candidate

The archived F013 Stage II v0.20 Hoothoot revision explicitly names the
**Nightglass Visor** and lists **Head Slot · Light Armor**. The pinned Stage II
registry (db6e4a1, SHA-256 `4c547803…`) records F013 as a user-approved
**Hunter — Nocturnal Support** design direction. The updated group
vulnerability, Dream Eater and final coefficients remain pending in that
record; this art does not approve or export those mechanics.

These are original industrial night optics, not a generic helmet or a copied
Pokémon face: two recessed ruby lenses, a stepped brow, hinges, a raised bridge
and a physically hollow padded harness with a rear buckle. Ruby is a visual
interpretation, not a night-vision shader or a transparency promise. The
exported Java Block/Item inventory model does **not** implement a wearable armor
layer, actual head fit, hand presentation, or first-person lens viewing.
Only GUI, fixed and ground display poses are provided. That device-level
presentation requires a later native review. No pack is mounted, no stock
model is overridden and no live item ID is assigned.

Build: `python world-zero/art/nightglass_visor.py --out /new/art-directory`.
Regression: `python world-zero/art/test_nightglass_visor.py`.
Render externally: `blender -b --python world-zero/art/render_nightglass_visor.py -- /art-directory /new/review-directory`.
The render reads the actual Java JSON and atlas. It is not a Minecraft capture.

## Silhouette revision
In the first studio view the broad continuous bronze brows and square bottom
rails made the ruby optics read as two boxed goggles. The revised original
model uses stepped graphite hoods, inward brow feathers, a recessed narrow
nose bridge and tapered lower lens facets. Bronze is now reserved for witness
tabs, bridge and hardware. The native pixel icon mirrors the lower taper.
No approval, gear behavior or renderer/lighting settings changed.
