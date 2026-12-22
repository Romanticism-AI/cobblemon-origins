# Capture stock v2 paid throw / capture-only generation correlation (OFF)

The prior common v2 recipe wire is unchanged. A stock debit alone is never
accepted as a paid capture event. Fresh ledger schema
`origins/capture-supply-ledger/7/cb094-v2-head-paid-target-throw` requires
three independently held native HMAC keys: ordinary stock, barter, and
actual throw correlation. Existing databases are not migrated or aliased.

A separate persistent, unsynced, copy-on-death attachment
`origins:final_capture_stock_throw_correlation_v1` binds the exact v2 stock
transition, paid mode reservation nonce, independently witnessed actual
native projectile UUID, retained original entity + Pokemon UUID, owner,
native session, saved world tick, selected slot, stock and mode count-one
fingerprints (different domains), exact stage33 mode scope, exact candidate
slot and generation, independently paid reservation proof and mode witness.
Ordinary recipe and harvest receipts do not authorize throws. The closed
native writer requires the same exact paid native projectile and its already
observed single-unit debit; it writes no additional decrement. The stock and
correlation typed markers are written before the same single player native
save. File readback verifies both against that same forced file, inventory
and historical markers, independently frozen. The durable joint receipt hashes
both signed canonical payloads. Same-file uncertainty retains owner lock;
no automatic refund or captured specimen assignment.

Before native dispatch, the exact reserved CAPTURE_STOCK shared scope
must call `bind_paid_throw_target` after the corresponding wildlife
mode original and paid reservation are available. The durable binding
reserves the exact original entity/Pokemon UUIDs and paid slot/generation
on the original owner and session before the shared STARTED transition.
Binding cannot be changed by a later host assertion. A genuinely observed
projectile toward a foreign original burns the one local STARTED event,
quarantines shared scope and cannot be replaced by another projectile.
Authenticated recovery rechecks actual sidecar against the original
predispatch binding; replay independently rechecks the stored identity.
The native host must join this stored binding and active mode object,
using a separate exact native runtime approval. The wildlife paid proof is
the prior reservation proof, not a fabricated terminal capture or a circular
dependency on the stock debit. After exact joint stock commit and shared SETTLED permit, the read-only
`durable_paid_throw(scope)` provides the independently revalidated paid
stock proof and `matches_native_token` compares its exact mode observer
identity, projectile and saved throw/hit/outcome chronology. It never
authenticates a token, grants an outcome or substitutes for native storage;
the wildlife authority must call the durable journal itself and verify
its own signed native event and actual persistent ownership separately.

Tests use real SQLite and the native Mojang/Fabric CODEC with synthetic
Cobblemon item/file fixtures and actual Vanilla material codec digests.
Separate Java→Python golden tests verify common v2 and throw-specific HMAC
wire canonical bytes; signed-but-foreign projectile rejects without debit
or shared release, restart reproduces exact joint evidence. No live host,
native projectile, ownership, registered attachment or server activation.
