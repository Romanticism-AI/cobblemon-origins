# Closed native gear genesis reservation

This additive journal uses the ten-slot/title database and its
`BEGIN IMMEDIATE` plus `synchronous=EXTRA` configuration. It never
makes or inserts an ItemStack. It consumes a paid intent obtained
twice from a separately trusted authority for the exact world,
authenticated session, owner, immutable expected instance, payment,
slot, and prior player record. Each payment and each reserved serial
remain unique indefinitely. An owner may have only one unsettled
issuance across all of that owner's inventory generations.

* **Reserved**: paid serial fenced before any later native dispatch.
  Even legacy equipment and title code on separate connections cannot
  adopt the serial. A prior equipped or titled piece cannot be reserved.
* **Dispatched**: a one-shot durable intent transition, not permission
  to write native inventory. Crash, missing commit, or stale backup
  leaves the fence. No automatic timeout, retry, refund or reuse.
* **Adopted**: only separately validated same-record primary proof
  matching the Java genesis observation and paid intent can commit
  scope, one title at epoch one, and issuance history in one transaction.
  An SQL failure rolls all three back; only re-reading evidence and
  retrying *adoption* is allowed, never issuing again.

The host methods `durable_paid_genesis(world, serial)` and
`durable_primary_genesis(world, serial)` have no implementation here.
The latter must read a confirmed primary player save, verify the actual
native item/components, reserved serial, player save generation and
same-record one-shot issuance receipt. A fixture, client report, a
void save callback or an older fallback save cannot be its source.
The closed Java observation is independently tested; there is no
registered cross-language host, game startup, or live equip.

Run from the repository root:
```sh
PYTHONPATH=world-zero/equipment python3 -B -m unittest \
  test_native_gear_genesis_journal test_native_title_handover test_private_slots
```

This includes a real abrupt child-process exit after committing dispatch,
cross-connection equip/title blocks, competing payments and concurrent
serial reservations, rejected native evidence, and a real SQL-triggered
failure between adoption writes.
