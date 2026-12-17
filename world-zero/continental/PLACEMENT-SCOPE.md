# The authored continental spine

This is the physical outer-route skeleton, not an installable MMORPG release.
The three realm masks remain equal-scale, irregular and disjoint. All three
mandatory spine routes use exact dry blocks rather than interpolating a line
between destinations. Cliffs, lookouts and branches come from separate local
landforms. The adjoining open country, true cross-realm joins and most
architectural volumes are not part of these sparse placement jobs.

| Realm | Mandatory route |
|---|---|
| Articuno | Stillwing Sanctuary → Moraine Intake → Iceglass Relay → Whiteout Roost |
| Zapdos | Stormlee Sanctuary → Reedglass Sluice → Fulgar Runworks → Thunderhead Array |
| Moltres | Emberwell Sanctuary → Cinderline Quarry → Blackglass Hoist → Ashen Crown |

The names above identify **candidate anchors**. They are not a claim that the
separately built sanctuary or dungeon has been moved to its continental
anchor, that a boss occupies it, or that players can see it on a live server.

## Rebuild and measure

```sh
python world-zero/build_continent_stage.py --output-dir build/continent
python world-zero/build_macro_corridors.py --continent build/continent --output-dir build/macro
```

Add `--lab <existing full lab output> --java java` for the official 1.21.1
parser. It does not boot Minecraft. The resulting `Macro-Corridor-Manifest.json`
shows each job's checksum, column ownership, counts, bounds on loading, and
the exact one-way and return steps across the emitted stable-block set. It
rejects jobs that touch a column owned by another job, even when written at a
different height. The reported pace excludes sprinting, combat, quest delays
and changes to player speed. It is not a timing study with players.

## Gameplay evidence

- [Field-work orders](../STARTER-WORK-ORDERS.md) bind existing crafting and repair
  to three known laboratory routes. No free resources or default activation.
- [Cooperative starter chambers](../encounters/DUO_LAB.md) bind actual dry
  controls to same-group and same-realm proofs. The fixtures do not replace
  an actual battle, victory, or authenticated multiplayer test.
- [Wildlife native outcome handoff](../wildlife/NATIVE_OUTCOME.md) and the
  [dungeon contract](../encounters/README.md) keep native evidence, egg return
  and faction effects separate. The live hookup is not installed.
- [Milestone art](../regional/MILESTONE_ART.md) and [capstone waymarks](../regional/CAPSTONE_ART.md)
  have local or explicitly verified laboratory offsets only.

Do not install these packs in a user world or treat generated job archives as
a playable release. The [acceptance gates](../ALPHA_GATES.md) state which
tests still need authenticated game clients.

## Connected terrain edition

The second builder lays out three actual, differently built sanctuary courts
(and dry 5×5 candidate arrival pads) and joins them to Threshold Archive on
foot. Whiteout Roost has a lee gate and a dry return from its arrival hall.
It is still not the final boss chamber. No kingdom is enabled by these effects.

```sh
python world-zero/continental/threshold_archive.py --mask build/continent/Continental-Masks.json.gz --out build/neutral
python world-zero/build_canonical_landmarks.py --continent build/continent --macro build/macro --neutral build/neutral --out build/landmarks
mkdir -p build/regions
python world-zero/build_region_preview.py --continent build/continent --macro build/macro --neutral build/neutral --landmarks build/landmarks --output build/regions/ORIGINS-Continental-Geometry.zip --java java
```

The archive contains native Minecraft region data, with the archive-to-court
distances measured directly on the emitted blocks. There is no level.dat or
player data, nothing was overlaid on a previous save, and no runtime systems
were enabled. The export fills the route and authored sights, not every block
inside the planned territory.

For a new single-player visual inspection save, wrap the already verified
region archive with `build_exploration_save.py`. Java 1.21.1 creative starts
in Stillwing, uses vanilla data only, and contains no player identity or
server/gameplay permissions. It was read by the pinned vanilla metadata
codec, not opened in the graphical client. Extract as a new save; do not
replace a world. The versioned CI artifact contains the exact ZIP and receipt.

The optional authored starter-zone build adds Frostpine Hollow (Articuno),
Rushwater Flats (Zapdos) and Ember Scrape (Moltres), with separate relief and
verified approaches/retreats. Their habitat candidates are not spawned mobs,
and the Rushwater water preview remains outside the dry save. Whiteout's
Crosswind Survey is a separate inactive two-player experiment. Neither a
claim nor an item reward is awarded by geometry files.
