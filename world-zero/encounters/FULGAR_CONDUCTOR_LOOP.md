# Fulgar Runworks: Dry Conductor Loop (OFF)

Fulgar's L6 challenge checks the actual two alternate catwalks of
Conductor Court. It is not the earlier single-player grounding
inspection. At the Conductor Split, role 1 takes the high copper walk
and role 2 takes the low grounding walk to the Splice. Solo players
trace the high route outward, then close the circuit by tracing the
low walk in reverse from the Splice. They can then return to the
normal assembly survey on either open route.

The challenge samples the visible catwalk continuously on server
ticks while checking its signed lead stations in order. A lead
only records from grounded Adventure footing over true room
blocks. The center freight shortcut cannot stand in for either
route. Leave the traced corridor or cross the wrong branch and the
unfinished trace resets, not a completed circuit. Exact original
nonce/role and live death/disconnect guard state prevent free
advancement or passing a partly traced route to someone else.
Temporary route labels make the lead stations explicit, and are
removed on disarm. The gameplay curtain is an audit, not an
actual electrified route: no damage, fluid, geometry or loot changes.

The original Anvil source and Bus Canopy candidate agree: both
paths are 49 reciprocal dry edges through the authored samples
with the center freight passage closed (analysis-only occluder).
The route envelope remains separated from the center at that
choke. Blocking the existing encounter gate still leaves a 19-edge
dry path from Splice to the signed outer return. These verification
occluders are never written to a gameplay world.

Export with `fulgar_conductor_loop.py --host … --canopy … --proof …
--output …`. The matching exact private Starter variant uses
`--private-hooks --fulgar-loop` and must not be stacked on another
Starter Room controller. Only Fulgar's prepare cue, shared check
branches for combine and paired combine guard differ; all other
options remain preserved. Native verifier accepted exact core and
packs: 4,370 functions, 300,805 lines, zero command rejects.
No native client walking trial or activation occurred.
