# Field Atlas · private six-region review
Unzip the complete export to one folder and open `index.html` in a browser.
No internet, server, or Minecraft client is needed. The field survey uses
north-up Minecraft X/Z, one pixel per exported top block, exact per-column
Y/material inspection, and transparent pixels wherever the export has no
surface. The NW relief colors are an original atlas palette, not textures.
Cave roofs may conceal underground floors. Map bounds are not a published
play area. All location markers come from the exact signed English waypoints.
The optional peer Frostpine inset is a separate Anvil render with its own
walked trail evidence, not an overlay that labels unverified routes.

```sh
python3 world-zero/atlas/reviewed_six.py --geometry EXACT_SIX_GEOMETRY_ZIP \
  --rehearsal EXACT_SIX_REHEARSAL_ZIP --frostpine-inset EXACT_PEER_FROSTPINE_PNG \
  --output NEW_FIELD_ATLAS.zip
```

The inset may be omitted. In `file://`, a data URL for the exact probe raster
keeps coordinate readback independent of browser local-file canvas policies.
Controls: pointer drag, wheel or +/−, Fit, focused arrow keys / Home, realm
filter and place search. The viewport also supports touch drag and its zoom
buttons. No application deployment, runtime, or in-game visual claim.

## Three expansions edition
The optional expansion mode substitutes only the independently pinned
Rimefold Basin, Splitreed Backwater and Kilnward Fumarole Basin regions into
the atlas raster. Select an English marker to see both authored trail traces.
The atlas totals 683,332 saved columns, including 29,337 new ones. Measured
reserved-realm columns are 204,744 Articuno, 220,136 Zapdos and 240,506 Moltres;
17,946 more are outside the realm reservations. The largest authored footprint
is 1.175 times the smallest. Each is only a small fraction of its modeled
reservation, not a measure of reachable or completed playable area.

Add `--expansion RIMEFOLD_ZIP SPLITREED_ZIP KILNWARD_ZIP` and
`--realm-mask EXACT_CONTINENTAL_MASK.json.gz` to the base command. The exact
dry candidate packs replace no runtime data. Coastline/space absent from the
saved export stays unfilled. No visual client, ecology or production
release is implied by the interactive terrain edition.

Extract the resulting ZIP to a fresh folder. With the Chromium binary
available, run
`node world-zero/atlas/test_expansion_browser.mjs EXTRACTED_ATLAS [PREVIEW.png]`.
Set `ORIGINS_CHROMIUM` to the exact local executable if it is not on PATH.
The probe loads the index via `file://` with HTTP(S) blocked, checks all three
new markers and the mobile realm filter, and verifies exact footprint totals.

### Optional resource survey layer

Choose **Resource sites** in the category selector, or enable **Review resource
sites** to see their hexagons with other map landmarks. Category shapes and
realm colors are independent; search accepts place, resource, site, and
profession names. At wide scales, nearby nodes of the same resource are grouped
into one counted hexagon; click it to zoom or choose an exact site from the list.

The map exposes only the three declarations shipped in the exact review archive:
Frostpine Timber (Lumberjack, Frostpine Woodland), Stormfern Fiber (Herbalist,
Rushwater Flats), and Blackglass Copper (Miner, Scoria Foothills). For each of
the nine sites, the export reads the corresponding compiled OFF pack evidence,
checks the executable node names and OFF initialization, and confirms the named
work floor, feet/head clearance and exact physical host/support in the actual
six-region Anvil data. The expansion atlas rechecks them against its final
geometry too. Copper/fern placement remains dormant; markers are not depletion
signals, a statement of server availability, or provider activation.

Open a fresh export locally and test desktop and touch at 390 × 844, with
network blocked:

```sh
node world-zero/atlas/test_resource_browser.mjs EXTRACTED_ATLAS_DIRECTORY
```

Set `ORIGINS_CHROMIUM` to the Chromium executable if it is not on PATH.

### Slatewake supplement

Pass `--slatewake EXACT_SLATEWAKE_REGION_ZIP` along with the three inputs.
The optional fourth marker adds the two Slatewake Basin trails and the
location of Driftglass Watch. The input must be the exact successor to the
original Rimefold region, retaining its authored terrain. The output totals
732,741 native top columns; Articuno 254,153, Zapdos 220,136, Moltres 240,506,
neutral/unreserved 17,946. These are authored columns, not a percentage of
alpha completion. Run the browser test with screenshot destination followed
by `--with-slatewake` to verify all four terrain markers on this edition. The
nine exact and default-OFF resource markers still pass the same local checks.

### Gustbreak supplement

Pass `--gustbreak EXACT_GUSTBREAK_MOOR_ZIP` along with Slatewake and the
three exact original inputs to add Gustbreak Moor and its two trails. Its
native moss and short spruce are decoded only for its one pinned region. The
map shows a dry cleft, not a wet biome, and the marker does not imply a hunt,
resource or opened server. The exported 768,381 authored top columns
break down as 254,153 Articuno, 255,776 Zapdos, 240,506 Moltres and 17,946
neutral/unreserved. The largest saved realm footprint is 1.0635 times the
smallest by authored columns, not by navigable area. The browser smoke with
`--with-gustbreak` verifies the five candidate marker selections, and the
separate real touch/canvas check still validates the nine resource markers.

### Cistern Outwash supplement

In the Gustbreak edition, pass `--outwash EXACT_CISTERN_OUTWASH_ZIP` to add
the two actual dry trail traces around Split Weir. This edition measures
783,437 saved top columns: 254,153 Articuno, 255,776 Zapdos, 255,562
Moltres and 17,946 neutral/unreserved. The realm footprints differ by less
than 1% between largest and smallest by this saved-column count, not by
content coverage, walkability, remaining planned terrain or playable scale.
The browser probe uses `--with-outwash` and the nine resource stands still
resolve from the original private pack evidence without live access claims.

### Leegrass Common supplement

Pass `--leegrass EXACT_LEEGRASS_COMMON_ZIP` to add the short Stormlee branch
with lower and upper trails near Lee Loom. The loader requires the original
Stormlee region and refuses a replacement for Rushwater. The build yields
790,087 saved columns, including 6,650 in Leegrass. Neither a registered
Wild hunt nor actual client imagery is shown; the two trails derive from
the exact terrain. Test the two controls with `--with-leegrass` in the
offline Chromium probe; the resource-site test remains separate.

### Kettlecut Reach supplement

Pass `--kettlecut EXACT_KETTLECUT_REACH_ZIP` after the Leegrass inputs.
The new Articuno marker shows two alternate dry lines between older
Hangingwater Shelves shoulders, including their existing road connectors.
The Runoff Gauge location is a terrain observation, not an active quest.
The export measures 801,982 saved top columns: 266,048 Articuno, 262,426
Zapdos, 255,562 Moltres, and 17,946 neutral/unreserved. This is not visited
or complete playable area. The real offline Chromium edition passed
`--with-kettlecut` and the independent nine resource-site checks.

### Slagveil Ravine supplement and route framing

Pass `--slagveil EXACT_ORIGINAL_SLAGVEIL_ZIP` after Kettlecut.
The optional late-Moltres marker distinguishes the sheltered abandoned
prospect and exposed obsidian rim; existing Blackglass–Ashen Crown access
stays intact. Selecting a candidate fits both signed tracks into the
viewport and shows their actual step counts by solid and dashed style,
rather than cropping around the marker on a phone. Neither line asserts
an open quest, unlocked profession or real client movement.

The exact nine-field export measures 817,221 saved top columns:
266,048 Articuno, 262,426 Zapdos, 270,801 Moltres, and 17,946
neutral. The coverage counts are not a percentage of playable completion.
Chromium exercises all nine selections, local canvas and resource sites,
and complete trail framing on desktop and the Slagveil mobile view.

### Rainwake Scarp supplement

Pass `--rainwake EXACT_RAINWAKE_SCARP_ZIP` after Slagveil. The late
Zapdos detour fits both sheltered moss and exposed basalt tracks in the
same viewport, and keeps the original Leegrass, Splitreed and Gustbreak
geometry hashes. The ten-field export measures 828,925 saved columns:
266,048 Articuno, 274,130 Zapdos, 270,801 Moltres, and 17,946 neutral.
The full geometry was decoded using Mojang 1.21.1 (5,069 native chunks).
Offline Chromium tested all ten selectors, the Rainwake phone framing
and the separate nine resource sites. These are terrain and browser
checks, not a native player walking Rainwake or a completed alpha.

### Signed hunt survey (OFF by default)

With the exact ten-field edition installed **in the atlas builder**, add
`--zapdos-hunt-ledger ZAPDOS_LEDGER_ZIP` and/or
`--moltres-hunt-coverage OUTWASH_COVERAGE_JSON` and
`--articuno-hunt-coverage FROSTPINE_COVERAGE_JSON`. This is an offline
presentation change only. A separate signed hunt filter and hollow
triangles distinguish these private surveys from the older hunt waypoints.
The marker describes the target specimen level, intended character level,
geometry steps from the sanctuary, and the signed dry withdrawal beside it.
Names, regions, feet/headroom, bed blocks and clear eye voxels are checked
against the exported saved terrain. The local retreat line does not depict
a fully traced journey from a sanctuary or a live Pokémon spawn. A real
player, natural encounter, battle, reward and unlocked dungeon are not
claimed. The third argument to the resource browser smoke is the exact
expected count of private signed hunt sites (after the optional screenshot
path); it tests touch selection, realm/species filters, deliberate hidden
layer and disclosure text.

### Firedrain and middle campaign

Add the exact rooted **Firedrain Saddle** successor with the optional
firedrain input. It retains every original Outwash and Ashford block.
The 11-field geometry contains 831,786 top columns; 266,048 Articuno,
274,130 Zapdos, 273,662 Moltres, and 17,946 neutral. Those are authored
columns, not the whole planned extents. The two local markers draw 108
and 174 connected steps, starting at the old contact points. The full
138/204 counts additionally include 30 signed old upstream road steps
not plotted in the local detour trace. The named candidate was tested
in offline desktop and mobile Chromium, not accepted as a native walk.

The optional three realm middle-hunt coverage inputs add four signed
geometry-only positions (one in Articuno, two in Zapdos, one in Moltres).
The separate Hunt progression control distinguishes their middle band
from the six starter locations. Its texts show exact stage brackets and
dry retreats. Snom is a read-only potential survey with no specimen
provider. No added habitat has an enabled encounter or verified live
fight. The network-blocked browser tests cover the precise 11 map
markers, all 10 hunts, actual touch tests and the original resource layer.

### Winnow Hollow and illustrated opt-in atlas

Pass the exact Winnow Hollow overlay after Firedrain. The wind-carved
recess extends the original Moraine road locally while preserving the
three contact distances and original shortcut. The atlas now shows
12 distinct terrain candidates and 835,406 saved columns; 269,668
Articuno, 274,130 Zapdos, 273,662 Moltres and 17,946 neutral.
The two local route traces are 122/200 edges; with both old connectors
the full low/high alternatives are 193/271. That is authored saved
geometry, not a native client walk or completed realm.

The exact 23-wayfinding ZIP may also be supplied with the reviewed icon
input. The atlas embeds its signed 16px drawings where appropriate,
and switches them off with a local checkbox without removing markers.
The separate hollow hunt marker and clustered resource count stay
readable. Downloads or CDN targets are not needed. Offline browser
tests exercise route framing and the illustrated marker controls.

### Full survey level bands

The exact twelve-field edition accepts the separate late signed placement
proofs for each realm. A third band in the filter shows Whiteout Calcite Lee
(Snorunt L8), Thunderhead Scree Perch (Rookidee L9) and Kilnward Rim Lee
(Houndour L7). All remain inactive and are separate from the sovereign
guardian seats. The illustrated atlas now contains 13 scoped hunt stands:
4 Articuno, 5 Zapdos, 4 Moltres. These are survey sites, not registered
spawn density. Offline Chromium desktop/mobile verified all twelve
alternate-terrain selections, three independent hunt filters and the
original nine work stances.

The exact shortest dry graph confirms all nine dungeon approaches and
all 13 signed observation sites. Whiteout's shortest home route is
4,985 edges; Thunderhead's 6,287; Ashen Crown's 6,257. Comparable terrain
column counts do not imply comparable progression time. A purposeful
Articuno route objective is preferable to stretching empty trail.
No path audit grants eligibility, starts a dungeon, tests combat or
declares a full Alpha. The sanitized campaign-cost JSON records the
home-to-entrance and previous-milestone distances independently.
