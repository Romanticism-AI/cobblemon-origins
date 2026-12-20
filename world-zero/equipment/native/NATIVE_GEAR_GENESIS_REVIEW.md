# Native gear genesis observation (closed and unregistered)

The validated reference is not an item issuer. Its hypothetical host must
load an already durable, authenticated paid intent and independently return
the exact primary player record with an already durable epoch-one receipt.
The intent binds world, player, authenticated session, payment identity,
reserved serial, pre-record generation/digest, the precomputed native
issuance fingerprint, and one concrete main-inventory slot. A receipt must
agree on all facts, have the one next record generation, carry a different
primary digest, and prove the same expected native fingerprint. Reading
all 41 saved slots rejects duplicates even in offhand, stale schemas,
moves, changed items or partially unavailable inventory. Both authoritative
facts are read again before yielding. There is no write, dispatch, mint,
registration, refund, or late retry method here.

An ambiguous/failed save after dispatch must leave the existing reservation
blocked until independently resolved: a previous generation, missing receipt,
or temporary/backup save is not evidence. This candidate does not implement
the native authority that can attest a primary forced save. Its synthetic
host tests are not valid release receipts or inputs to real title
registration. The server's ordinary void save callback is not substituted
for an authenticated same-record native commit.

```sh
python3 -B world-zero/equipment/native/verify_native_equipment_evidence.py \
  PINNED_NATIVE_INPUT_DIR EXACT_LEGACY_RIFT_RING_ZIP --official-names-fixture
```

The server-side verifier's source list is explicit, unrelated to the
standalone named-client model test in the same folder. The actual official
1.21.1 signed ItemStack fixture passed positive epoch one and negatives
for changed world/serial, unpaid intent, unknown save, old generation,
altered receipt fingerprint or epoch, wrong concrete slot, observed
offhand duplicate, legacy schema and a receipt that disappears mid-read.
