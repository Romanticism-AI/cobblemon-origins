# Driftglass Watch | native-mesh studio inspection

This offline read-only Blender review renders unit-area quads only at the
actual exposed faces of blocks from the pinned Slatewake region candidate.
Every occlusion test considers the original region outside the camera crop too;
missing geometry is not filled. Face colors are representative swatches with
subtle contrast at cube scale, not vanilla textures. The view direction and
light are studio choices. Each camera's eyes are exactly 1.62 blocks above
a checked walkable stance on the signed upper trail and its sampled witness
ray reaches the correct door unhindered.

Run from the repository root with an exact Slatewake candidate and a **new**
output directory:

```sh
blender --background --factory-startup --python-exit-code 3 \
  --python world-zero/art/render_driftglass.py -- \
  --world world-zero --archive review-input/Slatewake-Basin-Region.zip \
  --out review-driftglass-studio
```

The script reuses the strict native reader from `rimefold_basin.py` and checks
the exact archive SHA-256, exact Anvil region payload, door witness and camera
floors before rendering. Results do not start a server, modify source terrain,
or count as visual gameplay or Minecraft client approval.

## Art assessment

The two passes establish legibility as a passage, not as a survey watch.
Both see the matching opening and daylight beyond from the signed route. The
north footing is elevated and its fractured roof makes a distinctive silhouette.
From the south, the narrow raised tread has only the portal as a focal target;
the watch appears to perch on a clean-sided plinth. The existing copper blocks
read as small pegs in shadow; at approach distance the records recess is not
recognizable. Smooth color-swatch materials do not reproduce Minecraft stone
brick seams; the textures and actual client lighting still need review.

Recommended follow-on: keep the south roof silhouette and north break;
first target a **west/downhill survey bay** as visible scenery, not a second
route. Frame a sideward valley sightline with a recessed timber (or copper)
sighting beam and a low masonry work surface in the existing side bay. Make
the station say what it did before adding lighting or signs. Use low terraced
talus shoulders beside the approach below the signed tread to reduce the
plinth/boardwalk impression, with a conspicuous short stone landing at each
portal if permitted. Keep the exact X=-1838 axial through-route, all current
signed footing and headroom, both open portals, and existing entry rays.
Verify side-opening fall risk before proposing anything walkable. None of
these recommendations has been built here.
