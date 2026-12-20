# ORIGINS private guardian Fabric sidecar

This repository contains a buildable server-side Fabric adapter; it is not part of the player client or standard package. Default startup returns before Fabric/Minecraft calls. The adapter was neither installed nor armed.

The compiled adapter requires exact Minecraft 1.21.1 intermediary names and the tested Cobblemon 1.8.4 artifact hash. It requires an explicit private JVM setting, a trusted single-run binding file, a private 32-byte receipt key and a private inbox. No config or keys are generated. Setup provenance is the operator/orchestrator's responsibility; no datapack scores or client input can generate a run ID or mint a victory.

Authority checks: the bound UUIDs (native entity and Pokémon) and live native entity room occupancy at battle begin. Both exact enrolled players must be alive, noncreative, nonspectating, in the same bounded overworld room, have the expected realm, level, class, active nonprotected state, and matching bound group/site/role/ticket, active game clock and stage. The configured wall-clock expiration independently gates submission. The stage score only qualifies a seat for a callback; no room clearing, mock defeat, Faint alone, captured creature or score can seal a victory. The exact Cobblemon ended event must be VICTORY, exact guardian fainted, and both winners contribute through native faced-opponent evidence. The receipt is written atomically and privately once per run; the scheduler still needs a separately authorized durable consumer (with unique event dedupe).

Verified offline: Java 21 against real Fabric Loader 0.18.4; exact 1.21.1 Yarn intermediary method names; pinned Fabric API lifecycle listener descriptors; unarmed entrypoint, exact room/config rejection, temp spool permissions and idempotency/restart conflict, Java/Python canonical receipt interop. Reproducible package SHA-256 `c6da1bd59e2d09a5e200dcb1e40fbb22cf090b58976782affb917f6708e4f287`.

Not proven: actual binding issuance from the final authored starter room; actual server callback and real duo native PVE. Cobblemon's ordinary BattleBuilder.pve overload takes one player, which this adapter refuses as a duo victory. No scheduler consumption, world launch, or EULA change.

### Canonical Reedglass debrief: grounded stamped return

The private solo victory path still records the unchanged native victory
receipt before marking the existing clear tag. For the optional debrief,
the observer retains the verified victory and exact native player,
listener, connection, world, solo room ticket, group, death snapshot,
and expiry from the same moment. An old physical survey return stamp
already present at that moment cannot be relabeled as a post-battle
return. The player must use the already existing room return confirmation
while on the original exact dry Reedglass return pad.

Only a newly recorded return stamp for that same ticket, a living
grounded Adventure player feet at the true pad height, unchanged
support/head-space, and current held authority allow the original
idempotent debrief tag and message. Replaced connections, death, wrong
ticket/group, revoked scope, changed floor, and expiry refuse it.
Checking at the existing end-of-tick hook avoids missing the valid stamp
if the player promptly uses the original exit action on the next tick.
The clear flag and old receipt bytes are not changed; no new payout,
XP, faction claim, authority, realm progression, egg or species payment
is introduced. No native battle or player launch was run for this.
