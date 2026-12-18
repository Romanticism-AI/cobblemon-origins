# Private combined Meltwater reservation journal (OFF, unregistered)

A same-frame managed authorization needs both a permanent burn of the original
native bobber UUID and an exclusive reservation of the one Lower Meltwater
Pocket. This private service makes them **one journal record**. It does not
load a Mixin, trust a user login, start a server, spawn an encounter or pay
loot. The old standalone float marker is not called here.

## Operational contract

- An operator provisions one **previously nonexistent** local journal off
  the game thread, in a private 0700 POSIX directory, under a trusted external
  immutable deployment UUID and storage durability/no-rollback attestation.
  A previously used deployment must never switch journal paths, restore an
  older snapshot, empty the file, or replace its externally recorded UUID.
  Journal open never creates or repairs a file. One process holds an exclusive
  OS lock for the entire writer lifetime. The owner/mode and stable real
  directory/file identities are checked before and after append. Symlink,
  different deployment, overlapping writers, cap, torn record and a broken
  checksum/history fail closed. This is not a distributed lock on network
  filesystems or proof against deliberate rollback by a privileged operator.
- The eventual trusted adapter publishes immutable **same-world server
  objects**, owner and original hook identities, authenticated admission
  generation, exact UUIDs, monotonic native tick and 1–40 genuine remaining
  ready ticks. Retiring a scope publishes null. A mismatched world or stale
  frame does not schedule a write. A same-tick revocation cannot be
  re-published. The reader/queue calls do not touch files, wait or fsync.
  The writer never reads live Minecraft or an actor on a background thread;
  it sees immutable snapshots only.
- A bounded single pending slot wakes a dedicated I/O worker. The worker
  rejects a stale candidate against the latest trusted snapshot before
  appending. It commits both UUID and site exclusion in one hash-chained
  record with a sync before publishing READY. The site is unavailable
  through 600 ticks after the latest valid bite tick, conservative even
  when the angler never reels. An expired/revoked frame during fsync burns
  availability but never publishes an authorization. A scope change at
  exactly the publish boundary is still rejected at the reader. When no
  claim has already been committed before the genuine reel, do not wait
  for fsync on the server thread.
- Map the optional existing `ManagedHost.burnOnce` to the service's
  `burnOnce` on the original published Frame, captured by the trusted
  server-thread adapter. After the separately verified native discard and
  exact cleared link, map `takeCommittedMeltwaterLease` to `take` of
  that **same** Frame. The in-memory CAS READY→BURNED→TAKEN cannot replay;
  stale tick, replacement owner/world/hook or admission generation refuse.
  The downstream handoff still verifies the busy/physical site before and
  after take. The service never invokes Bukkit, Fabric or Cobblemon.
- After a crash/reopen previously committed records are **fences only**.
  No READY grant is reconstructed. A surviving complete record whose
  prior outcome was unknown burns the UUID and site; a torn/corrupt record
  prevents all reopening until independent operator review. There is a
  hard record cap (4,096) and no rollover, compaction, expiry/recycling,
  repair API, backup or truncation. When unavailable, leave the candidate
  off rather than substitute a volatile or freshly provisioned path.

The last remaining live prerequisites are a properly provisioned exact
private host, a trusted runtime observing actual authorized native player
casts/bites and publishing the exact frame (not a synthetic test object),
the managed native encounter provider and authenticated proof. Neither is
registered or enabled here. The real anchored no-player Psyduck fit remains
a separate physical result, not a casting, encounter or reward claim.

## Validation

Java 21 warnings-as-errors compile; model controls for wrong deployment/world
identity, stale/backwards/same-tick-revoked frames, foreign owner, exact
same-frame take, second-writer refusal and no unauthenticated replay. A
separate actual JVM fsynced a combined reservation, observed it durable
and halted before take, without cleanup. On reopen the original UUID stayed
spent, a different one could not bypass the site deadline, and a fresh
post-deadline UUID transferred once. A deliberately torn append refuses
to reopen without truncating bytes. This is a local abrupt-process test,
not simulated physical power loss. Method-level bytecode confirms the
four server-facing memory methods contain no filesystem, fsync, waiting
or append calls. No Minecraft JVM was started.
