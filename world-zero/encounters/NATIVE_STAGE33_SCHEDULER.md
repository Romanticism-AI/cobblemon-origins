# Stage33 native canonical scheduler ingress (source only)

The disabled Stage33 archive remains 591330…ed4a, physical geometry
cb094d…ee4e, and sorted packset hash 8b2f66…9873. NativeStage33Scheduler
is a distinct **non-fixture** source entry point. No real signing keys,
operator approval, licensed server, native event signer, installation
or runtime registration is present.

An external independently reviewed deployment authority must sign
canonical JSON [ORIGINS-STAGE33-NATIVE-SCHEDULER-DEPLOYMENT-V1, envelope]
with the exact six-part deployment/world scope, canonical milestone
catalog, installed-world and native-host proof hashes, issued/expiry
saved world ticks and six independent event key pins. The installation
and host evidence hashes are separate, and the deployment key cannot
alias any event key. Renewal of the exact scope and keys is monotonic;
all historical events retain their original signed approval digest.
A historical or fixture SQLite database is refused before initialization.

Independent native exporters must sign canonical JSON
[ORIGINS-STAGE33-NATIVE-SCHEDULER-EVENT-V1, envelope] for admission,
survey phases, original guardian binding, positive native guardian
victory, capstone egg, and each personal return. The exact run,
authenticated actor/session, original frozen roster, native specimen,
native battle and source proof hash are retained; each source proof
and event can be used only once. New callbacks have a 40-saved-tick
freshness window. Nothing consumes an unsigned or externally
unverified payload merely because it has the expected fields.

Ordinary fixture methods remain gated. The signed adapter invokes the
existing canonical reducer only inside its own verified write
transaction. Level-10 capstones require both original seats, both
native participants, an independent egg receipt, and both returns.
No symbolic or real policy, faction boon, inventory or outbox payment
is authorized by this ingress.

The regional consumer may call milestone(actor_hex, realm_lowercase,
saved_world_tick) for a read-only SQLite snapshot. It returns only
0/3/6 verified committed regional level, exact deployment scope,
actor, realm, observed tick, scheduler lineage and SHA256. Missing or
damaged retained evidence for an indexed clear returns None.
The actual character XP/level provenance and independently signed
combined projection remain a separate native host contract.

test_native_stage33_scheduler.py exercises only synthetic signed
envelopes and actual SQLite canonical reducer paths, not authenticated
native player behavior. No fixture result qualifies as a native clear.

The native transport is separate from the signer: Stage33NativeEventSpool
requires an externally signed exact canonical payload, purpose-specific key
and independent key pin before it publishes a no-clobber owner-private
event file native33-event-ID.review. It does not mint a proof or sign an
event. Python ingest_exact reads only that named private file, with
stable directory/file identity and no symlink following, then invokes
the ordinary independent signed scheduler ingress. A changed duplicate,
cross-purpose signature, symlink, public mode or mismatched event ID
cannot advance progression. The cross-language fixture writes Java
bytes using a synthetic key, then exercises the actual Python reducer;
it is not a game event or authority approval.
