# Ten-slot generation and native issuance evidence (OFF)

Two problems were reproduced on the previous unregistered ledger. A newly received removal carrying the same serial could clear a later re-equip of that serial into the same position. Also, a current native lookup supplying a new, well-formed issuance fingerprint with unchanged public ID/family/species still allowed the persisted older profile to be shown as verified.

Capture the exact existing equip generation **when the authorized removal is requested**. Never look it up again on a delayed click. The current binding's immutable identity evidence and exact accepted equip request are compared under the same SQLite write lock as the remove and new request log entry. An accepted remove's scope is persisted in an additive side table in that same transaction. An exact accepted retry is idempotent; legacy unscoped replays fail closed and their old records are not rewritten. A foreign/unrevisioned raw row has no authorized generation and needs a separate trusted recovery review. A legitimate owner may remove the original stored binding after its native possession or affinity is lost; that removal does not touch physical inventory.

The read-only profile now also compares current **immutable issued-native ItemStack identity evidence** to exactly what the equip acceptance recorded. Another valid fingerprint is not retroactive permission for an old binding. New role and affinity observations are evaluated as before; only the unrelated piece is hidden, not the outfit. The fingerprint describes the issued immutable form, not live condition inference; a later true native wear/reissue path would need a separately reviewed identity/variant policy.

The typed native codec experiment reads copied ItemStacks from a closed complete 41-slot snapshot and compares actual full components with the exact independent trusted issued reference. It recognizes only the three candidate signature definitions, verifies exact proposed count-one/owner/serial/type/family/species/grade marker, rejects even malformed cloned serials, and computes the immutable evidence from the native typed NBT encoding (sorted compound fields, native tag widths retained). A fixture marker never establishes custody, role, affinity, authentic account or minting. In particular, exact pinned Rift Ring 427007 carries legacy F007/offhand prototype tags but no owner serial and does not qualify. No new models, carrier assignments, issued reference source, native resolver registration, actual equipment writer, equip activation, or atomic game inventory claim is included.

```sh
ORIGINS_STAGE_II_CATALOG=/path/to/actual/catalog.json \
ORIGINS_CURRENT_RUNTIME_ZIP=/path/to/exact/canonical-runtime.zip \
  python3 -B -m unittest discover -s world-zero/equipment -v
python3 -B world-zero/equipment/native/verify_native_equipment_evidence.py \
  /path/to/pinned-reference-inputs /path/to/exact/ORIGINS-Canonical-Rift-Ring-OFF.zip --official-names-fixture
```
