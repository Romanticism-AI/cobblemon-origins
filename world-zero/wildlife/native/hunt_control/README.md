# Shared occupancy for the four private native hunt controllers (OFF)

Before this integration each candidate had its own synchronized slot.
An exact private participant could therefore occupy different
controllers at once, and a short native path could outlive a late
off-thread terminal callback. Geometry usually prevents overlapping
activity, but is not an ownership or teardown guarantee.

Frostpine Swinub warning, Rushwater Spearow pursuit, Ember Scrape
Numel refuge, and Snowcap Terrace Snom rest now share a single
JVM-local exclusion table. It compares exact native actor, handler,
signed session, entity and underlying Pokémon, plus their stable
account/entity/specimen UUIDs. A different controller, server/world
or cloned object does not evade a conflicting reservation. Distinct
participants and specimens may occupy distinct controller slots.
A private operator still explicitly arms each separately; the table
cannot authenticate an account, award an encounter or bypass
deployment, consent, exact species, or native scope policy.

The four candidates acquire a ticket before registering/publishing
their scope and recheck it at the actual native effect boundary.
Disconnect, revoke, stop or replacement marks it closing, which
immediately denies new effects. A committed writer keeps the
collision reservation until it returns; this is not retroactive
cancellation of a native effect already underway. No external code
or gameplay writes execute under the common lock.

Rushwater and Ember keep the reservation when navigation stop is
ambiguous or throws. The existing server-thread bank retries only
their identical still-owned path; it does not touch a foreign path
or a Pokémon that has entered battle, transferred or unloaded.
If unresolved, only the exact stopped server releases the ticket.
Reentrant close during a start does not release the reservation
early. Frostpine and Snowcap have no path to stop and can finish
immediately, with the writer fence still applied. Stale ticket
closures cannot close a later encounter.

This covers only the four new candidate controllers, not every
legacy datapack or the Hunter/Bond lane. It supplies no authority
provider, acknowledges no player, installs nothing, and changes
no default world beyond compile-only source. The
[offline receipt](../../../qa/evidence/Shared-Native-Hunt-Occupancy-Offline.json)
checks the actual typed callback/registration paths, 42 pure
collision/fence/teardown assertions and prior behavior cases. It
does not demonstrate a live disconnect, server stop, path failure
or player-visible effect.
