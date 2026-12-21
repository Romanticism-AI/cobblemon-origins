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
