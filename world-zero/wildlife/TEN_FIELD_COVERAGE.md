# Ten-field ecology, professions and approach coverage

This is a pinned Anvil audit on `2ec22758…` (42 region files), not private
playtest or public world activation. It reconstructs native 1.21.1 stored
blocks and checks cardinal one-step rises with 3 clear voxels per standing
surface. All ten alternate field routes, nine dungeon approaches, nine
canonical resource stances, and the listed hunt observations connect. Costs
are shortest geometry edges, not timed walks, unlocks or boss clears.

| Realm | Lv1–3 hunt | Lv4–6 hunt | Lv7–10 hunt | Nearest embedded work stance | Level 3/6/10 approach edges |
| --- | --- | --- | --- | --- | --- |
| Articuno | Swinub L3 at 165 | Hoothoot L4 at 2224; Bergmite L6 at 2240 | none | Lumberjack at 169 | 1725 / 3322 / 4985 |
| Zapdos | Pidgey L2 at 204; Spearow L2 at 634 | none | Rattata L7 at 5786; Geodude L8 at 5853 | Herbalist at 628 | 2076 / 4100 / 6287 |
| Moltres | Numel L2 at 236 | none | **new OFF** Geodude L8 at 5219 | Miner at 308 | 2023 / 4040 / 6257 |

Before Slagveil, Moltres alone had neither a middle- nor a late-band
candidate. This leaves its middle band open and does not fill Zapdos's
middle or Articuno's late band. No natural generation or established
aggression is credited for any specimen. Stage I realm permission and
Stage II approval are separate receipt fields. Each of the nine canonical
starter resource nodes is OFF, Tier I with the appropriate realm-issued
tool; Stormfern and Copper check shared `owrh_rank=1..`, not independent
profession tracks. Frostpine instead has a realm profile level-1 gate.
The separate supervised Frostiron, River Pith/Cook, and fishing fixtures
are not credited as additional canonical nodes on this exact composition.
Tier-II production, Skinning/Fishing rewards and full profession parity
are not implied. The biggest measured early resource gap is Zapdos:
628 edges (3.72× the Articuno minimum), despite its 204-edge Leegrass hunt.
Named Copper detail and static ore-like geology are not automatically nodes.

## Slagveil Blackstone Talus

The exact lone late Moltres candidate is F001 Geodude L8 (approved Stage I
realm assignment and Stage II entry), on an outer blackstone/basalt
bench at `(-645,165,2193)`. This hard, dry mineral niche is away from
the abandoned prospect and from the paved route, not an invented ore
deposit. The 9 floor / 27 air bed fits between the native rock and
upper return, at least 7 horizontal blocks from reserved trail/old
terrain/structures/minerals. Observe from `(-645,161,2187)` and retreat
by 13 actual reversible steps to the signed high rim. No map voxel,
resource stock, drops, experience, AI, attacks or defaults change.

The standalone optional OFF pack retains the exact admission scope
and separate operator/actor opt-ins, requires level 7–10, and emits
only a one-shot level-8 uncatchable specimen request through the existing
private authority template. The compiler's parser-only surrogate is
not the Cobblemon pack. No runtime command or player proof was made.

```sh
python world-zero/wildlife/ten_field_coverage.py \
  --geometry "$TEN_FIELD_TERRAIN" --sealed "$SEALED_55CDE" \
  --catalog "$STAGE_II_CATALOG" --atlas "$TEN_FIELD_ATLAS"
python world-zero/wildlife/slagveil_private_habitat.py \
  --ten "$TEN_FIELD_TERRAIN" --eight "$EIGHT_FIELD_TERRAIN" \
  --overlay "$SLAGVEIL_GEOMETRY" --catalog "$STAGE_II_CATALOG" \
  --out Slagveil-Private-OFF.zip --private-proposal-only
```
