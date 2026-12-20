# Private equipment slot ledger (OFF)

This is a server-only domain module following the private drop ledger's
split between a tested storage primitive and a refused runtime opener.
`open_equipment_slots` always refuses and does not create a database. There
is no plugin, command, datapack, process, or default provider that can
reach it. Neither the Rift Ring profile nor its vanilla offhand test changes.

| Alpha slot | Ledger ID | Piece kind |
|---|---|---|
| Head, Chest, Legs, Feet | `head`, `chest`, `legs`, `feet` | Matching slot |
| Necklace | `necklace` | `necklace` |
| Two Ring positions | `ring_1`, `ring_2` | `ring` |
| Relic, Weapon, Shield | `relic`, `weapon`, `shield` | Matching slot |

Two rings may share an item definition but must carry different verified
instance UUIDs. One instance can occupy at most one slot across the entire
ledger. No automatic replacement: removal compares the exact accepted equip
generation captured when the request is queued, including the persisted
issuance fingerprint. It cannot remove a later re-equip of the same piece. A successful request and its
slot mutation commit together. Reusing the same accepted request returns
`replay` without changing current state (even after reconnect/reopen);
reusing it with different inputs refuses. A denied attempt does not reserve
a request ID and may be retried if authority later exists.

The future **trusted host**, not a client or item label, must resolve its
authenticated caller, account-bound instance identity, possession and item
definition/slot type. To equip signature gear it must also supply explicit
current eligibility, verified for the same owner, exact instance, item
definition, F001–F090 family and Cobblemon species. Hash fields reference
verified host evidence; a hash or a pair of Python data objects is not
independent authentication. No species affinity is calculated or granted.
The fixture provider used by unit tests is not eligible for live use.

The module persists **requested slot bindings**, not Minecraft inventory,
item transfer or authorization to apply stats. Existing rows must not be
used as gameplay permission: any future native host must recheck possession,
eligibility, revocation and current profile before effects. The conservative
domain does not automatically transfer a stored binding on sale/trade;
removing the old binding is allowed after ownership/affinity changes, and
the new owner must be verified independently. The host owns storage directory
security and eventual schema/accepted-request retention policy; do not
delete the request log to free space without a reviewed replay policy.

```sh
python -m unittest discover -s world-zero/equipment -v
```

Tests cover all ten slots, two genuinely distinct Ring instances of the
same definition, identity/owner/slot mismatch, explicit signature proof,
durable replay and compare-and-remove, atomic rollback, and two connections
racing to equip one instance. They do not verify an item or slot in Minecraft.

## Private read-only profile view

`validated_profile(owner)` returns all ten positions in canonical order:
`empty`, `verified`, or `unavailable`. The trusted host still authenticates
the requesting owner. The view consults the external identity/possession
authority at read time for each occupied slot, and verifies signature
eligibility again for that same instance. It reports a binding only when
the current item definition, family, species and immutable issued-native
fingerprint match the recorded intent.
The two reads compare each slot with its accepted-request revision from the
same SQLite snapshot as that binding. Removing and re-equipping the exact
same instance under new accepted requests invalidates that observation even
when the public binding tuple looks unchanged. A stored occupant without an
accepted matching equip stays readable as raw intent only. Loss of ownership,
revocation, changed definition, stale local changes or a
failed external lookup hides the binding in that slot only; other verified
slots remain visible. This is deliberate per-slot isolation, not a promise
of an atomic authority snapshot for a whole outfit. The view is an observation at the time of the read,
not an authorization, cache or GUI. It performs no slot, request-log,
inventory, progression or effect writes.

See [generation-scoped removal and native read evidence](EQUIPMENT_GENERATION_AND_NATIVE_EVIDENCE.md).
