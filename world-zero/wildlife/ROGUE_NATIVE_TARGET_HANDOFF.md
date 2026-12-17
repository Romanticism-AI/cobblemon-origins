# Read-only ordinary-target handoff (OFF)

The canonical Rogue practice ability still targets only its existing private
practice husk. Positive physical damage to wild Pokémon is **not** wired.

The pinned Cobblemon 1.8.4 classfile audit verifies the typed
`POKEMON_ENTITY_SPAWN` / `POKEMON_ENTITY_LOAD` candidate sources and real
read-only accessors: `PokemonEntity.getPokemon`, `Pokemon.getUuid`,
`getOwnerUUID`, `isPlayerOwned`, `getOriginalTrainer`, `Pokemon.getEntity`,
the registered species ID/standard form, clone markers, and the entity battle
ID/status. A future server-thread host can compare the exact native entity
reference back from `Pokemon.getEntity`, and read its current world and
server-map realm before forwarding the candidate. The raw event is not managed
spawning, player enrollment, or proof that the Frostpine command emits either
event. No listener is installed here, and no native entity was created.

`_SpawnLedger.managed_target_snapshot` reads the existing durable binding,
reservation and claim state without writes. The private preflight ties an
observed unowned, non-clone, out-of-battle native identity to its exact original
managed specimen, reviewed species, and current realm/world. A result is
always a refusal reason, including an exact managed specimen that still
lacks pre-battle enrollment. It does not return a reusable permission.

The current ledger's `participant` is bound to an actual native PvW
`battle`, and the existing end observer has an end-of-battle boundary.
Neither proves an owner for an ordinary encounter before battle. A host
must separately establish a private pre-battle owner lease keyed by original
specimen **and** the live entity identity in the current world instance, with
the exact authenticated Rogue and explicit revocation/death/portal/rejoin
handling. It must use a first-hit line-of-sight check and a reviewed ordinary
action distance on the server, atomically revalidate the lease and non-battle
state at use, and keep any optional damage callback explicitly injected only
for that verified live entity. The old practice ray/cooldown must not be
silently repurposed into ordinary combat. No PvP, vanilla dummy fallback,
arbitrary tags, battle outcomes or reward delivery are implied.

```sh
python world-zero/wildlife/verify_rogue_target_abi.py EXACT_COBBLEMON.jar
ORIGINS_CANONICAL_CATALOG=STAGE_II.json python -m unittest discover \
  -s world-zero/wildlife -p test_rogue_target_preflight.py
```
