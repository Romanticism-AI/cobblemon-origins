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
