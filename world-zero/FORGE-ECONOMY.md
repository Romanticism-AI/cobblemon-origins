# Mining → Blacksmith, levels 4–6 (dormant)

The compiler shares the Frostpine first-observed-hit, timed quality and lease code. It can place Minecraft interaction markers on the exposed face of verified veins without mining real blocks or awarding currency. A qualified realm player needs a tagged Tier II pickaxe, three accepted strikes and inventory space. Properly spaced strikes improve Q. Two matching ore units return one same-quality ingot near a verified forge. The provisional regeneration is 800 game ticks; claims expire after 100 without a valid hit. Absolute expiry and quality/state use saved scoreboard state; no offline-time progression beyond game ticks.

The default build includes no production mine or forge coordinates. `python3 world-zero/forge_economy.py build/ORIGINS-Forge-Dormant.zip` generates an inert bundle with no prospecting or smelting triggers. The placement contract for builders is `--layout` plus `--checked-voxels`, with a matching SHA-256: `origins-forge-layout/1`, `voxel_sha256` and `realms` containing `realm`, exact `level_band:[4,6]`, `forge_feet:[x,y,z]` and `seams:[{"ore":[x,y,z],"feet":[x,y,z]}]`. The independently audited artifact must contain `voxels:[[x,y,z,"minecraft:block_id"],...]` and `reachable_feet:[[x,y,z],...]`. The compiler checks direct horizontal stand-to-vein adjacency, expected rock, duplicate positions and reachable feet. The layout is not a substitute for first-person and live-server tests.

Realm integrations may only expose `origins_forge:qualify` after an approved progression gate. It issues one Tier II pick and no points; no field trigger can qualify a player. For an activated pack only, use `/trigger owzf_work set 1/2/3` near the same-realm forge to select Q. No player can self-qualify. The realm-specific ore and ingot names/regen values are provisional. Tool wear is tracked in the character ledger; no special weapons or equipment buffs are added. Two hits recorded before the same tick share the existing Vanilla Interaction ordering limitation.

## Private Articuno integration

`build_forge_candidate.py <late-articuno-voxel-json> <authored-anchor-json> <private-output-dir>` independently checks walkability from Stillwing and host ore IDs in the late geometry. It creates a digest-bound proof and active ZIP only when all checks pass. Installation follows the same dimension/ready/player/loaded restrictions as Frostpine. A private gameplay candidate requires the root's exact matching world ZIP, Moraine pack and level-3 training pack.

At Hangingwater Forge, `owzf_work 4` now issues one **Moraine Pick** (18 working uses) if the player finished the Moraine encounter and reached training level 3. Orders 1–3 smelt two exactly matching ore to one ingot; orders 5–7 spend one matching ingot to restore 8/10/12 pick uses, capped at 18. These are local candidate values, not a regionwide drop table, combat bonus or currency addition. Frostiron is CMD 423213 ore / 423214 ingot; tool CMD 423215. No cross-realm pick or progression integration is enabled in this Articuno slice.

The actual Hangingwater anchor set is `world-zero/articuno/hangingwater-forge-anchors.json`. It references three exposed real iron-ore voxels at Frostiron Cut and the real blast furnace next to the forge player stand. The independent builder checks clearance, stand-to-vein adjacency, exposed top/side faces and path from the exact Stillwing spawn before embedding placements. This data remains specific to Articuno, a private 4–6 candidate, and not a claim of live server gameplay.

### Recovery smelt (private Articuno only)

When a qualified miner has an issued Moraine Pick in the main hand with
0–2 working uses, order `/trigger owzf_work set 8` at Hangingwater Forge
converts two genuine Frostiron Ore of any grades into one Q1 Frostiron
Ingot, spending the lowest grades first. The player explicitly chooses the
downgrade rather than losing grade on ordinary orders 1–3. Order 5 remains
the actual paid repair. Insufficient ore or inventory capacity leaves both
pieces and wear unchanged. Training-tag stock, foreign ore and wrong item
models cannot pay. This does not create ore or help a player who has fewer
than two genuine ores and no usable ingot. The dormant default remains inert.
