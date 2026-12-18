# Private post-capture storage inspection (OFF)

`NativeCaptureInspection` uses the pinned Fabric Cobblemon 1.8.4 native capture callback and native player Party/PC stores. It installs nothing by default, passes through no capture/loot authority, and issues no gameplay commands. Use only with a private authorized live test; do not instantiate it from any default entry point.

The host must attest the exact existing reservation, formerly ownerless and absent-from-storage original specimen, catchable ecology, and authenticated current player object. The opt-in observer accepts the exact callback class and ball UUID only after locating the callback's same Pokémon object exactly once in the matching profile's party or PC, with matching original UUID, current native owner, native species and standard form. Storage enumeration catches duplicates across the stores. The callback is not proof of storage add success; a full party/PC may leave the UUID absent. The host must separately establish normal throw consumption and native battle CAPTURE outcome if testing an in-battle catch; this observer records neither.

The restart inspector registers no callback. It uses the same private attempt but a different boot-scoped identity and rereads native ownership on the new ordinarily admitted authenticated player. The host must match the original observation against its trusted private journal, actual clean save/restart of the same world, and normally loaded stores. The utility does not write a journal, force a save, accept an uploaded proof, perform a transfer, or assert persistence without the restart reader. Native store accessors can use normal internal caches; the utility calls no setter, mutation, save, or explicit direct storage-loading routine. Do not run before normal stores are available. If a different store factory, alternate PC or unsupported ABI is present, treat a rejected inspection as unproven, not as proof of loss.

```sh
javac -d /path/to/scratch world-zero/wildlife/native/NativeCaptureInspection{,Test}.java
java -cp /path/to/scratch origins.nativeproof.NativeCaptureInspectionTest
```

These are source-level policy checks only, including full party/PC, same-boot and stale records, and duplicate UUIDs. No native capture, restart, or authenticated client connection was performed.
