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
An eventual trusted caller must bind the realm, intended victim, player
consent and signed lifecycle and atomically recheck the ticket when
recording; this trial does not implement that caller or an observation store.
The ticket lasts at most 100 server ticks. This is a contract for a
nonlethal callback; natural faint, damage policy and party credit are separate.

The two pure Java sources can be tested with Java 21 on their own:

```sh
javac -d "$NEW_TEMP_DIR" world-zero/qa/native/wildlife_victim/VictimObservation*.java
java -cp "$NEW_TEMP_DIR" origins.wildlife.VictimObservationTest
```

For an ABI check, compile all three sources with the pinned Minecraft
1.21.1 intermediary server, Cobblemon 1.8.4, processed Fabric Entity Events
from Fabric API 0.116.19 and its Kotlin dependency. This compile was performed;
no game process was launched and no live callback dispatch is certified.
