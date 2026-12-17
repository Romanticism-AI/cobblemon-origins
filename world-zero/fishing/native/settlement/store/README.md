# Private durable float burn, offline only

**Unwired and off.** This Java 21 primitive is not referenced by the native
settlement, the server, Fabric, or any other admission path. It accepts no
players, commands or packets and does not authorize a catch. A future trusted
host must supply a deployment UUID from immutable private world configuration
and the UUID of the actual verified original native bobber. A dimension name,
file path, player tag, or user input is not a deployment identity.

An operator provisions a previously absent path once under an operator-owned
local POSIX 0700 quarantine directory. Provision never repairs an existing
path. No startup code provisions it, and failure to reopen must not create a
substitute or reset the UUID. Open requires the exact persisted namespace
manifest, its owner and modes, readable stable POSIX file identities, no
symlinked path, directory fsync support, and explicit operator attestation of
durable local storage. Java cannot independently certify a device, filesystem,
mount, storage controller or network filesystem. Do not use remote, shared,
time-travel/rollback or untrusted storage. Only an external trusted configuration
can establish the one persistent namespace path allocated to that deployment.

One exact world/bobber UUID gets one permanent empty tombstone. O_EXCL-equivalent
CREATE_NEW claims it across threads, JVM processes and adapter reloads. The
winner fsyncs its empty tombstone and the directory and rechecks the namespace
before returning DURABLY_BURNED. Existing well-formed or interrupted empty
records are already spent. Unknown, unsafe, corrupt or interrupted operations
never grant authorization. If the process died before an unsynced file survived,
there may be no tombstone after reboot, but that operation never returned
DURABLY_BURNED. Torn/corrupt metadata causes refusal. This code never deletes,
rewrites or recycles claims and does not assume actuating any result is safe.

Do not invoke on a Minecraft server tick or general gameplay admission. File and
directory fsync are synchronous; latency depends on the filesystem and can exceed
a tick or the whole bite window. No nominal benchmark would resolve this. Before
any real host integration, select a bounded asynchronous writer or a separately
developed durable journal/transaction, preserve native same-frame validation
and refuse when the READY window closes before a verified commit. Define actual
capacity, backup/rollback prevention, deployment identity provisioning and
failure handling. Never add TTL-based tombstone reuse or silently fall back to
memory. This isolated primitive does not choose that runtime policy.

Offline check (no Minecraft or Fabric process):
```sh
javac --release 21 -Xlint:all -Werror -d /tmp/origins-reel-store-check *.java
java -cp /tmp/origins-reel-store-check origins.fishing.PrivateReelBurnStoreTest
```

The standalone test checks a different deployment, reopens the original,
runs seven independent JVM contenders with one winner, leaves a marker via
abrupt child exit before that child can acknowledge a claim, and verifies
absent, unsafe, symlinked and malformed records fail closed. It tests a
surviving process-crash marker, not physical power loss or malicious disk
rollback. Test cleanup deletes only its own generated disposable sandbox;
the store itself has no deletion route.
