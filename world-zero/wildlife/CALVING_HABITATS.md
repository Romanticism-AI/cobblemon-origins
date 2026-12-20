# Calving Basin habitat trials

Two off-trail sites use the exact existing Calving Basin V3 terrain. The
spots use the L4–6 Hangingwater campaign band without moving a gate,
dungeon, route, or prior habitat. Neither proposal consumes a resource or
adds a boss.

| Site | Root and level | Observable footing |
|---|---|---|
| Snowcap Terrace | Snom F023 L5 (Mage remains a Stage II proposal) | Elevated snow bench above calcite, 83 snow columns nearby; view from (-1842, 144, -1880). |
| Split-Ice Wash | Bergmite F008 L6 (Guardian classification approved) | Hard-packed ice bank, 60 ice columns nearby; view from (-1864, 116, -1828). |

Each exact stance has a clear eye-ray and a nine-edge, reversible dry
retreat behind rock or snow cover. The retreat itself requires no ice
footing. The sites use separate branches and do not overlap the signed
trails except at their own retreat endpoints. Relative to the old
Hangingwater Shelf, Split-Ice Wash is 386 dry edges and Snowcap Terrace is
400. Neither is offered as a shortcut to Iceglass Relay.

The optional Split-Ice Wash provider extends the existing OFF-only,
disposable one-shot pipeline. It requires the runtime and local operator
gates, an issued grounded living Articuno adventure player L6–10, unchanged
bed and retreat support/headroom, clear sight ray and retained cover. A
nearby player or another Pokémon still blocks the attempt without spending
it. A permitted request attempts one literal level-6 uncatchable base
Bergmite. It does not alter aggression, pay drops/XP, count an objective,
or provide an ongoing natural population. There is no Snom provider: the
pinned catalogue accepts its Articuno root, but the class/encounter is not
promoted here. Neither site is installed in a save.

```sh
python3 -B world-zero/wildlife/calving_habitats.py EXACT_COMBINED_REVIEW.zip \
    EXACT_CALVING_V3.zip EXACT_STAGE_II.json EXACT_COBBLEMON.jar NEW_OUTPUT \
    --private-proposal-only
python3 -B world-zero/wildlife/test_calving_habitats.py EXACT_COMBINED_REVIEW.zip \
    EXACT_CALVING_V3.zip EXACT_STAGE_II.json EXACT_COBBLEMON.jar
```

The exported parser-only pack removes all hooks and its provider. It can
be audited beside exact Vanilla core without executing a spawn. No server
startup, player, Cobblemon behavior or reward delivery is certified.
