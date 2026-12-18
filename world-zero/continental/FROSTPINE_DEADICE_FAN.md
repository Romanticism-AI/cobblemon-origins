# Frostpine Woodland · Dead-ice Fan

The current signed Outwash Shelf runs toward a narrow southern edge. In the
hosted save, the attached woodland stops at Z=-323; it does not reach
Hangingwater Cirque, which is more than one kilometre away. Rather than invent
a shortcut to that cirque, this privately extends the existing shelf into a
distinct downstream ecotone. The region's original Frostpine Hollow hunt and
its authority remain untouched. No wilderness node or Pokémon was added.

Two same-height slipways at the old edge (-1292,96,-323 and -1271,98,-323)
surround a bend in the dry cobble wash. Hand-selected cross-sections taper
outward onto a broader depositional fan, then fold back into its narrowing
outlet. The taller western moraine carries mature spruce; the sheltered
opposite toe carries a mixed cohort and the lower disturbed islands mostly
young trees. The creek gravel is dry by design; no invisible barriers, active
fluid or stand-in buildings. The higher option leads to a glacier-dropped
calcite fragment with an exact 5.86-block first-eye line. The lower trail runs
through the wash and climbs back to the same dry stance along the fan's inner
edge. Both are optional, with independent returns to the existing shelf.

Native data has 41 individual crowns, including 4,673 actual non-waterlogged,
persistent spruce leaf states. No datapack or automatic terrain placer is
required. The normal dry authoring reader and writer retain their defaults;
only an explicit opt-in recognizes these vanilla foliage states and their
separate no-leaves heightmap. Original chunk packets with no changes remain
literal byte copies. The old chunks touched by the overlay had to match the
original canonical writer bytes before adding any states.

- 11,610 new authorship columns, 55,840 new solid blocks, 59 new chunks and 3
  additive boundary chunks. 128 original packets and 17,845 existing reachable
  woodland stances validated against the hosted NBT. Zero original voxels
  removed or replaced.
- Articuno moves from 181,993 to 193,603 authored columns if approved, an
  increase of about 6.38%. New footprint is 0.01161 km² at one metre per block
  and is **not** reserve area. Zapdos (210,500) and Moltres (231,700) still
  have larger authored footprints. No claim of realm parity or map completion.
- Sightline, original floors and 94/145-step optional contours checked from
  the actual voxel states offline. The SVG is a drawn voxel plan, not a
  graphical Minecraft capture. Vertical relief, shading and player
  discoverability still warrant real on-foot review.

```sh
python -B world-zero/continental/frostpine_deadice_fan.py HOSTED_ZIP \
  Continental-Masks.json.gz Frostpine-Woodland-Proof.json NEW_OUTPUT
python -B world-zero/continental/test_frostpine_deadice_fan.py HOSTED_ZIP \
  Continental-Masks.json.gz Frostpine-Woodland-Proof.json NEW_OUTPUT
# For authorized standalone native audit only; reads the complete changed
# Anvil region through the official registry without booting a game server.
python world-zero/qa/verify_anvil_with_minecraft.py \
  NEW_OUTPUT/Frostpine-Deadice-Fan-Anvil-Audit-Input.zip --server-jar MOJANG_SERVER_JAR
```

These archives are not a standalone game world and are not installed by the
default compiler or any existing rehearsal. The separately measured legacy
Frostpine grove remains untouched; the new native crowns belong only to this
candidate.

## Optional native walk QA

On the exact previously reviewed hosted rehearsal (`865e134a…`), the
focused wrapper stages one candidate region in a fresh loopback fixture.
It refuses other base/candidate pairs; it does not enable a datapack,
touch the canonical map, or deploy a server.

```sh
world-zero/qa/gameplay/test_frostpine_deadice_fan.sh \
  HOSTED_ZIP NEW_OUTPUT/Frostpine-Deadice-Fan-Private.zip REPORT_JSON \
  PINNED_MOJANG_1_21_1_JAR --accept-eula-for-this-fixture
```

The expected path starts with one declared setup placement on the old
west contact. The normal Adventure-mode player then walks to the calcite
outlook and returns along the independent low route to the old east
contact. The focused check requires real movement (including one-block
rises), the exact loaded footing, a positive and look-away client voxel
ray, the same persistent dry spruce leaf after native ticking and a
clean shutdown. This does not claim a graphical client review, world-wide
routing, hunting, or authenticated Cobblemon behavior.

## Relative footprint

The exact optional region adds 11,610 authored horizontal columns, all
inside Articuno. On the exact hosted baseline this would bring Articuno
from 181,993 to 193,603 authored columns, versus 210,500 in Zapdos and
231,700 in Moltres. The largest/smallest ratio moves from 1.27313 to
1.19678. This measures the authored footprint; it does not confuse an
occupied cliff column with a route, assess construction quality, count
reserved but unwritten ground, or merge the candidate into the default save.

```sh
python3 world-zero/continental/audit_frostpine_footprint.py \
  --base EXACT_HOSTED_865E_ZIP --candidate EXACT_LOCAL_FAN_ZIP \
  --mask EXACT_REALM_RESERVE_MASK --output NEW_REPORT_JSON
```
