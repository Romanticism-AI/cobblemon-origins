# Exact wildlife victim: private native ABI trial

The defensive Frostpine demo currently infers a nearby managed creature from
an advancement whose function does not receive the victim. That is not enough
to decide which animal should react when two animals can be present. Do not
use nearby-entity guesses for a multi-animal field.

The pinned Fabric 1.21.1 `ServerLivingEntityEvents.AfterDamage` callback
supplies the actual victim and the damage source. The unregistered source
here reads that victim as an actual Cobblemon `PokemonEntity`. It rejects
unattributed, indirect, blocked or nonpositive damage, nonplayers, player and
victim from different worlds, and creatures outside the exact reviewed
training identity (a live, managed, unowned, uncatchable level-3 Swinub).
There is no proximity fallback; the current ticket compares the player,
world entity, and Pokémon UUIDs separately. Matching descriptive tags
alone cannot authorize an observation.

There is deliberately no event registration, automatic hostility,
authentication, inventory change, spawn, kill, reward, or gameplay claim.
The separate private bridge rechecks the same actor and victim objects using
the existing encounter lease shape. Both the current session and the server
reload epoch must match; even a repeated encounter and owner cannot borrow
a different victim's ticket. The host must derive the current realm, room,
consent and session from actual server state, and atomically compare the
unchanged lease when recording. This trial does not implement that host,
persist observations, or register a callback.
The ticket lasts at most 100 server ticks. This is a contract for a
nonlethal callback; natural faint, damage policy and party credit are separate.

The pure Java scope and lifecycle tests can be run with Java 21 on their own:

```sh
javac -d "$NEW_TEMP_DIR" world-zero/qa/native/wildlife_victim/VictimObservation*.java \
  world-zero/qa/native/wildlife_victim/VictimLeasePolicy*.java
java -cp "$NEW_TEMP_DIR" origins.wildlife.VictimObservationTest
java -cp "$NEW_TEMP_DIR" origins.wildlife.VictimLeasePolicyTest
```

For an ABI check, compile all sources with the pinned Minecraft
1.21.1 intermediary server, Cobblemon 1.8.4, processed Fabric Entity Events
from Fabric API 0.116.19 and its Kotlin dependency. This compile was performed;
no game process was launched and no live callback dispatch is certified.
