# Private F005 same-turn no-loot reel settlement seam

Unregistered and off by default. None of this is referenced from the existing
suppression-only Fabric callback, the physique-only QA, or a normal build.
The typed caller needs a **server-owned active frame** from the existing exact
native rod-use ingress, preserving its authenticated Adventure participant,
Articuno admission/private enablement, native world/rod/site and original float.
The future host must retain a same-frame read-only authorization after native
teardown and implement an atomic durable burn of the world/bobber identity (even
if the operation later fails). Returning true without that authority and
durability does not implement this contract. There is no such production host
or deployment in this patch.

The seam binds the exact native server, world, player, float and callback
objects, both UUIDs and actual server tick. It checks the live original link
and real READY state, asks for the existing F005 placement preflight against
that exact frame, rechecks both before and immediately after the irreversible
claim, then calls only native `Entity.discard()`. It verifies the original
bobber now reports native DISCARDED, and the original player's link is null
(not a replacement). A verified frame must still be current. The exact result
permits one local, same-frame consumption; wrong instance/session/tick and
already-consumed results are invalid. The per-tick limit is 4 native attempts;
an adapter restart cannot reuse a durably burned world/bobber identity. A claim
that hit a full, duplicate or failed discard condition never becomes a catch.

An integrating host must honor `cancelVanilla` for accepted or ambiguous
post-claim requests. Outside/exempt/unauthorized requests are still left to the
current callback policy. This seam never invokes native retrieval, spawns
anything or issues fish, XP, Bond, items, Pokédex or advancement. No resilient
catch/spawn transaction, gameplay or client test is being claimed.

`check_abi.py --server SERVER_INTERMEDIARY --cobblemon COBBLEMON_JAR --libraries
JAR_ROOT --jdk JAVA21_BIN` compiles against exact Minecraft 1.21.1 and
Cobblemon 1.8.4. It checks actual removal bytecode (`discard -> DISCARDED ->
FishingBobberEntity.setPlayerHook(null)` for the native owner), absence of
native retrieval/spawn/registration in the seam, and pure transacted fake-port
positive and fail-closed controls. It does not boot Minecraft or fake player
authentication.
