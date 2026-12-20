## Isolated world-clock storage candidate (OFF)

The V1 publisher uses JVM-local server uptime for both the live callback and
durable expiry. Reopening the journal resets server uptime, not its recorded
deadlines. A long-running server can thus deny fresh floats long after the
intended cooldown. The pure store now has an explicit fresh-only V2 path:
it retains callback ticks in all live receipts but records a separate long
world game-time sample in the durable journal. Those samples are not read
from any native world by this change. Invalid or backwards observations
cannot take a grant; rollback lineage must still be attested by a future host.

V1 and V2 readers reject other versions without writes. No automatic migration,
journal replacement or deployment switch is provided. A V1 deployment must
stay OFF rather than provisioning V2 to clear existing spent identities.
The test uses a synthetic world clock past the 32-bit range, a callback clock
reset, the durable spent-float set, and the exact same-turn handoff tick.
No Minecraft/Fabric callback is wired, and this does not qualify native timing,
migration, reward delivery or preservation of world saves across rollback.
