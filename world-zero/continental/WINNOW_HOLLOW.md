# Winnow Hollow — optional Moraine Shelf detour

The narrow campaign road stays exactly as it was. North of two old
Moraine Shelf Seam shoulders, the new bay has an ice-scarred hollow below
an exposed moraine rim. The low leg bends past residual dry packed ice
and shaded spruce; the higher leg climbs the pale lifted bands and
looks back toward the woodline. The southern thaw cut breaks up the
footprint and prevents a straight shortcut between the old road toes.
No liquid flow, structure, profession node, hunt, reward or pack is added.

- Existing west/east toes: `(-1501,87,-609)` and `(-1453,87,-603)`.
- Existing campaign points: `(-1487,93,-587)` and `(-1464,93,-579)`.
  Their respective tie-ins are 36 and 35 dry edges. The old 31-edge
  campaign link and all its feet are unchanged.
- From toe to toe, the signed independent lower and upper routes are
  122 and 200 cardinal edges; including the original road tie-ins,
  193 and 271. Both directions are checked for loaded-dry floor,
  headroom and one-block grades offline, not by a game client.
- 3,620 new columns, 3,533 connected dry ground columns, and only three
  immediately adjacent new-to-old contact columns. All pairwise original
  distances between those old surface contacts are identical, including
  the small edge-to-edge paths beyond the signed campaign anchors.
- Only the exact ten-field base member `region/r.-3.-2.mca` is replaced.
  No old occupied column changes, and 53 older chunk packets are
  byte-identical. The candidate remains private and is not active.

The clear sky behind clipped terrain in the stock-texture review is not
finished surrounding geography. The two renders use documented eye
coordinates on signed treads, one at the low ice pocket and one on the
upper woodline. They use stock 1.21.1 textures on exact saved geometry,
not Minecraft client captures or validation of visual quality in play.

From `world-zero`, build with `continental/winnow_hollow.py TEN_GEOMETRY
CONTINENTAL_MASKS NEW_OUTPUT`. Validate offline with
`qa/verify_anvil_with_minecraft.py` and the pinned Mojang server JAR
(no server launch). Run `art/render_winnow_hollow.py` through Blender
with the ten-field ZIP, candidate ZIP, official client JAR and fresh
render output directory. There is intentionally no default installer.

## Disposable native walk preflight

The separate `--winnow-walk-only` scope pins the reviewed-six dry world,
exact ten-field geometry, and final Winnow ZIP. It checks all 42 native
region bytes, preserving 41 relative to the ten-field geometry. The
earlier color/geometry prototype and the wrong scenario or anchor
fixture are refused before EULA/boot. Native Vanilla does not load the
unrelated, canonical OFF Field Signs pack, as in other scoped walks.

The ordinary Articuno Hunter starts with one disclosed local setup on the
original Moraine Shelf road at `(-1486.5,93,-586.5)`, not a sanctuary-to-
hollow journey. The intended traversal is 193 low edges out and 271
different high edges back through both old ties without placements after
setup. Signed routes retain original terrain and ordinary jump clearance.
The optics use the actual camera Rotation read back from the server,
then the first hit from the standing eye to the centers of the same two
saved materials shown in the stock render. The signpost-style
read-only ground check is bounded and never resends placement. Native
completion additionally requires both deliberate look-away misses,
unchanged inventory and XP/profile/gates, no forced movement, and a
clean exit. These conditions are planned and dry-checked, not passed in
a native game yet.

```sh
ORIGINS_WINNOW_DRY=1 TMPDIR="$DEDICATED_TEMP" \
  world-zero/qa/gameplay/test_winnow_walk.sh "$SIX_DRY" "$TEN_GEOMETRY" \
    "$WINNOW_HOLLOW_ZIP" "$NEW_REPORT" --accept-eula-for-this-fixture
```

Only remove the dry flag for a separately approved disposable native
game process.
