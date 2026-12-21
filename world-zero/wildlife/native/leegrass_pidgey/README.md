# F004 Leegrass Moss Seam — exact missing-terrain hold

The historical proposal was a native level-2 standard Pidgey bed
(755,72,405), dry observation (761,71,405), and 13-edge retreat through
an explicitly authored additive Leegrass bank. Its separate archive
1223536f and local MCA 6f06b0b8 were never equivalent to current Raincrown/
composed terrain.

Direct native Anvil allocation and dry graph audit of composed 860dad88
and separately reviewed Stormlee V5 c53ef707 finds both historical bed
and stand in missing chunk (47,25); retreat also enters missing (48,25).
Neither can be observed, spawned on, or used as a retreat. The strict
native dry graph has the same 11,158 stances in both maps. The closest
reachable existing stance to the old bed is (743,72,404), 185 steps
from Stormlee, still 12.042 horizontal blocks short. The closest
reach to the old stand is 18.028 blocks short. No current native
provider or behavior can honestly be authored against the old bed.

For actual reauthored terrain, two surveyed rooted clay-edge endpoints
are north (743,71,402), 183 steps from home, and south (741,72,408),
187 steps. These are connection candidates, not encounter placements.
An irregular low meadow can extend off this existing dry bank without
covering either road or resource route. Require a clearly separated dry
bed with three-high air and native eye ray from a public approach;
two reciprocal exits independent after the observing stance; actual
road, sanctuary, resource and prior waypoint distances preserved.
Do not copy the old missing chunks wholesale into a successor.

**Distinct future player-facing behavior, still unimplemented until an
exact bed is available:** a calm grounded Pidgey should be unthreatening
when a player approaches at walking speed. A sustained abrupt/sprinting
approach within the independently approved grass fringe may produce one
private stock Pidgey alert cry. If the native wild bird already chooses
to move, leave its movement alone; if a future reviewed controller
requests a voluntary retreat, limit it to one actually WALKABLE ground
route off the road and stop only its own path when scope is lost. Never
teleport, force flight, inflict damage or replace another native target.
A quiet player who retreats is not punished. No spawn, capture, drop
or authority is created by this proposal.

Run the read-only audit on either exact archive. It verifies the local
region SHA and both missing allocations, then derives the nearest
reachable stance and prospective connection endpoints from actual
support/headroom. A successor with the required allocated chunks needs
a new positive geometry and native behavior proof, not a relaxed pin.

## New direct additive V3 successors (both OFF)

The old maps remain refused. The new terrain is not a copied sibling:
`continental/leegrass_final_meadow.py` adds 929 rooted irregular columns
and 5,805 blocks to the exact full V3 f410 parent or the exact planted
V3 9156a68b parent. Both have the identical input r.1.0 bytes, identical
new region 1ceb4123, and identical changed-packet codec fixture 84d9ee05. The original rejected
81d47441 / 096659d4 writer incorrectly stripped block namespaces; the
corrected writer keeps full native names and verifies all 1,435 retained
raw state entries including Properties, not merely normalized materials.
Separate full archives are 255d9f79 (unplanted) and a15f9af3 (planted).
Both preserve all 11,158 original local stances and distance labels; the
native codec decoded 10 chunks / 12 sections / 7,240 blocks. Only one
region changes; the other 54 are byte-identical. The signed all-realm
route proof checks all 42 exact distances independently.

New dry bed (755,72,405), observer (749,72,403), eight-edge approach,
two independent reciprocal exits, 7 north and 13 south edges, and two
ground refuge edges east of bed. Observer is 190 edges from Stormlee.
Exact geometry is necessary but not sufficient: the Pidgey host still
requires independent approval for either full archive, exact retained
unowned identity, authenticated private observing player, native
loaded geometry and shared hunt control. No managed population provider
has been registered for F004.

`PidgeyAlertWindow` and `LeegrassNativePidgeyAlert` replace the previous
unimplemented behavior only on these new candidates. Four consecutive
sprinting inward samples and cumulative .50 displacement produce a
single private stock Pidgey cry; continued actual inward movement of
at least .45 over at least three further ticks, within a 20-tick
window and entering the exact near fringe, permits one native
WALKABLE two-edge ground retreat. Calm walking, a stop/retreat,
movement anomalies, lost sight, a stale session, another nearby
player, or competing native target/path fail closed. The controller
owns only its exact native path and shared slot; uncertain teardown
does not release the slot. It never forces flight or teleport, causes
damage, applies status, spawns, catches, or grants loot. Strict JDK21
typed compilation and 218 behavior/guard plus 80 shared cases pass.

Visual HOLD: matched stock-textured standing-eye north and new observer
views verify a real meadow now exists where terrain was missing, but
the green foreground is still too empty, tree silhouettes too sparse
and blocky, and exposed grey perimeter is visible. These are Blender
stock-texture mesh previews, not native Minecraft client screenshots.
Require future detailed low vegetation and canopy/terrain refinement
without compromising safe stance/rays before graphical approval.

## Exact combined successor, separately closed

The combined 02c5871b physical map also includes the independently
authored Split Weir Moltres region. The F004 region is byte-identical
to corrected a15f9af3 including all new persistent leaves and 1,435
old raw names plus Properties. Exactly 54 of 55 regions remain
byte-identical to a15f9af3; only the other realm's r.-2.1 changed.
`verify_leegrass_combined_scope.py` independently derives the same
F004 bed, observation, approach, exits and true native rays again.

`MapScope.COMBINED` requires its own `armCombined` and host
`approvedCombinedMap` (default false). It never borrows BASE or
PHYSICAL host approval, nor does it make a managed population writer.
All three exact-map scopes refuse each other's archive bytes.
229 strict directional/native guard and 80 shared assertions passed
on exact compiled Cobblemon/Minecraft intermediary ABI. No approved
host, no real client, and no mounted native behavior.

## Separate visual detail successor, not a map scope

The exact combined 02c5871b candidate has a strictly additive detail
successor b6cf3a43, r.1.0 873ff31a, with 61 low grasses, 48 ferns and
39 persistent spruce canopy leaves. All 7,138 touched original raw
native block-state dictionaries remain unchanged, all 12,048 local
distance labels and the actual F004 approach/bed/ray/retreat stay exact,
and all 42 campaign distances pass. Native official reader checks
8 changed chunks, 10 sections and 7,286 blocks; repeated archive
and codec bytes match. No new Pidgey authority or admission pin
exists for this separately reviewed map. The matched standing-eye
preview improves vegetation clustering, but still shows a flat
bare guided foreground and a distant unbuilt grey perimeter.
Visual status remains HOLD. Do not silently promote or activate.
