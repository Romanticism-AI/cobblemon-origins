# F005 closed private host (compile-only, not enabled)

The reproducible Java 21 JAR is a package-local library, not a deployable
Fabric mod. It has no Fabric metadata, entrypoint, getter Mixin registration,
command, config toggle, or credentials. Do not place it in a default launcher.
The dry build uses the pinned Minecraft 1.21.1 intermediary, Fabric
0.116.19, Kotlin 2.2.20 (annotation ABI) and Cobblemon 1.8.4 bytes already
available on the reviewed computer:

    python build_closed_host.py --server INTERMEDIARY --cobblemon COBBLEMON \
      --fabric FABRIC --kotlin KOTLIN_STDLIB --libraries LOCAL_LIBRARIES \
      --jdk JAVA21_BIN --output FRESH_OUTPUT_JAR

A separate, explicitly reviewed private supervisor would have to put the
library on its own classpath and supply an exact live deployment attestation,
including the getter-only Mixin, private journal, target account, active
865e world plus a73d wet fixture, no bypassing mods or proxies, and actual
saved-world/data-pack composition. Merely passing the two pinned ZIPs,
setting a flag, or passing an account UUID is never a player admission.
Preparation checks exact bytes and opens the already provisioned journal
off-thread. Attach is limited to one host lifetime per native JVM and
requires an empty, secure-profile, online-mode dedicated restricted
loopback listener using the correct world, existing whitelist and pinned
native mod stack.

The actual Fabric JOIN precedes the Vanilla UUID→player insertion in the
pinned ABI (Fabric uses PlayerAbilities packet creation point; Vanilla
inserts the connected player later). A JOIN event can only stage the
exact encrypted, non-local, whitelisted, non-operator player, handler and
channel. No admission or READY exists at that point. On the reviewed
world's end tick, if the manager resolves that same signed-in native owner
with the same handler/channel within two ticks, it may admit that unique
incarnation. Unregistered, pending, expired, logged-out, replaced, closed
or ignored connections cannot authorize a reel. Ongoing secure transport,
identity, canonical Articuno authority and the reviewed wet bank are
independently checked again as the actual publisher/callback chain runs.

Once admitted, the existing exact chain is the only path: genuine READY
observation → immutable off-thread precommit → actual original bobber
discard → expiring authorization offer → one optional F005 provider.
The host does not retrieve stock fish, modify water, inject progression,
or award anything. Host/authority absence leaves other fishing alone. An
already accepted scope never falls through to Vanilla retrieval if
precommit or native insertion fails. A failed insertion cannot retry
using the consumed offer.

Fabric events are append-only; there is no physical unregister method.
Opt-in attach installs static delegates with no captured host. Explicit
detach or SERVER_STOPPING clears the sole live dispatcher reference and
retains no channel/actor in the delegate, retires the publisher, and signals
the worker with no server-thread wait. After detach, tick/JOIN/DISCONNECT
are no-ops and item use is PASS. The supervisor may join/close the worker
off-thread only. A detached private lifetime cannot rearm in the same JVM.

Strict compile and six offline regressions passed. The builder verifies
native online login, effective secure profile, native JOIN ordering and
typed event dependencies. Two clean builds of the same source produce
identical JAR bytes. As delivered the library was never installed, the
server was never started, and no real client was admitted or awarded a
specimen. A genuine private authenticated run, including the separately
approved getter registration, remains evidence to collect.
