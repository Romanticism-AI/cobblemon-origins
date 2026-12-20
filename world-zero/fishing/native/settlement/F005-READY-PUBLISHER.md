# Lower Meltwater Pocket: unregistered native READY publisher

The additional publisher factory is OFF by default and produces nothing when
disabled. No default listener, mixin config, mod entrypoint, or login
substitute is added. The eventual private host must certify the exact
reviewed deployment and positive current intended admission, supply its stable
admission incarnation, and wire explicit same-world end-tick/disconnect and
retirement calls. This is not activation of the getter-only bite accessor.

Each candidate is bound to one intended account UUID and the exact native
Overworld instance. Reads require the active online manager to return the
same ServerPlayerEntity and an open, non-local, online-mode dedicated play
connection. The actor needs live Adventure, Articuno realm/home, ordinary
class 1–5 and level 1+, normal expired entry protection, an actual held rod,
and grounded feet at one of the two original loaded dry bank cells. Wet
source/floor/rim/air, occupancy, F005 standard dimensions, current original
owned physical free-water hook and native coherent positive countdown are
checked before any publication. Missing/expired/nonpositive evidence fails
closed. Logout revokes memory and rejects the same departed native instance;
a newly admitted connection may only use its own fresh hook. Retirement
does not silently rearm.

The end-of-tick entry publishes an immutable frame and requests an off-tick
precommit at most once successfully per observed window. A busy in-memory
queue can be offered the current frame at the next observed native tick; it
cannot retry in the same tick, extend the deadline, or requeue an accepted
window even if the durable write later refuses it. The server item-use callback can
arrive before the next end tick: it refreshes the current immutable identity
and time eligibility from the real native hook before CAS, never queues a
request from the click, and cannot extend the initial observed deadline.
Replacement, revoked admission, detached/expired hook or changed world do
not inherit a claim. The lease also binds one uninterrupted READY window:
a later read of the same native actor and bobber after revocation cannot reuse
an earlier fsync result. Repeat callbacks cannot reopen the native observation
tick that lost proof, even if the last positive sample was earlier. The
journal format and its conservative site cooldown are unchanged. The successful
discard join rechecks exactly the accepted frame and authentic owner even
though their current float link is empty. The publisher never constructs a
specimen or awards anything. Only the separate optionally supplied provider
can consume the authorized result.

The pinned strict ABI and pure regression tests cover readiness-window
identity, expiration, no deadline inflation, next-tick retry after a busy
queue, one accepted request, revoke and
replacement; existing relay and actual off-tick crash/store tests also pass.
No Minecraft boot, live authenticated actor, actual spawned result, or
default gameplay verification is claimed. A fast first reel may arrive
before fsync; it cannot mint an encounter, spend stock or yield a fallback
fish from the scoped positive READY click. A precommitted but now revoked
opportunity may still occupy the durable site cooldown.


## Known restart blocker for the unregistered journal

The native publisher samples the server-process tick. The current store
also persists that local number as a site deadline. A new process starts
its count again, so an old high uptime can defer unrelated future floats
far beyond the intended short site cooldown. Reproduce with the pure
off-thread journal and two JVMs, no Minecraft launch:

```sh
bash world-zero/fishing/native/settlement/test_ready_lease.sh --diagnose-clock-restart
```

The diagnostic records a committed lease at tick 1,728,000, halts the
writer JVM after fsync, and demonstrates that a distinct request at tick
1,200 in the restarted process is still denied. Do not activate this
candidate. Moving durability to a persisted world clock needs separate
exact native ABI verification, a versioned journal and preservation of
all spent float receipts. Never reinterpret old process ticks as world
ticks or silently discard the original journal.

The pinned bytecode check `verify_world_clock_abi.py --server SERVER_JAR
--mappings MOJANG_SERVER_MAPPINGS --yarn YARN_1_21_1_BUILD_3_V2_JAR`
distinguishes the server's local `getTicks` from `World.getTime` and
`World.getTimeOfDay`. Mojang's world-data codec saves and reloads the
game clock under the long field `Time`. This is source/ABI evidence for
the new clock domain, not a Fabric compile or migration proof.
