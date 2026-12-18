# Driftbreak Cornice — a Whiteout Cirque detour

Driftbreak is a short backcountry detour in Articuno, north of an
established stretch of Whiteout Cirque rather than beside the Whiteout
gate. The low route crosses an asymmetric drift-cut at the foot of a
folded moraine. One step from it, an uphill stone-brick deflector and the
remaining cap make a shallow lee rest bay; the bypass remains open even
for a player who never enters the refuge. The exposed high alternative
follows the pale cornice, not parallel marked lanes at one elevation.

- The branch ties into two actual old shoulders at `(-1205,169,-2493)`
  and `(-1115,170,-2501)`. Their old links to the signed campaign
  witnesses take 48 and 46 edges. The direct old campaign link remains
  96 edges; all old contact-pair shortest distances are conserved.
- The low and high branches have 154 and 210 edges between the old toes,
  or 248 and 304 between the old campaign witnesses. The signed paths
  pass offline clearance checks in both directions, and their separated
  approaches have no shared interior. The original road remains faster: the
  choices add 152 and 208 traversal edges against the old 96-edge link,
  not extra mandatory campaign distance.
- 3,848 formerly empty columns, 3,810 connected dry ground columns, two
  additive contact columns with the existing terrain. Signed treads
  and original native occupied columns remain unchanged. The original
  region contributes 148 untouched chunk packets.
- The exact twelve-field archive is required; only the original member
  `region/r.-3.-5.mca` is eligible to change. There is no installer,
  spawn, teleporter, XP, resource or active gameplay rule. This is not
  evidence for the stock capstone travel budget or client path timing.

The two stock-texture Blender views use the saved Anvil faces and actual
standing-eye positions on the treads. They are not Minecraft client
images. The low view demonstrates the masonry/rest bay and its ground
relationship, while the upper view studies the drift-cut skyline and
existing island margins. The bare region boundary in these partial
terrain views is not finished surrounding country.

From `world-zero`, build with `continental/driftbreak_cornice.py
TWELVE_FIELDS_GEOMETRY CONTINENTAL_MASKS NEW_OUTPUT`. Check the audited
archive with `qa/verify_anvil_with_minecraft.py` and the pinned server
JAR using the offline reader. Render using `art/render_driftbreak_cornice.py`
through Blender with the same twelve-field ZIP, private candidate ZIP,
official 1.21.1 client JAR for textures, and a fresh output directory.

## Visual refinement

The first revision looked like a sealed, uniformly dark recess from the
signed approach. The updated ruin exposes its east side and low work
bench, shortening the formerly even back wall into the rock and keeping
the existing masonry witness `(-1173,164,-2532)`. The original one-step
refuge/retreat remains clear at `(-1174,160,-2530)`; the open end has five
clear blocks at `(-1171,160,-2530)` and is three dry edges from the rest
stance. A thin calcite-and-snow tongue de-aligns three neighboring
off-path risers below the cornice without touching either trail.

The render's wider matched review decodes the neighboring old east
region and proves that a sampled 171-column strip across the shown gray
gap is genuinely absent in saved terrain, not an image cutoff. The two
north neighboring regions are also absent. The gray gap is deliberately
not filled; tying scenery into the old shelf would require an independent
site and risk introducing an unreviewed third approach. Total V1-to-V2
change: 25 formerly empty-world columns, all already added in V1.
