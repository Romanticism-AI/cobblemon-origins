# Private post-capture storage inspection (OFF)

`NativeCaptureInspection` uses the pinned Fabric Cobblemon 1.8.4 native capture callback and native player Party/PC stores. It installs nothing by default, passes through no capture/loot authority, and issues no gameplay commands. Use only with a private authorized live test; do not instantiate it from any default entry point.

The host must attest the exact existing reservation, formerly ownerless and absent-from-storage original specimen, catchable ecology, and authenticated current player object. The opt-in observer accepts the exact callback class and ball UUID only after locating the callback's same Pokémon object exactly once in the matching profile's party or PC, with matching original UUID, current native owner, native species and standard form. Storage enumeration catches duplicates across the stores. The callback is not proof of storage add success; a full party/PC may leave the UUID absent. The host must separately establish normal throw consumption and native battle CAPTURE outcome if testing an in-battle catch; this observer records neither.

The restart inspector registers no callback. It uses the same private attempt but a different boot-scoped identity and rereads native ownership on the new ordinarily admitted authenticated player. The host must match the original observation against its trusted private journal, actual clean save/restart of the same world, and normally loaded stores. The inspector itself does not write a journal, force a save, accept an uploaded proof, perform a transfer, or assert persistence without the restart reader. Native store accessors can use normal internal caches; the utility calls no setter, mutation, save, or explicit direct storage-loading routine. Do not run before normal stores are available. If a different store factory, alternate PC or unsupported ABI is present, treat a rejected inspection as unproven, not as proof of loss.

```sh
javac -d /path/to/scratch world-zero/wildlife/native/{NativeCaptureInspection,NativeCaptureInspectionTest,PrivateCaptureAuditJournal,PrivateCaptureAuditJournalTest}.java
java -cp /path/to/scratch origins.nativeproof.NativeCaptureInspectionTest
java -cp /path/to/scratch origins.nativeproof.PrivateCaptureAuditJournalTest
```

These are source-level policy checks only, including full party/PC, same-boot and stale records, and duplicate UUIDs. No native capture, restart, or authenticated client connection was performed.


## One exact capture audit journal candidate

The privately provisioned file contains the independent world identity,
reservation, original boot, account, original specimen UUID, ball and
exact species. Only the inspector's private-constructor callback wrapper,
created after its existing native event and unique storage checks,
can enter the worker's observation path. Its three fixed records
preserve the original location (Party or PC), a separately attested
actual clean-stop seal, and one distinct restarted boot of the same
world. All disk operations are worker-owned and fsynced. Duplicates,
wrong scope, torn/CRC-invalid records and attempts to substitute a
different reboot are refused. A journal-issued restart view is
rechecked by the existing inspector, which still needs the real
authenticated current player and actual normally loaded stores.

The file test explicitly creates synthetic callback wrappers by
reflection, never via a real native callback. The 12 prior policy cases
and actual file-backed journal reopen/locking/corruption fixtures
passed under strict Java 21 compilation. There is no native host or
supervisor wiring for clean-stop attestation, no authenticated client,
and no proof that a captured Pokémon survived a real server restart.
The checksum detects accidental damage, not capture authority or evidence
that the external clean-stop seal represents a completed native save.

### Signed wildlife is never capture evidence

The four signed wildlife cohorts remain explicitly uncatchable. The
observer (including restart inspection) now requires a real, exclusive
`SignedPopulationCaptureExclusion` lease from the independently
approved exact private world's shared identity file. Open and close that
file on the proof worker, not the server thread. No signed population
writer can run under the lease; both UUID axes of every permanently
burned identity are excluded, with or without a site P/B, after unload
or restart. Failure to open the right scope, a missing/revoked host
scope, an uncatchable native specimen, or a signed identity suppresses
proof. The view does not grant catch rights, modify capture chance or
disable normal gameplay. Live captured evidence additionally requires
the exact native projectile owner to be the same authenticated native
player accepted by the host for this exact reservation, not merely a
matching UUID. No production host or capture issuer is supplied here.

### Exact ordinary Poké Ball launch and debit (separate OFF candidate)

Cobblemon's released item code ignores the spawn result and independently
calls the native stack-decrement method. Observing a later capture event
alone cannot attest that the exact projectile was actually inserted or
the actual player consumed one item. The optional source-only
`capture_throw` Mixin witnesses both original calls without replacing
their result, adding a spawn, canceling item use, or doing a second
decrement. Missing or duplicated injection sites fail offline transform.

The accepted ordinary path is the actual Minecraft C2S interact-item
handler → player interaction manager → the original ItemStack → the
released Cobblemon Poké Ball item. Exact instruction positions from
the pinned runtime exclude direct scripted calls and block-interaction
or synthetic item-use substitutes. The private host must independently
provide an admitted non-creative authenticated actor, the current
retained world and sealed attempt, and a bounded approval. The
observation refuses ambiguous identical balls in both hands. It
requires actual accepted native insertion, the live original projectile
with that exact current actor as owner, then a one-item debit on the
same native held stack and hand in that server tick. Failed insertion,
skipped debit, hand replacement, different projectile/actor/session, and
out-of-scope throws cannot issue the one-shot association.

The private post-storage capture inspector now consumes this association
only after its own unique native Party/PC ownership and retained-world
exclusion checks, against the same exact actor and ball, at the released
`EmptyPokeBallEntity` capture publisher rather than an unrelated
re-emission. A failed/missing proof cannot enter the new live observation
path. An older audit journal or restart observation is not retroactively
evidence of a paid throw: the disk format is unchanged and restart
verification still separately needs a clean-stop proof and stored
native ownership. A native Showdown CAPTURE outcome also remains a
separate requirement for an in-battle test.

No runtime Mixin descriptor, mounted callback, boot, actual actor,
inventory debit, capture, payout, or proof of persistence is supplied
by these fixtures. Offline transformed class files and descriptors are
temporary QA outputs only.

### V2: durable linked paid capture and restart ownership (OFF)

V1 is unchanged and can never be opened as paid evidence. The new
owner-only V2 file is provisioned from the exact deployment, retained
world and approved attempt **before** a projectile UUID exists. The
first record can bind a concrete ball only from the inspector's opaque
paid native callback, after its ordinary-C2S debit witness, exact
callback publisher, unique native Party/PC re-read, and live signed
session check. The old diagnostic callback type cannot append this
record.

One private off-thread worker holds an exclusive lock, refuses links,
and fsyncs each accepted phase. The chain requires captured storage,
externally verified clean stop with an exact saved-export manifest
SHA-256, distinct independently admitted boot of the same sealed save,
then an opaque **new native ownership** observation. The restart
inspector requires the exact V2 lease, independent current-world/save
authority, a fresh unexpired signed channel/player and native online
session, and unchanged retained-world exclusion. It rechecks both
ordinary native stores: changed object identity after load is allowed,
but wrong owner/species/form, absent or duplicated original UUID,
stale signed session, or closed/replaced journal are not. Only the
worker holding the original V2 lease can fsync a final result; ownership
can validly be found in a different slot/store.

There is no supervisor in this candidate. In particular, the
`SaveAuthority` receives no authority from the journal or its CRC:
it must independently establish actual scheduled save completion,
clean shutdown and restart provenance; arbitrary digest text or
historical V1 logs are not evidence. Tests use an explicitly synthetic
private authority and fixture callback objects. Worker reopen and
distinct test-process durability are real file operations, not a
Minecraft save/restart; no production authentication, inventory change,
capture, ownership, Showdown result, progression, or payout was observed.
