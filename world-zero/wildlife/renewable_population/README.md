# Renewable habitat population — durable candidate, OFF

## Measured pilot limitation
The current SignedPopulationIdentityFence permanently spends each enum site
and each entity/Pokémon alias. SignedPopulationQueue is one-shot,
SignedPopulationNativeInsertion has one global active insertion, and
SignedPopulationRetainedOriginal holds a shared exclusive fleet lock
while the retained holder is open. These are valid cautious proof pilots,
not a functioning MMO spawn schedule. A defeated specimen cannot replenish;
different signed sites are unnecessarily serialized. Do not mislabel this
as an ecological presence or respawn system.

## Exact 14 candidate habitat slots
The commercial_slots_candidate.json file is tied to the 31dbad4e… native geometry;
every slot's site, root, species, level, actual region bytes and geometry
witness agree with the prior commercial proofs. One bed only per site:
do not invent extra entities or multiply same-bed capacity. Starly F027
remains excluded (separate visual sibling). F030 capacity requires the
distinct actual stock hover readback when using the existing signed source.
The reviewed candidate respawn windows after actual terminal save acknowledgement
are 25–100 seconds depending on ecology; no drop rates, rewards or economics.
These numbers are proposed, not authorized for native runtime. Nighttime
Cleffa and dusk/night Hoothoot require actual native day time, not a score.
At 20 t/s and zero battle/travel/save duration, the 14 slots' absolute
throughput bound is the sum of 1,200/minimum cooldown ticks; daytime excludes
the two nocturnal sites. Real throughput is necessarily lower due to battles,
save acknowledgements, territorial demand, and unavailable sites. This is
a capacity ceiling, not predicted XP/drops or a claim that 14 beds suffice
for the whole three-realm MMO. More beds need independently authored local
capacity and geometry, not a larger numerical multiplier.

## Durable protocol
A separate private SQLite retained namespace, never the pilot fleet's folder,
must be explicitly provisioned/reattached for the same deployment, retained
world, exact policy SHA and independently reviewed native host. An empty
directory alone cannot confer authority. The real host must verify the
renewable and pilot populations are not simultaneously mounted with alias
ambiguity. The Python NativeAuthority defaults to refusal; there is no
production verifier, installation, sign-on, or native add here.

* Each physical slot has independent EMPTY → PENDING → BOUND → TERMINAL →
  COOLDOWN states and a persistent generation counter. UUID aliases for
  entity and Pokémon burn together before a single native add. Actual
  load correlation must bind the exact planned saved-world tick.
* Other slots can be prepared and engaged concurrently. An atomic
  first-native engagement transaction reserves just one creature for one
  actual actor/session. Unique indexes prevent one actor or session hoarding
  multiple hunts. A reservation is short; expiry or disconnect alone cannot
  release a known native battle. Verified native surviving/idle readback is
  mandatory. A battle UUID is never reused.
* TERMINAL requires independently attested exact native PvW defeat,
  direct defeat, capture, or real stock despawn on the original generation.
  The ledger never treats a chunk unload, logout, crash or time elapsed as
  death. A captured Pokémon needs the same real persisted owner Party/PC
  evidence; no capture from mere ability/absence. Terminal is not delivery.
* Real subsequent native save and absent original evidence, exact terminal
  receipt, must precede cooldown. No earlier save or native unload can do
  so. Delay is stable per retained-world slot/generation (no reroll on
  restart). All prior native identities remain permanently excluded.
* Interrupted uncertain pending insertion becomes FENCED on independently
  verified restart. No automated replacement or deletion of uncertain
  entity; other sites keep operating. B, TERMINAL and COOLDOWN survive
  reopen unchanged. A live battle cannot become an idle reservation merely
  because a process restarted.

Resource extraction first-hit and node respawn remain separate mechanics.
The real native engagement verifier must reject a conflicting actual
combat/harvest seat; this reference does not obtain cross-mechanic authority,
forge receipts or remove resource nodes. Independent slots do not imply
automatic per-player reward entitlement. This database never contains a
loot, XP, currency, capture, paid or inventory grant transition.

## Verification
Strict scope and cross-version refusal, unique native identity and proof
serial, transactional thread concurrency with independent SQLite connections,
new-process restart with active and cooldown states, no replacement from
unload/abort/restart, first native claimant contention, actor anti-hoarding,
terminal ordering and exact saved absence exercised with fixture-only
protocol receipts. Run:

    cd world-zero/wildlife/renewable_population
    python -B -m unittest -v test_cadence

No authenticated native server or client was started. Native callback
production bridge, real save validation, reviewed rates and cross-mechanic
host are still required before alpha gameplay can use this candidate.
