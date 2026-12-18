# Cistern Outwash: two Moltres starter habitat options (OFF)

The existing Cistern Outwash adds two different outdoor habitats rather
than flattening Emberwell or putting monsters on the mining approach:
a fine dry clay apron left by the old Split Weir, and the rough basalt
bench above the exposed return. Both locations are already present in
the exact ten-field Anvil. No building, floor, generated water,
mineable ore, provider, maintenance quest, or sanctuary state changes.

| Progression | Site | Distance from Emberwell | Observation and retreat |
| --- | --- | --- | --- |
| L1 | **Split Weir Silt Verge**, Rattata F006 | 111 dry edges | All clay; exact bed (-851,85,734), stand (-846,89,734). A 7.228-block eye line down to the dry verge and a 5-step retreat to the lower trail. |
| L2 | **Ember Scrape**, existing Numel F078 | 236 dry edges | Existing ash/shale habitat, separate route and permissions unchanged. |
| L3 | **Outwash Basalt Shoulder**, Rhyhorn F081 | 198 dry edges | All basalt; exact bed (-809,108,775), stand (-807,105,782). A 7.495-block eye line up to the dark bench and four dry steps to the upper return. |

This is an optional level loop, not three mandatory roads in order.
The L3 shoulder is physically closer than Ember Scrape and requires a
genuine issued level-3 Moltres entry profile rather than a shortcut to
higher-level stock. Profiles level 1–3 can request the silt specimen.
Rattata is the small scavenger on the dry sediment fringe (Stage II
user-approved). The grounded Rock/Ground Rhyhorn belongs to the rough,
higher bench (Stage I Moltres-compatible; remains Stage II
agent-reviewed, not user-approved for balance). No attack, fear,
warning, natural distribution, species weights, catch or rewards are
assigned. Two independent private one-shot attempts at most, one per
bed; do not promote either by virtue of compilation.

Each has 9 identical floor blocks / 27 clear blocks above the bed
and an independent stand. Exact rational voxel traversal validates the
signed eye line. The dry branch is cardinal, reciprocal and off the
existing authored path until withdrawal. Both beds have six blocks of
horizontal protection from old terrain/trails/masonry; the nearest
maintenance sightline or station is 22/17 blocks away. Canonical
Copper work faces have 115/157 blocks of buffer. Scoria Foothills'
approach remains 302 edges from Emberwell, with unchanged Dry Fan,
Basalt Shoulder and Calcite Rib stances at 308/342/346. The core pack
uses the exact names, entry and operator/participant guards, native
footprint checks, player and Pokémon occupancy exclusion and persistent
attempt burn. It adds no XP, mining, items, state unlocks, or alternate
Copper source. Ecology and visual quality are not inferred from syntax.

Compile with:
```sh
TMPDIR="$NAMED_WORKSPACE_TMP" python world-zero/wildlife/outwash_starter_habitats.py \
  --ten "$TEN_FIELD_TERRAIN" --outwash "$CISTERN_OUTWASH_OVERLAY" \
  --sealed "$SEALED_55CDE" --survey "$OUTWASH_MAINTENANCE_EVIDENCE" \
  --catalog "$STAGE_II_CATALOG" --mod "$COBBLEMON_FABRIC_1_8_4_JAR" \
  --output NEW_PRIVATE_DIRECTORY --private-proposal-only
```

The simulator-only DO-NOT-INSTALL files substitute vanilla syntax and
have no function hooks. Exact source, native-palette Anvil geometry,
species/hitbox registry, route and stock compiler regressions are
covered offline. The two macros, ordinary routes, species responses,
population schedules and multiplayer entitlement have not been played.
