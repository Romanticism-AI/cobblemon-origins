# Read-only retained signature payment observation

The one reviewed route is F028 Trackplate Greaves Q1 common-only:
12 Glacial Shard (canonical drop model 640012), 2 Q1 Frostpine Timber
(the exact Frostpine/Workshop stick model 423211, `stillwing` BYTE
timber flag and INT quality), 1 Q1 Frostiron Ingot (Workshop iron-ingot
model 423214, `origins_forge` exact realm, BYTE ingot flag and INT
quality), and no output in the reserved slot. These are separate native
ItemStack codec descriptors, not identity recovered from display text.
The fixed Q1 debit route rejects high-grade alternative payments for
now; exact Q1–Q3 timber elsewhere may count toward the existing two-unit
emergency repair reserve.

The adapter decodes each byte-indexed vanilla Inventory entry with the
pinned official ItemStack codec, rejects a repeated raw slot (including
a repeated material entry), and compares the entire canonical 41-slot
before and after snapshots. A paid stack can be split across distinct
slots, but all native differences must be precisely a debit in place.
An addition, component substitution, move, unrelated inventory change,
underpayment, restored inputs, invalid stack or premature output refuses
the proof. It re-reads sealed and retained facts to reject drift.
It returns concrete physical debit rows rather than accepting a paid
flag from a caller. There is no mutable Inventory API.

The closed host still must authenticate the workshop seat and select and
verify the durable primary player save, exact separate escrow receipt,
saved revision and scope. A fresh game inventory, an old .dat backup, a
temporarily written save or a fixture is not this authority. There's no
registered host, production native receipt consumer or workshop writer.
Cross-path replay after a valid observation belongs to the same-DB
signature entitlement journal, not this reader alone.

Reproduce with the existing native equipment verifier using the pinned
server bundle/intermediary dependencies and exact sealed old Rift Ring:
`python3 -B world-zero/equipment/native/verify_native_equipment_evidence.py INPUTS RIFT_RING --official-names-fixture`.
This extracts signed official Minecraft 1.21.1 classes and exercises the
real NBT and native ItemStack codec without launching the game.
