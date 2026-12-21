# Iceglass Relay commercial interaction input (OFF)

This pack is the player-facing input counterpart to the independent durable
commercial Miner ledger. It requires the exact native workface archive
`b24e016d…` and Articuno level-6 canonical character/shelf receipts; the CLI
refuses a substituted geometry. The amber fracture is at (-1694,86,-1967),
with grounded standing tile (-1693,84,-1967). The existing Hangingwater shelf
forge handles the issue, three grades of smelting or repair, and emergency
mixed-grade recovery through a fixed trigger menu.

**No inventory mutation or issuer exists in this pack.** It sees physical
Adventure-mode direct Interaction attack NBT, copies the engine-owned marker,
attacker UUID and long hit timestamp, then rechecks that exact owner in the
native stance. Entering the approved shelf bench enables one command per tick,
requiring a fresh grounded level/profile and unchanged leave-game counter.
Both paths submit a single host-owned storage mailbox. The mailbox survives
reload and is not replaced while pending; the complete bit is written last.
A message says that a request was submitted, never that the action succeeded.

Native integration must provide independent authenticated profile/session,
world UUID and actual direct-hit callback, validate current exact tool serial
and inventory state in the SQLite authority, execute one atomic native
inventory transaction, durably settle its matching receipt, safely clear only
that exact mailbox request and send the result to the exact owner. A mere
custom-data commercial flag and tier tag in the input layer are not a valid
issued tool. The exact native reviewed candidate representation is
`origins_forge:{tier:2,realm:1,commercial:1b,owner:[I;…],serial:[I;…],uses:18}`
on stone pickaxe CMD 423215, unbreakable, named Moraine Pick.
The six material variants retain the unchanged commercial Ore/Ingot
component identity and names; the offline official codec audit rejects old
legacy/training components, wrong flag width, wrong UUID/grade and wear.
It is not an installed issuer or live inventory writer. Host
authorization and operator arming are absent and default to zero on load.
No training item is minted, converted, paid, cleared or accepted as a real
economic entitlement. The old legacy node likewise is not activated. No
manual `/scoreboard` arming or synthetic issuer is a gameplay test.

The UI/bridge is deliberately not an independent economy. No grade, wear,
stock, lease, XP or repair logic is copied into it; those remain single-writer
decisions in the durable host. Server parsing is not native receipt delivery,
real authentication, visual approval, or commercial alpha completion.

The OFF `iceglass_mailbox_ingress.py` adapter now joins this input to the
commercial ledger. A host must separately decode exact native NBT into the
immutable mailbox record and provide a trusted registered callback with
event UUID, authenticated account, world/session UUID, grounded stance and
accepted event kind. The adapter accepts the original direct Interaction
timestamp only within the same/next observed world tick; strike timing
is evaluated using the original native timestamp, not polling jitter.
A bench request must equal the fixed native trigger value. A deterministic
event nonce prevents replay across issue, strikes and smelting, including
across process reopen. The profile snapshot must still match inside the
ledger reservation, so reconnecting between callback read and transaction
does not authorize an old request. A successful reservation is not a
delivery; the adapter does not clear the persistent mailbox or synthesize
a native transaction receipt.

## Exact native slot plan and one-attempt save coordinator

The independent native transaction prototype now computes all 41 slots
(36 main, four armor, offhand), validates the unchanged six grade component
digests against the official codec, requires the exact selected commercial
serial, rejects duplicate or hidden known serials, and preserves every
unrelated slot. An output must be in a slot that was empty before any debit.
Smelting is atomic in the plan; recovery consumes lower grades first.

Ledger schema 2 adds a private immutable native plan row linked to the
pending economic order. The coordinator persists STARTED **before** one
possible native invocation and does not automatically invoke again.
If a process stops before writing, a missing receipt holds the pending order.
If it stops after writing, only the exact same-file native durable-save
readback with the complete slot image may settle the pending order. The
player-file SHA, exact before/after slot digests and order receipt must match.
No v1 candidate journal is silently migrated. No actual host writer is mounted;
tests use explicit host doubles and the signed official native component codec.
