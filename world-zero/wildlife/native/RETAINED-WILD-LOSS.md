# Retained wild original after a player loss (not registered)

A wild victory is not player loot. This private adapter selects only a
real PvW `VICTORY` with the sole wild actor winning and the sole player
actor losing. It refuses capture, flee, forfeit and stop flags. In the
pinned Cobblemon JAR the end event is emitted **before** the battle UUID
is removed from the registry, so the event cannot by itself prove that
the original is free to fight again.

A trusted future event host can take one private candidate during the
native event, and check it on the owning server thread on the exact next
tick. Confirmation requires the exact old battle absent from the native
registry, no entity battle association (neither native flag nor battle ID),
the identical live unowned, standard-form original and the same player
and durable reservation. The host must resolve the original and player
as the actual loaded native references in the same world and authenticated
private session; it may neither load chunks to satisfy this check nor
claim that a stale object is present. Missing data, a despawn, a retired or
newer reservation, and an old candidate all fail. No fallback schedules an
automatic retry or changes inventory.

This adapter does not register either observation phase, start Minecraft,
take any action on the entity or connect the storage primitive. The storage
side already supports a separately trusted player withdrawal, but this
adapter does **not** infer deliberate withdrawal from a forfeit/flee flag.
In particular a disconnect must not be guessed to be a deliberate flee.

Exact offline verification: compile both `RetainedWildLossObservation*.java`
files with Java 21 and run `origins.nativeproof.RetainedWildLossObservationTest`.
`../verify_cobblemon_drop_abi.py` checks the pinned Cobblemon JAR including end
event order, registry removal and the relevant native member descriptors.
No runtime/authenticated callback or claim is asserted by these checks.

Retained loss now follows the same signed identity exclusion as the
drop observer. An independently authorized retained-world lease must
omit both exact native UUIDs at end-event capture and next-tick
confirmation. The next tick must also show the same entity UUID
and exact Pokémon object, an unstored still-ownerless original and
the already reviewed authenticated reservation. No signed wildlife
entity creates a defeat, loss penalty, or paid record under either
proof path. No loss issuer or event registration is added.

The same pinned nearest native end ingress and exact recorded terminal
enum are now required before accepting a loss candidate. A nested
or externally emitted event-shaped object cannot borrow an outer
callback. The same registered actual winner/loser objects and living
wild original are rechecked after host lookup. The candidate has only
one exact next-tick confirmation attempt: a failed attempt cannot be
retried within that tick until the desired state appears. This remains
a read-only loss observation, not proof of inventory or spawn renewal.
