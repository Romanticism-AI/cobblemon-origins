# Lower Meltwater Pocket F005 placement readiness (OFF)

The real design registry approves **F005 Psyduck (Water)** in Articuno.
The pinned Cobblemon 1.8.4 data has a default-form hitbox of 0.8×1.0
blocks with scaling enabled. Its native types have a typed
`PokemonProperties.createEntity(World) -> PokemonEntity` and the pinned
vanilla `ServerWorld.spawnEntity(Entity) -> boolean`. The pinned Cobblemon
spawn command observes that boolean. This is verified offline bytecode
evidence, not an invocation and not a promise of successful placement.

This candidate has **only a read-only preflight**. When OFF or lacking the
future trusted host's exact authenticated owner-reel attestation, it does
nothing. A confirmed native live bite on that same current bobber is
mandatory; a manual reel, unknown field or expired timeout never prepares
anything. It compares the exact registered F005 species/standard form
and its live native dimensions, then checks the fixed test-water
footprint derived from the reviewed five-cell Lower pocket:

- All five loaded still-water sources with the exact stone support,
  nine neighboring tuff rim cells, and two air layers above the water.
- The center of one original source cell, `(-1286.5,104,-440.5)`,
  has a conservative admissible empty envelope of width 0.90 and height
  1.40. This is a **placement candidate**, not a reviewed spawn or new
  habitat setting. A future created entity's exact scaled bounding box
  still needs a native collision and placement readback.
- No other loaded entity in that footprint, and no local Pokémon in the
  fixed three-block lateral/loaded band. The authorized float itself
  does not block the preflight. A second angler's float can block but is
  never changed. No tickets or searches past the bounded neighborhood.

Even if all are true, the result is **PREPARED_NOT_SETTLED**, never a
capability to spawn or a claimed catch. A clean Cobblemon entity
allocation, insertion, post-insertion identity and area, and owner
visibility have not been tested. No Pokémon level, IV, aggression,
catchability or rewards are defined, no command is invoked, and no
listener or mod is shipped.

## Exact remaining handoff

A private native host must couple the authenticated completed action to a
durable one-shot reservation of the actual session, bobber UUID, world
instance and surveyed water. It must recheck valid native bite,
scope, occupancy and source terrain **before** cancelling/removing the
float, avoid releasing vanilla retrieval, and settle the one planned
F005 insertion only after a positive native insertion result and exact
post-read. Failed or uncertain insertion must never mint a fake catch,
blindly retry into a duplicate, or award Pith/XP/Bond/advancement.
No authoritative pre-discard/settlement host or proved in-game placement
exists in this patch, so it deliberately contains no create/spawn call.

```sh
python world-zero/fishing/native/psyduck/check_psyduck_abi.py \
  --fabric PINNED_FABRIC_API.jar --server PINNED_SERVER_INTERMEDIARY.jar \
  --cobblemon PINNED_COBBLEMON.jar --libraries TRUSTED_SERVER_LIBRARIES \
  --jdk JDK_21_BIN --catalog EXACT_STAGE_II_CATALOG.json
```

This checks exact jar/catalog digests, original native command types,
compiles the candidate, checks its own bytecode does not invoke create,
spawn or retrieve, and runs pure guard tests. No Minecraft process,
signed-in client or actual fishing spawn is exercised.
