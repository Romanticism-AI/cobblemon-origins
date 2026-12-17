# Native evidence boundary for wild drops (offline only)

Run `python world-zero/wildlife/verify_cobblemon_drop_abi.py /path/to/pinned-cobblemon.jar --javap /path/to/jdk21/bin/javap`.
The exact pinned Cobblemon Fabric 1.8.4 jar declares start-post and ended events.
Its actual battle end bytecode creates and dispatches the end event. The event
exposes a PvW flag and distinct victory/capture/flee/forfeit/stop outcomes.
Winner/loser actors, fainted original Pokémon and faced opponents may be checked
together; facing is participation, not proof of a hit or damage. A real adapter
must compare the original Pokémon UUID at both callbacks, not assume the
effective battle wrapper UUID refers to the same specimen.

The battle ID is generated with `UUID.randomUUID()` in the battle constructor.
It distinguishes battles but is not a durable world encounter or a
restart-recovery token. The pinned observation does not establish any native
durable mapping from a managed wild spawn to its ORIGINS encounter, owner or
recipient after reload. An operator-owned durable spawn ledger and one-time
consumption in the same transaction as staging must bind that identity, before
mailbox use. Do not mint an encounter ID from a client claim, another battle ID,
or the installed jar's mere presence. A missing start callback after restart
means this comparison fails closed.

`inspect_pair` is the local comparison contract only; it does not subscribe,
authenticate, select rates, stage, deliver or consume an encounter. Each input
requires a separately trusted server callback and current pending spawn binding.
No proof of beneficiary authentication, native victory, grant or restart-safe
spawn ownership is claimed.
