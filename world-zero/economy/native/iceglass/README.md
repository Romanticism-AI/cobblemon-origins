# Native 41-slot and same-file receipt reader (OFF)

The exact signed Minecraft 1.21.1/Fabric Loader 0.20.1 toolchain decodes the
real native ItemStack codec and all 41 player slots, normalizing item count
only while retaining every native component in the unit digest. Commercial
grade, actual item model and exact serial/owner/condition are validated;
legacy and supervised material are never promoted. A malformed or duplicate
commercial serial fails the snapshot rather than being silently classified
as a second valid tool. Snapshot capture requires an independent host seat,
server thread, authenticated server mode, exact player/world and unchanged
native revision/selection across two observations. It has no registration.

The native player-save decoder reads an exact receipt and Inventory from
one NBT root, requiring the owner UUID, typed schema, world/session/nonce,
revision and two slot digests. It validates native serialized slot indices
(0–35, 100–103, 150), rejects repeated slots and validates the actual NBT
list type. It does not write the native receipt or file and does not claim
that an arbitrary in-memory NBT root is a durable save. The host must
supply the real durable bytes and SHA, authenticate the owner/session and
implement a persistent native receipt writer.

## Closed native mutation candidate

`IceglassNativeMutation` supplies the actual native selected-slot and
`PlayerInventory.setStack` mutation path under an **external**, previously
sealed and durably STARTED transaction plus exclusive frozen player seat.
It constructs all exact new native stacks before touching the inventory,
checks all 41 before/after slots, forbids opaque/unrelated changes and only
writes changed indices on the server thread. It immediately compares the
native observed image and calls the host's same-file durable save/readback
implementation. Any ambiguity after mutation requires quarantine, never a
blind rollback or repeated invocation. The host must implement actual
persistent receipt attachment, native save/flush and exclusive admission;
none are registered by this candidate. A native issue into the selected
empty hotbar slot is correctly represented as mainhand, not inventory.

The signed-remap build checks the actual setter/markDirty ABI and tests
detached native ItemStack slot plans (including selected-slot issuance),
not live player mutation. No real player or server was launched.

## Persistent Fabric receipt and per-player native save candidate

The explicit-review `IceglassFabricReceipt` now implements the exact
non-synced, persistent, copy-on-death Fabric attachment descriptor expected
from a separately authorized host. The native candidate sets that attachment
on the exact frozen player and calls the pinned per-player
`PlayerManager.method_14577` save ABI. It does not infer success from this
void method. It opens only the exact configured absolute native
`playerdata/<owner>.dat` path (no symlink, no hardlink, no .dat_old fallback),
forces the file and directory, reads bounded bytes twice and checks stable
file identity, native DataVersion, exact Fabric attachment and complete native
slot image. Missing or stale same-file receipt never settles.

The actual signed Fabric serializer/deserializer and NbtIo compressed fixture
are exercised in an isolated self-owned scratch folder, including missing
receipt, missing inventory, foreign retained attachment, and hardlink refusal.
The real per-player save method is resolved against pinned native ABI but not
invoked in tests. The attachment registry is created only in the isolated JVM
fixture. An operational host still must independently authorize and freeze the
native player, bind the exact world/save directory, register the approved
descriptor, invoke the one-attempt coordinator, and retain quarantine until
durable ledger settlement. No production host/client/server is mounted.

## Admission, exclusive freeze and private wire

The candidate admission now checks actual dedicated online mode, connected
remote native network peer, exact game-profile UUID, whitelist/non-operator,
native Adventure/grounded/alive state, canonical five-class admission, exact
Level 6–10 XP, realm/home/slot/shelf work receipts and exact physical site,
and an independent host-provided authenticated world/session/revision plus
signed late geometry/pack identity. The freeze lease must cover every declared
movement/attack/interact/inventory/craft/death/damage/dimension/disconnect/
save/command/external-mod mutation path. A partial set is rejected. A
PREPARED lease cannot be released if the durable ledger has STARTED;
a STARTED or quarantined lease cannot release on timeout or an unverified
receipt. The actual barrier implementations are intentionally absent; no
native game event registration is implied.

The exact bounded ASCII private wire serializes the SQLite STARTED plan and
41 before/after native slots. Java independently parses canonical UUIDs,
numbers, native material/tool unit digests and full Python-compatible slot
hashes; the native response includes the complete saved image and file hash.
Python validates the complete response against the immutable plan. The
cross-language detached roundtrip is tested, but this wire is not itself
authentication or a mounted IPC transport. A sealed freeze can permit a
bounded 40 world-tick roundtrip without relaxing owner/session/world/revision.

The native save path now returns only a **pending save ticket** from the
server thread. Additional file/directory fsync, bounded double read, NBT
decompression and proof comparison are explicitly off-thread; the frozen
ticket must remain independently valid before and after readback. Vanilla
per-player save itself remains synchronous (pinned native code writes SYNC),
so no TPS/latency guarantee or production readiness is asserted.

## Actual private cross-process channel fixture

An OS-local Unix-domain socket attempt was unavailable in the managed test
sandbox (including isolated local-only retry). No socket implementation is
retained. The explicit transport instead uses dedicated, private inherited
process pipes: Python requires the exact already-authorized live child PID
and FIFO endpoints, and exports only the immutable durable STARTED plan.
The two processes exchange a random ephemeral key/challenge over the
inherited channel and bounded canonical HMAC frames, with a single attempt
and absolute Python IO deadline. HMAC is an integrity fence, not authority
for a malicious or unapproved child. Java refuses game-thread transport and
waits for the host's asynchronous native operation/proof stage; a timeout
never cancels an ambiguous native mutation. The parent closes only its
private channel, not the host process. A real server host would need a
dedicated approved pipe pair distinct from Minecraft console/log output.
The detached Java child fixture exercises actual Python→Java→Python
cross-process framing and exact returned slot proof, with no server/client,
native callback registration, or live transaction.
