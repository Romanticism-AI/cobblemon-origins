# Signature equipment paid entitlement (OFF)

This source-only adapter reserves entitlement after an independently
observed **debit-only** native workshop save, prior to genesis reservation
or delivery. It compiles the exact v0.22 catalog, canonical workshop graph
and pinned runtime, runs the real optional quote, and verifies the exact
recipe route, grade, item, family, species, concrete output vacancy scope,
canonical drop debit slots, charged grades/counts, and preserved repair
reserve. Common-only and rare substitution remain one equipment recipe,
not two ways to claim the same paid order.

The host `signature_workshop_primary_debit(world, serial)` must resolve
the paid intent, pre-payment snapshots (including exact material
identities and structural drop descriptors), applied changes from the
same debit-only primary player save, authenticated seat, closed site and
profession authority, no inserted output, and the record's previous and
next generation. It must derive from a separately verified native seam,
not trust client-provided maps, recipe estimates, a gameplay scoreboard,
a saved item marker or a caller's boolean. No such host is registered or
implemented here. Tests use a real recipe and SQLite, not a native writer.

A source-specific payment, order, serial and examined save pair are consumed
once in the same database that fences equipment and genesis. In this
separately configured workshop-only DB, legacy genesis cannot reserve any
new paid gear outside escrow. A paid serial cannot bypass the pending
barrier via the old title adopter or ten-slot equip. An existing
genesis journal with unrelated retained entries refuses this alternative;
do not mount this policy over a different database or use separate DBs as
independent authorities for the same player save. The original
`IssuanceSlots` remains independent unless this adapter is configured
against its same DB. This is not a transaction across arbitrary databases
or a global native deduplication claim.

```sh
ORIGINS_STAGE_II=EXACT_CATALOG_JSON ORIGINS_CURRENT_RUNTIME_ZIP=EXACT_RUNTIME_ZIP \
  PYTHONPATH=world-zero/economy:world-zero/equipment:world-zero/wildlife:world-zero \
  python3 -B -m unittest test_signature_paid_entitlement test_signature_recipes \
  test_native_gear_genesis_journal test_native_title_handover test_private_slots
```
