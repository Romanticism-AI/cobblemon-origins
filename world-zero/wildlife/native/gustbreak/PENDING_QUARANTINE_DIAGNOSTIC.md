# Gustbreak pending quarantine diagnostic (OFF; no repair)

A retained GUSTPOP1 P row stores only reviewed world, habitat and
saved tick. It contains no entity or Pokémon UUID, no encounter
owner, and no successful insertion evidence. A nearby matching
individual, a current population scan, or ordinary ENTITY_LOAD
after a restart cannot identify what happened. The previously
defined B lookup does not and must not treat P as a live occupant.

The explicit native add binder now retains a bounded same-JVM
diagnostic envelope (one latest positive observation per habitat).
Its private constructor is reached only after the exact approved
one-shot native call returned true, matching synchronous tracking
was observed, and both the admitted seat and the registered native
original were rechecked. An unknown, failed or duplicate add has no
envelope. The envelope records the actual original server/world,
entity and Pokémon object alongside exact world/habitat/saved tick
and both UUIDs. It is not written to disk and retains no player
identity, encounter ownership or combat permit.

A separate read-only diagnostic can match only an existing P in the
independently verified exact same native world, with that actual
same-JVM positive envelope and the same registered and loaded
native entity/Pokémon pair. Native species/form, owner and battle
state, original terrain, range and saved-world clock are reread.
Unloaded subjects, objects replaced through save/reload, mismatched
tick or world, process restart or missing positive envelope are
refused. If an exact native object is re-observed without replacement,
the report is still only evidence of the same object and P stays
quarantined. No disk I/O or write occurs in the diagnostic read, and
no B/E rewrite, lease mint, respawn, repair, entity removal or
success conversion is available. The operator must first quiesce
the writer before reopening its already provisioned journal;
nothing silently competes with its lock.

The [offline receipt](../../../qa/evidence/Gustbreak-Pending-Quarantine-Diagnostic-Offline.json)
includes real retained P bytes, a fresh JVM that cannot restore
the evidence, exact world/object/tick mismatch tests and the typed
native call-site link. The positive sample in pure tests is a
fixture, not a game event. Nothing was registered, spawned,
repaired or launched by this work.
