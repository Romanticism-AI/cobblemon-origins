# Moraine Shelf — lee woodland V4 (Articuno, OFF)

A continuous glacial lee behind the existing Stillwing–Moraine road
provides a materially distinct early exploration opportunity between
Frostpine Chingling and Moraine Intake. No new public map micro-label
is introduced. Windward rocky shoulders and snow-shadow hollows are
intentional unequal cross-sections; the new southern saddle extends
rather than encloses the existing narrow terrain. Twelve individually
profiled spruce in two uneven sheltered groups frame an open meadow,
in contrast with a bare repeated ring of snowy slopes.

The weathered human lookout is an actual enterable shelter: stone
foundation and west windwall, braced structural framing, steep
snow-loaded gable with a disrupted southeast corner, a sheltered old
instrument bench, worn stone/short timber treads and two low survey
stones. A grounded low masonry-and-timber weather-frame at the real
lee turn carries a small old copper vane. The structure is scenery
and its copper is not an extractable node. The original road,
sanctuary, prior F027 survey stand and all earlier resource terrain
remain untouched.

**Ecology:** an off-road base Starly (F027, provisional level 3) glade
has a 3×3 supported bed and three clear overhead blocks, with separate
supported observation tread, line of sight and two reciprocal dry
escape lanes. This is an agent-reviewed species candidate: no live
spawn, AI, battle, capture, item reward, XP, profession stock or
activation, and no claim of Pokédex balance. Do not deploy it in addition
to the earlier unaccepted F027 site.

## Exact current native baseline results

- 4,780 irregular new native columns; 80,955 added native blocks,
  720 original physical root contacts, and 4,666 reachable new
  surface columns. Twelve handcrafted spruce profiles add 1,465
  native tree voxels. A single isolated leaf tip was explicitly pruned
  and remaining terrain/architecture/tree voxels are face-rooted.
- This current canonical native map has a direct **1,972**-edge
  Chingling→Moraine dry shortest route, not the older Twelve Fields
  review distance of 1,756. The current original route stays exactly
  1,972. The new F027 bed is 677 edges from Chingling and 1,361 from
  Moraine, a 66-edge optional detour.
- All 76,750 earlier reachable stance addresses and distances are
  unchanged from **both** anchors. Both independently reachable,
  reciprocal retreat lanes (east 51, west 54) avoid the bed and other
  escape lane. The earlier three signed local approaches remain.
- The actual shelter has clear interior at 13 dry steps from the new
  observer (40 from the old survey stand). East and south openings are
  10 and 15 from the new observer, with three clear headroom blocks.
- The old copper vane is independently first-hit visible in the full
  native model from **both** signed road approaches and the old lee
  survey stand. The supported clear feet underneath the weather-frame
  are reached in 41, 28 and 17 dry edges from those respective stances.
  From the new habitat observer it is 26 edges. This is real reachable
  architecture, not a detached visual beacon.
- Independent full campaign graph preserves all **42** signed
  destinations' distances and all **41** other regional archive
  members byte-for-byte. The 31 changed packet members preserve
  5,512 original native voxels. Official Minecraft 1.21.1 offline codec:
  31 chunks / 89 sections / 86,467 dry blocks. Exact review and codec
  output reproduced byte-for-byte twice, including stricter native
  shelter and weather-frame access checks.

## Visual iteration, not approval

Actual stock-texture standing-eye matched reviews are recorded for
both old road approaches and the original lee survey eye. New
candidate-only eyes at the real glade and shelter entrance verify that
neither camera is an invented existing stance.

V1 was bare, like the rejected Ashford bowl, and was discarded. V2
made the woodland, terrain and focal shelter but had a flat roof
and a noisy blue-ice checker. V3 gave a real pitched roof and
localized ice (527 → 45 packed-ice blocks). Its road approach still
hid the subtle side turn behind the original rock face. V4 adds the
actual weather-frame and timber tread cue; the first vane draft's
side calcite hid the copper from the east, so that block was moved
below the vane.

**VISUAL HOLD:** the original road foreground remains a bare stone
slope and the lower trail is still not clearly visible directly from
the old low road. The weather-frame reads above the crest in both
surveyed angles, and the glade/shelter become legible from the old
upper lee shoulder. Some new surfaces remain too gray/terraced,
and the final native graphical client/player assessment is absent.
Do not represent this as final artistic approval. It is a separate
candidate against the exact canonical 42-region native baseline;
it is not intended to be stacked with broad later terrain variants.

## Offline reproduction (no installation)

```sh
python3 -B world-zero/continental/moraine_shelf_lee_woodland.py \
  ORIGINS-Continental-Geometry.zip Continental-Masks.json.gz catalog.json \
  Moraine-Shelf-Lee-Woodland-V4-DO-NOT-INSTALL.zip woodland-codec.zip
python3 -B world-zero/qa/verify_anvil_with_minecraft.py \
  woodland-codec.zip --server-jar server.jar
python3 -B world-zero/qa/verify_moraine_shelf_lee_woodland.py \
  ORIGINS-Continental-Geometry.zip Moraine-Shelf-Lee-Woodland-V4-DO-NOT-INSTALL.zip \
  Region-Preview-Verification.json
```

- Canonical baseline: `7d97418dc9b03260279063aeb79fc2275567670792404ec4151fa73f9cfeca95`
- Baseline route proof: `baf1f6b8a0d584341b535552f68382e378d2a4467dcb221b5fb5246e10fea40e`
- Continental mask: `6b1c4fc1ea08f957619ded766040073577c012febd0fca04af5c1bf21ea71658`
- Stage II catalog: `4c547803542a6755e661988d5627c7a778b4af85e32e0339c338b653432484b2`
- V4 native review: `2403d0bb4c15849ab2471623727f72f699e5fcdad5780448aae5dd8fcc73ebbf`
- V4 changed-packet codec: `6c3a6aa98e5e943ec60849007df09a26222fe41c9ec66f3c0bfb62feb3c55e7e`

No generated world binaries or duplicated backup files in Git.
[Exact evidence](../qa/evidence/Moraine-Shelf-Lee-Woodland-V4-Offline.json)
retains results and visual frame hashes.
