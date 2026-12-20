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

An explicit offline export helper now validates a retired V1 source under its
exclusive lock and copies every spent float, actor and admission receipt into
a distinct V2 sibling. It keeps the original byte-for-byte, never overwrites a
destination, reopens the temporary candidate for full validation, and gives
the new world clock one full conservative hold (639 ticks from the supplied
saved world time). It does not retire a deployment or rewrite launch
configuration. Existing source and candidate must never be used concurrently;
a failure after publication leaves an uncertain candidate, not permission to
activate. No automatic live migration is wired.

A separate unregistered V2 publisher path samples `World.getTime`. The
ordinary closed host factory still selects V1. V2 has an uncalled explicit
factory that requires an independent reviewed supervisor to re-attest the
closed clock lineage and retirement of any retained V1 source at runtime;
passing a disk attestation or building the library does not activate it. The separately pinned historical
remap archive was not available, so its exact replay gate remains unchanged.
The [independent typed compile](../../../qa/evidence/Meltwater-V2-Typed-Reference-Compile.json)
rebuilt a compile-only intermediary reference from the pinned official and
Fabric release inputs and verified both call descriptors without launch.
It is not the historic binary or a successful native callback test.

Use `compile_rebuilt_reference.py --help` to repeat the typed reference
check from local copies of the release artifacts and Fabric Loader's
checksum-pinned common dependencies. The tool remaps only in a temporary
directory; it never invokes a server entry point or writes an EULA.


The dedicated GitHub Actions compile check runs when the fishing native code
changes, or by manual dispatch. It stages public dependencies by exact
checksum, verifies the closed-refusal test, and uploads only its JSON receipt.
It never installs the game server or sends a player into a world.
