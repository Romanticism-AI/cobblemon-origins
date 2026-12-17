# Frostpine Native Bridge | release boundary

- Starts from the integrated World Zero candidate. This is a **candidate addon**, not a completed MMORPG or a proven native Cobblemon battle system.
- Vanilla training and Cobblemon experimental remain separate, mutually exclusive packs. Do not install both: they deliberately use the same functions and advancement IDs. Native requires explicit manifest + flag and preflight with Cobblemon 1.8.4 Fabric with `playerDamagePokemon=true`.
- A native spawn requires an empty local pocket, an exact expected species with uncatchable property, a unique matching entity, no `PokemonOwnerId`, and no player/NPC trainer or trainer data. Missing trainer type is legal for NONE: 1.8.4 serializes this field with an optional codec. A rejected spawn grants no progression. The selector is grounded in the pinned release's JVM artifact, but actual serialized entity output still needs inspection with the installed server.
- A shared encounter gets one monotonic epoch. Only an actual player-kill advancement within the authored arena may close its open epoch. The handler revokes the advancement, checks the built world, realm, actor, target geometry, and open epoch, then closes it before changing the killer's personal counters. No group or assist XP, no nearest-player fallback; ties resolve by the first qualifying engine event, not timestamp math. An already-complete participant can kill the shared creature without granting others progress. Defeat of an untagged, claimed or out-of-area target is not a route kill.
- This implements one eligible Pidgey Quick Attack prototype; no Keen Eye, no five-skill Pidgey kit, no creation/capture of a Pokémon companion on enrollment. The shared kill epoch is tested against emitted command structure but the engine trigger is not natively verified for Cobblemon.
- For native release: Use two players with separate progress at levels 1 and 3. Check (1) untagged/owned target no attribution; (2) two eligible attackers, one last hit, only one class level event; (3) progression cannot be claimed twice if advancement re-granted; (4) disconnected/unlanded/out-of-area hitter does not advance; (5) entering a fresh epoch works after restart and PvP remains off. Log advancement and actor scores before/after each, and save observed actual serialized NBT. Do not use an admin granted advancement as the proof of a normal kill.

```sh
python3 world-zero/combat/check_cobblemon_184.py path/to/Cobblemon-fabric-1.8.4+1.21.1.jar --javap path/to/javap
python3 world-zero/combat/validate_stage2_runtime.py path/to/db6e4a-catalog.json
python3 world-zero/combat/test_combat_pilot.py
```

The reusable registry gate separately counts six roles, 90 base species, 13 approved design directions and 77 numerically structured five-skill designs. Catalog completeness is never presented as game verification.
