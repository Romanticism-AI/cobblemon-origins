# Automated GameTest scope for the exact native version

Fabric's official [1.21.1 testing guide](https://github.com/FabricMC/fabric-docs/blob/main/versions/1.21.1/develop/automatic-testing.md)
distinguishes ordinary unit tests and Minecraft GameTest execution.
The pinned official server's GameTest context has two useful mock-actor
methods. The [1.21.1 Yarn TestContext reference](https://maven.fabricmc.net/docs/yarn-1.21.1%2Bbuild.3/net/minecraft/test/TestContext.html)
maps them to method_36021 and method_51891. The exact official binary
was independently inspected with javap, matching their player-entity
and server-player-entity return types.

The pinned production Fabric API distribution does **not** contain
either of the server or client GameTest named modules: its declared
and actual nested JAR names were inspected. A dedicated development
test dependency/configuration (not an unreviewed production mod) must
be pinned separately if we run a Fabric GameTest lane. The existing
vanilla local protocol bots, exact game-code parser, no-client
Cobblemon boot and studio render checks remain separate evidence.

A GameTest fixture can eventually exercise spatial triggers, normal
block operations, cooldowns and deterministic native effects without
requiring a human at a keyboard. A mock player, including the creative
server mock, is **not** an authenticated ordinary native account and
cannot be enrolled for real capture, guardian/egg credit, inventory
delivery or progression authority. Do not substitute a mock or bypass
secure-profile checks. True native player behavior still needs a
legitimately authorized client and ordinary connection.

    python3 -B world-zero/qa/visual/check_server_gametest_capability.py EXACT_MOJANG_BUNDLE.jar EXACT_FABRIC_API.jar

The new CI check is compile/ABI inspection only; no GameTest execution,
server start, new EULA or native authentication is claimed.

## Actual native smoke test (2026-12-23)

The pinned production API aggregate excludes its test module; the matching
official Maven compile dependency is `fabric-gametest-api-v1:2.0.6+6fc22b9919`.
The separate test-only module was verified against its published SHA-256.
The test runner creates a fresh isolated world, launches the official Fabric
GameTest mode with Cobblemon, requires both JUnit XML cases and a successful
process exit, and never mounts the production ORIGINS composition. The test
module uses no native account or mock authenticated player.

Actual V2 execution verified the native sanctuary floor/headroom fixture,
real stock item registration, the loaded red-Apricorn+copper recipe producing
four Poké Balls and refusing a missing copper input, and actual stock
Swinub/Spearow/Numel insertion, four-tick existence/association, and native
entity NBT reload into a detached same-identity object without inserting a
duplicate. Two required GameTests ran and passed; they do not prove the MMO's
authenticated profession, capture, battle, or reward paths.

Run using the pinned official input set:

```sh
python3 -B world-zero/qa/native/gametest/run_native_gametest.py EXACT_INPUTS NEW_TEST_OUTPUT
```

GitHub Actions workflow `origins-native-gametest.yml` runs this isolated
lane and uploads its XML/log/receipt, without publishing any production save
or activating the candidate. Official module:
https://maven.fabricmc.net/net/fabricmc/fabric-api/fabric-gametest-api-v1/2.0.6%2B6fc22b9919/

V4 actual execution extends the lane to nine required tests. In addition to
the stock recipe and wild specimen tests, three native Apricorn tests check
all sixteen facing/age states, real attachment, outline/aim, harvest, regrowth
and removal on missing support. A field-only damage test uses a Minecraft
test actor (not an authenticated player) and the existing ORIGINS native
readback helper to distinguish world HP from Pokemon data HP. A separate
actual movement attribute test verifies the reviewed 5% and 9% modifiers,
strongest-only nonstacking, transient NBT and exact tick expiry. Both were
previously refused by the lower-level primitive; the exact whitelist was
corrected and its union with all reviewed sources is now regression tested.
Two actual drop tests cover all 153 registry carriers, native stack identity,
full bag refusal, and detached item entity save/reload without duplication.
This tests actual primitives, never production admission, capture or rewards.

V5 measures twelve actual stock field samples: Swinub, Spearow and Numel
at levels 1, 3, 6 and 10, fixed HP IV 15/EV 0, direct native damage operand
from the separately pinned candidate B curve. The loaded game reports field
max HP 6 to 12 while Pokemon battle-data max HP is 11 to 33. The prior
3.0–5.25 B curve is therefore too large for a sustained ordinary field
encounter (two to three nominal hits); this is a balance finding, not a
ratified skill coefficient. The runner validates all twelve structured
samples and keeps them in the receipt. No actual authenticated ability
input, capture weakening, or PvW victory is inferred.
