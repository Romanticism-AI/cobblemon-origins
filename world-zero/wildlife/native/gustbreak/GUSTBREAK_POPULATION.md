# Repeatable Gustbreak occupancy policy (OFF, unregistered)

Current Gustbreak behavior/refuge code requires an already reserved original
Cobblemon specimen. It cannot decide when a habitat needs its next original.
This isolated server-thread policy adds that missing lifecycle for the two
existing surveyed Zapdos beds, preserving the native species/level anchors and
the existing separate Rattata withdrawal and Geodude warning behavior. It emits
only a reservation object; there is no spawn, navigation, aggression, combat,
payout, register, or configuration method. No other habitats are authorized.

- Moss Lee: ownerless standard-form Rattata F006 L7; 600 observed world ticks
  from an exact recorded end (proposed 30 seconds at 20 TPS).
- Basalt Shoulder: ownerless standard-form Geodude F001 L8; 800 ticks (40 s).
- Demand requires authenticated current Zapdos issued level 6–10, alive in
  Adventure Mode outside sanctuary, and 4–14 blocks from the bed. This is a
  population prerequisite, not a combat recipient or permanent ownership.
- A trusted host must certify the exact signed terrain digest, loaded territory,
  intact witnessed bed, and empty collision/territory without loading chunks;
  players without demand qualification and other living entities still block the
  landing. Never treat a missing lookup as empty if any territory is unloaded.
- Only a synchronous same-world-tick native insertion correlated to the exact
  reservation can bind the fresh entity and Pokémon UUID. No watchdog or remove
  selector may clear an ambiguous insertion. Unknown/failed insertion locks only
  that site's slot: operator inspection or a future independently reviewed
  no-side-effects reconciliation is needed rather than guessing absence.
- Leaving visual range or unloading is not retirement. The host must prove
  exact confirmed removal/death or newly owned capture for the bound native
  identity. The current typed Gustbreak behavior and drop authority are not
  called. A threat, withdrawal, false terminal read, or cooldown alone cannot
  create any reward. The durable population journal keeps all
  admitted original UUID pairs; reward authority remains separate.
- Uses a validated monotonic saved-world tick, not JVM uptime/daylight time.
  `durable` requires an exclusively locked, world-UUID-bound, owner-managed
  journal and a trusted host which proves the exact native-world association
  every time. Explicit initialize-on-absent is a distinct operator-only choice
  for a qualified empty world; ordinary restart **requires** the retained file.
  Do not replace, rename, restore an older copy, or unlink the file under a
  running writer. This assumes a local filesystem with reliable exclusive locks,
  append and `force(true)`; CRC32C detects accidental record damage, not
  hostile rewriting or intentional rollback. No armed host ships here.

Each pending intent is forced before the ticket is returned, each exact bind and
retirement is forced before it can alter in-memory eligibility, and persisted
cooldown starts at the confirmed saved-world end. After abrupt process loss, a
pending record remains quarantined (not silently treated as empty); a live record
requires an independently certified end for both native UUIDs. Persisted rows
retain every original UUID pair. A damaged/torn row, unexpected transition,
missing retained file, or failed write never becomes a permissive empty journal.
The file is bounded to 64 MiB and full capacity fails closed. This proposal has
no compaction or runtime asynchronous I/O, no on-tick latency benchmark, and no
claim of power-loss simulation or native recovery. Review an off-thread
publisher/forced acknowledgement before any latency-sensitive native hook.

Compile/run the pure Java 21 test without Minecraft:
```sh
mkdir -p /tmp/origins-gustbreak-classes
java -m jdk.compiler/com.sun.tools.javac.Main -Xlint:all -Werror \
  -d /tmp/origins-gustbreak-classes world-zero/wildlife/native/gustbreak/GustbreakPopulation.java \
  world-zero/wildlife/native/gustbreak/GustbreakPopulationTest.java \
  world-zero/wildlife/native/gustbreak/GustbreakPopulationJournal.java \
  world-zero/wildlife/native/gustbreak/GustbreakPopulationJournalTest.java
java -cp /tmp/origins-gustbreak-classes origins.gustbreak.GustbreakPopulationTest
java -cp /tmp/origins-gustbreak-classes origins.gustbreak.GustbreakPopulationJournalTest
```


`GustbreakPopulationNativeRead` is an optional typed read of an exact entity
already indexed in the authority's loaded world. It verifies same world/server
identity and observes species, form, owner/trainer, Pokémon and entity UUIDs,
current battle state, health and insertion stance. The caller must still
separately prove correlation, occupied-bed prechecks, lifecycle authority and
exact original spawn history. Do not use an arbitrary matching wild entity.

The existing `gustbreak/check_abi.py` strict-historical compile includes both
new classes through its Java source glob. Independently, a fresh
compile-reference-only remap from official Minecraft server 1.21.1
`e3bc5569…`, Fabric Loader 0.20.1/intermediary and Cobblemon 1.8.4
`77c4866b…` type-checked the read, with the separate pure suite exercised.
Neither path proves a real Cobblemon entity sample, battle, callback or
production insertion.

The [managed native identity link](MANAGED_IDENTITY_LINK.md) reads a
retained B row against the exact loaded original without binding a
participant, encounter owner, behavior grant or reward.
