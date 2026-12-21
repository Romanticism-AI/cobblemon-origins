# F004 quiet refuge return — OFF

Earlier directional Pidgey alert closed as soon as the retained bird
reached refuge. Re-arming requires the exact original at bed, so this
could strand the specimen after a successful authored retreat.

This revision keeps the same native custody and shared hunt slot
through at most one outbound path and one return path. Once the
outbound exact path reaches the verified refuge, it relinquishes
only its own navigation, then requires 20 continuous quiet ticks
with the bird at refuge and all living players at least 4.5 blocks
from bed. The quiet window expires after 80 ticks. Any missing tick,
unsafe geometry, competing native path, lost scope/holder, damage,
entity/session unload or departure from refuge aborts. Another
nearby player also fails the native safety check. The familiar
two ground edges are reversed in one WALKABLE path; the return
has the same 20-tick motion cap and per-tick distance guard. It
never creates another warning, path, target, teleport or effect.
A harmless retreat can now complete even if the provoking actor
immediately stops sprinting, as long as all independent scope and
collision safety continue; no adverse actor effect exists.

The actual native approval/custody must remain current; a disconnect
or lost approval will not be faked into permission to move an
off-bed bird. Such an interrupted specimen remains a future
independent recovery concern, not grounds to create a duplicate.

Strict pinned JDK21 native ABI compile and 155 new quiet-return
window cases, 231 directional/closed cases, and all signed provider
regressions pass. Native controller SHA 75ceaf23, pure return
class dabb7c58. No mount, client, EULA, activation or live movement.

## Separately reviewed interrupted refuge recovery

A new `armCombinedRecovery` is explicitly recovery-only for the exact
combined 02c map. It demands the same open durable Pidgey holder,
real authenticated issued player, independent combined host review
AND a separate `approvedRefugeRecovery` (default false) checked on
every native callback. It admits only the exact idle verified refuge,
no native navigation/target, clear terrain and all players outside
the quiet radius. The first native END callback begins a fresh
quiet window; the ordinary alert and outbound branch is unreachable
in this mode. It may request the single bounded native path back
to bed after the 20 uninterrupted quiet ticks and must release
ownership on abort or completion. A mid-path interruption leaving
the bird between exact beds remains intentionally unhandled rather
than guessing a route or relocating it. The new separately reviewed
recovery admission is not automatic and remains OFF.

234 directional/closed native admission cases (including explicit
combined recovery refusal and default deny), 155 return state
cases, all signed provider regressions passing; native F004 class
4e63a2fe. No installed host or live movement.
