# Firedrain Saddle — optional early Moltres backcountry

An irregular shelf north of the first Ashford road occupies genuinely
empty existing Moltres reserve. It connects the original lower shoulders
at (-935,107,590) and (-980,108,569), not the nearby Ember Scrape habitat
or any Outwash corridor. Visitors can take the low dry ash wash below a
glassy broken lip, or climb the separate calcite rim for a view over the
saddle. The distinction follows the terrain and its elevation, not two
marked lanes on a flat expanse. Nothing in the composition issues or
activates a resource, creature, progression trigger, or payout.

The exact old road anchors are (-935,101,598) and (-980,98,585).
The native dry links from those anchors to the shoulders remain 12 and
18 steps. The new connector legs are 22 and seven steps; between the
forks the low and high alternatives are 79 and 145 steps respectively.
Entire signed anchor-to-anchor alternatives are 138 and 204 steps:
longer than the unchanged old 58-step main road. These routes cannot
replace the original quickest approach to Cinderline.

The source is the exact ten-field geometry. The sole region output is
r.-2.1.mca, with zero old occupied columns changed, 198 old chunk
packets byte-identical and no other region emitted. All six cardinal
contacts are confined to the two named shoulders. The bounded new
footprint has 2,861 top columns, of which 2,798 belong to the connected
dry surface. A preliminary version showed a floating basalt underside when
seen from the low passage; the final new ridge is rooted to solid depth
inside those same 2,861 columns. Python independently checks all signed feet, headroom, and
one-block grades in both travel directions; Mojang independently decodes
the region without launching a game server.

Two stock-textured Blender views are from the signed low ash bench and
upper rim. The exact eye rays hit separately proven blackstone and
calcite faces; the former favors the terracotta ash ribs, the latter the
welded pale rim and existing Ashford country. These are study renders
built from native faces, not a Minecraft client screenshot or gameplay.

From world-zero, use continental/firedrain_saddle.py with the ten-field
archive, exact continental mask and a fresh output directory. The
render script art/render_firedrain_saddle.py uses the same archive,
candidate ZIP, exact official client bytes and a separate output directory.

## Disposable native validation

The dedicated preflight starts from the exact reviewed-six vanilla save,
installs the exact reviewed ten-field terrain composition, and replaces
only its Firedrain member r.-2.1; the other 41 members match the ten-field
geometry exactly. Canonical level, package and access guards are
independent and unchanged. The shallow preliminary Firedrain candidate
and the earlier nine-field composition are refused before staging.

The native plan binds a real ordinary Moltres profile and discloses one
initial placement at the eastern old Ashford road witness. Native
Adventure controls must then walk 138 low edges and 204 distinct return
edges, including both old contacts. The standing-eye checks stop at
the exact blackstone and calcite witnesses. Each needs normal camera
movement, an actual server Rotation readback, first solid hit, and an
opposing eye ray that misses the target. Optional survey and progression
stay off, and the ordinary profile, inventory and XP must remain
unchanged. The common runner still disarms entry after logout and
requires clean save/shutdown. No EULA or game startup on dry mode.

```sh
ORIGINS_FIREDRAIN_DRY=1 TMPDIR="$DEDICATED_TEMP" \
  world-zero/qa/gameplay/test_firedrain_walk.sh "$SIX_DRY" "$TEN_GEOMETRY" \
    "$ROOTED_FIREDRAIN_ZIP" "$NEW_REPORT" --accept-eula-for-this-fixture
```

Only for a separately approved disposable game process may the dry
environment variable be removed.

The first native attempt stopped before the first stride: the loaded
old-road placement was locally grounded, but the single native server
ground probe missed the post-placement acknowledgement. V2 boundedly
rechecks exactly the same read-only server predicate; it does not retry
placement, change collision or grant movement.

V2 passed in disposable Vanilla Java 1.21.1 Adventure. After one disclosed
setup on the old Ashford road, the actor walked the 138-edge low leg
(15 jumps) and independent 204-edge rim return (28 jumps) with zero
forced corrections. Both old contacts were witnessed in both directions.
The real server's camera readback drove both first-hit/turn-away checks:
blackstone at (-954,106,558) and calcite at (-945,125,536).
Moltres Mage L1 profile, XP, inventory and the five in-session gates
were unchanged; temporary canonical entry was disarmed after logout.
The process saved all dimensions and exited with code 0; its copied
world was removed. This does not validate client presentation, account
authentication, Cobblemon, or any production installation.

[Sanitized V2 receipt](../qa/gameplay/Firedrain-Native-V2-Receipt.json)
binds the immutable raw V1 failure and V2 artifacts by SHA-256.
