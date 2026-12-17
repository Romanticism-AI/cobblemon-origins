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

## Short-lived pre-battle lease primitive (still OFF)

`private_rogue_encounter_lease.py` adds an optional table to the **same**
managed-spawn ledger via a foreign key to the original specimen. It does
not add a second DB, alter wildcard spawn behavior, or change drop
participants/reservations. The public opener always denies before creating
anything. An optional internal primitive accepts only an opaque live host
handle resolved on the private server thread to an authenticated, eligible
Rogue and an exact current target. Encounter authority must never come
from a packet, an entity tag, a Pokémon owner or the offline unit host.

A lease identifies the managed encounter, original specimen, actual
entity UUID, current world/realm, exact authenticated player, connection
session, and server epoch. It has a short explicit lifetime (1–100 server
ticks in the private storage contract, not game balance). An exact retry
does not extend it. Another still-active player cannot take it. Unknown
owner state cannot steal the reservation; confirmed logout or expiry can
release it. A replacement must first be confirmed as the real current
original by the host; the same entity UUID cannot name two specimens.
Restart changes the epoch, reconnect changes the session, and battle
reservation blocks ordinary use. SQLite serializes concurrent attempts
and the lookup rechecks current binding without refreshing or writing.

The live host remains missing: it must bind verified Fabric/Cobblemon
entities and authenticated play channels to opaque handles, invalidate
death/portal/rejoin/switch/capture/replacement, and make definitive
incumbent-vs-disconnected decisions on the server thread. No live callback
receives a lease from this patch. Any future action must additionally
recheck the first unobstructed target and reviewed ordinary range
synchronously, then hand the exact target to the separately approved
optional damage provider. A lease is not damage permission, a fabricated
combat result or authority for rewards/XP. Unit host simulation is not
runtime ingress.

```sh
ORIGINS_CANONICAL_CATALOG=STAGE_II.json python -m unittest discover \
  -s world-zero/wildlife -p test_private_rogue_encounter_lease.py
```
