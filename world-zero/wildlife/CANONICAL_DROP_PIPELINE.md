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

## Signed Bergmite recipient hold (closed)

The exact currently pinned Stage II catalog approves the F008 root,
but contains no F008 table. The archived Glacial Shard/Permafrost
Core proposal is not live policy. The managed proof path therefore
records only `HELD_NO_APPROVED_BERGMITE_TABLE`, never an ordinary plan,
a mailbox entry, an inventory grant, a paid flag, or a retry to draw
a different result. Retry after restart returns the same held record.

The private Java signer accepts only the opaque actual
`WildDropEndObserver.SignedObservation`, with a separate proof of
the current authenticated Articuno account, exact retained instance,
and the durable consumed population binding serial. The SQLite-side
worker independently authenticates the dedicated receipt domain and
reads the exact fixed consumed file from its approved private directory.
In one transaction it checks the original Pokémon UUID, entity UUID
receipt, exact managed battle/encounter, retained instance, realm and
account. The held row is not visible to normal dispatch; ordinary
consume and unpaid release refuse it. The runtime factory always denies
because the independent production host and key are not provisioned.
Synthetic file, signature and SQLite regressions are not native battles.
