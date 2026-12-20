# Private Hunter ingress lifecycle (OFF)

This companion to the [raw Hunter ingress](HUNTER_DIRECT_INGRESS.md)
supplies an explicit server-thread arm boundary, not an initializer,
command, login hook, packet handler or automatic population loader.
The [native session observer](PRIVATE_HUNTER_SESSION_OBSERVER.md) can supply
strict current admission, but it is not provisioned or installed.

The supervisor must provide both an independent current admission
observer and the existing trusted Hunter attack host. The admission
observer binds an independently authenticated and opted-in player to
an exact server/world, connection, private deployment, actual wild
entity and underlying native Pokémon, with a current sample tick and
a monotonically increasing JVM-local generation. The attack host
must recognize the identical private session object and supply the
operation-level, primary-target permit required by the raw ingress.
Neither a whitelist, scoreboard, UUID, server startup nor Fabric
connection event is enough on its own. The facade also checks the
pinned releases, loopback dedicated/private configuration, online
and secure-profile policy, exact live whitelist/non-op player and
Adventure mode before arm. All callback-side authority reads are
memory-only and fail closed.

Fabric callback arrays are append-only. The first strictly confirmed
arm installs exactly one bank of **static, non-capturing** callbacks.
They use a single synchronized active slot and publish no listener
scope until the same admission is read again after append. If
installation partially fails, that JVM's bank remains poisoned and
any appended wrappers stay inert. A repeat arm cannot replace an
active scope, and a previously used generation cannot be replayed.
The wrappers never deny Minecraft damage.

The exact matching network disconnect, target/player world unload
or death, server stop and tick-observed expiry or authority loss all
drop the active slot. They now also burn the exact observer opt-in by
server/world, actor, handler, native signed session, entity/Pokémon,
deployment, generation and opaque grant identity. Provider retirement is
memory-only and is safe even for an off-thread disconnect. Native-thread
teardown revokes the underlying
ingress and clears its pending hit and local mark. Even a terminal
callback on another thread can logically drop the slot without
touching native gameplay state; no listener retains that old host.
A rejoining account has no implicit authority. It needs an explicit
fresh arm of a newly attested scope. A stale disconnect for the
original handler or a stale close cannot revoke the new scope. An
unloaded target returning as the same native object still requires a
fresh opt-in after the observed unload. Before first arm there is no
registered lifecycle bank for the observer; pre-arm checks sample
current native state rather than claiming to have watched all events.

Run the existing official-reference compile recipe with
`--include-root-bond`. It checks the typed callback bindings and
closed factory, and the pure gate tests registration races, partial
append, repeat arm/close, target loss, stale connection events and
fresh explicit rejoin. The [compile-only evidence](../../../qa/evidence/Hunter-Private-Lifecycle-Compile-Only.json)
does not represent an actual listener install, account login, native
disconnect, hit, skill cast, gameplay state write, or an approved
Fabric/Cobblemon server launch.

The [terminal integration receipt](../../../qa/evidence/Hunter-Terminal-Opt-In-Retirement-Offline.json)
checks these typed calls and negative cases without dispatching a native
event or provisioning a real approved operation.
