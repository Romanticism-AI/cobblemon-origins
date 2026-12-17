# Private native Reedglass smoke and real-client boundary

This is a separate **no-client Fabric** scenario, not the unauthenticated
loopback Vanilla bot runner and not a battle. Use a new, owned, authorized,
disposable instance; never change a user's world, roster, keys or EULA. The
exact native sidecar is optional, not in the ordinary player/mod bundles.

1. Keep Minecraft Java 1.21.1, pinned Cobblemon 1.8.4, the existing Fabric
   dependencies, and a fresh build of the guardian sidecar. Copy the latter
   as `mods/ORIGINS-Guardian-Return-Private.jar`; retain the freshly emitted
   JAR SHA-256. The optional sidecar config matches CANONICAL_SEAT.md: 0700
   `config/origins-guardian-private`, 32 random bytes in 0600 `receipt.key`,
   0700 empty `inbox`, and the exact two portal witness files produced in
   `dungeons/reedglass`. No `binding.properties`, whitelist or ops entries.
2. Restrict network to 127.0.0.1 with `online-mode=true`, `white-list=true`,
   `enforce-whitelist=true`, query/RCON/command blocks off. Start via the
   authorized isolated runner with the JVM arguments
   `-Dorigins.native.guardian.private=true`,
   `-Dorigins.native.guardian.binding=canonical_late` and
   `-Dorigins.native.guardian.completion=canonical_flag` before `-jar`.
3. After the owned stdout observes both Minecraft `Done (` and
   `ORIGINS_NATIVE_REEDGLASS_READY; no battle or player verified`, send
   `python world-zero/qa/check_reedglass_headless.py --commands` output to the
   runner as individual console lines. The probes read player count and all
   three canonical gates; they arm nothing, and do not admit a character.
   Confirm exit code 0 and remove any temporary local EULA test file per the
   runner's cleanup contract.
4. Audit the captured output using
   `python world-zero/qa/check_reedglass_headless.py --instance <root> --owned-console-log <stdout-file> --sidecar-sha256 <sha>`.
   Only use stdout directly collected by this locally owned launch. Console
   text is **not** authenticated player, native receipt, or victory evidence.
   Unit tests use labeled mock log grammar and mock file digests.

GitHub Actions runs this with `qa/run_reedglass_headless.py` using the same
rehearsal archive as the separate Vanilla check. It publishes only
`ORIGINS-Fabric-Reedglass-No-Client-Evidence` (not a world, key, binary,
or log). If a source hash changes, the test rejects it instead of
lowering the native trust boundary.

## Positive real-client test is separate and still open

Minecraft's native completion guard checks dedicated online mode, current
Adventure mode, and an open non-memory TCP connection. A Microsoft-
authenticated Minecraft Java client connecting over TCP to localhost is
allowed; Netty LocalChannel or an offline Mineflayer identity is not.
The rehearsal host needs working official Minecraft authentication services;
a service-key failure is recorded as a limitation, never bypassed by setting
`online-mode=false`. Do not use fake players or fabricate outgoing packets.

For a separately authorized authenticated run, use the actual player and
approved guardian binding procedure in CANONICAL_SEAT.md. Capture stage 4
before battle with neither completion tag nor receipt, verify a real
Cobblemon winning/faint callback using its signed spool evidence, and verify
only the clear tag appears first. Walk the same tester to exact dry Return
(1503,69,681); only there may the second tag and return notice appear, and
never duplicate on leaving/re-entering. No receipts or tags may be manufactured
from console/protocol fixtures, and no loot, XP, egg or faction state is
expected to change. Without this real player execution, report the positive
scenario as **not tested**.
