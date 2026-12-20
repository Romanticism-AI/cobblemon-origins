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
