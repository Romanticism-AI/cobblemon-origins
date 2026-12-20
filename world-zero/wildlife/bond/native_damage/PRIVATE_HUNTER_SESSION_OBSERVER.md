# Private Hunter native admission observer (OFF)

This is the concrete, unregistered native-login observer for the
[Hunter lifecycle](PRIVATE_HUNTER_DAMAGE_HOST.md), not a login
implementation or a substitute for supervisor approval. Nothing in the
candidate installs a listener, invokes an opt-in, launches Minecraft,
provisions operator authority, modifies the whitelist, or activates combat.

## Three independent requirements

1. A private server supervisor explicitly provisions the observer on the
   server thread, holding its `Operator` capability privately. An
   independent, read-only deployment authority must return a stable
   identity for the **actual** reviewed rehearsal server, overworld,
   deployment UUID, and immutable 1–4 account roster. It must attest the
   deployed save and enabled software/configuration. Loss or rotation of
   that identity invalidates the grant. A matching archive on disk, a
   whitelist entry or the UUID alone proves nothing.
2. The observer samples the **native** current server player, exact play
   handler and inherited server-common connection field (same pinned
   field as Private Arrival). It requires the actual current live
   whitelisted non-operator Adventure account, dedicated online-mode
   secure-profile policy, loopback network transport (not local-memory
   transport), active encrypted channel, and the same non-expired
   remote signed session that Vanilla installed on that player. No
   packet input, asserted UUID or synthetic chat/session is accepted.
   Native signed session availability is a deliberately stronger
   condition than a successful online-mode join: an otherwise valid
   connection without an installed signed session is refused.
3. The supervisor invokes the private operator capability for that
   exact player and registered wild entity/underlying Pokémon after
   verified opt-in. This creates one in-memory grant, for at most 1,200
   ticks, after two exact current observations; it does not arm the
   Hunter handler itself. The separate trusted Hunter operation host
   can see the current native session identity, not the operator
   capability, and still has to authorize every actual operation.

The observer rechecks the scope on every host read. Logout/rejoin,
connection or signed-session replacement, target replacement/capture,
scope expiry, review change and loss of runtime eligibility are
fail-closed. The host's own disconnect/death/unload/stop callbacks
retire an armed ingress and now also burn that exact observer grant.
If the target unloads and the same entity object loads again, the old
observed grant cannot be restored. Terminal cleanup may run off tick
without querying Minecraft state and cannot revoke a different
generation or connection. Closing the observer or
revoking the exact operator grant also leaves no usable admission;
a prior authorization token cannot revoke a later scope. A renewed
grant must be separately opted in. No JOIN or API/command hook
authorizes a player.

## Evidence and limitations

The [official-reference compile-only receipt](../../../qa/evidence/Hunter-Native-Session-Observer-Compile-Only.json)
passes the pinned Java 21 / Minecraft 1.21.1 / Fabric / Cobblemon
compile and bytecode boundary checks, 132 pure scope assertions,
typed OFF/missing-native refusal, and both earlier ingress/host
regressions. It does not establish that deployment approval exists,
a native session was actually seen, a test account joined, any
callback was registered, or Hunter combat worked in game. The future
private supervisor composition must supply the real independently
approved deployment and operator path, plus the existing separate
trusted Hunter operation authority. No credentials or account
identifiers are included in the receipt.

## Unavailable operation authority

The existing native ownership reader can resolve an actual F004 Pidgey
and its canonical Hunter role, but it does not authorize combat,
affinity, or an encounter. The older reflective Pidgey practice pilot
uses a separate tag-driven practice lease; it cannot issue the native
Hunter primary permit or witness unique active Normal/Flying affinity.
No data from that lease, tags, an approved catalog row, or an
independently admitted login is promoted into operation authority by
this change.
