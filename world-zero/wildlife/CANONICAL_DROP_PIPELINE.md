# Private drop pipeline (not registered)

The private interface validates an exact table-to-item mapping, rolls a
deterministic plan for the reserved result, and atomically consumes/stages it
in the existing managed-spawn database. The mailbox coordinator drains only
one pending claim per invocation and recovers its durable receipt before
acknowledgement. Empty results never enter the mailbox. The immutable claim
and policy digest remain checked by the storage boundaries.

The pinned catalog helper checks bytes and mapping shape, not gameplay
authorization or item registration. The future trusted host must assert those
separately, verify actual callbacks, and provide a stable world salt. The
runtime factory deliberately raises before touching either database.
SQLite integration tests exercise real files and transactions using synthetic
inputs. These are not Minecraft victories, authentication or inventory delivery.
A recovered entitlement remains in the mailbox until a separately reviewed
native, restart-safe redemption path exists.
